<template>
  <q-dialog v-model="open" maximized>
    <q-card class="column">
      <q-card-section class="row items-center q-py-sm">
        <div v-if="kind !== 'image' && !(kind === 'download' && !imageProbeFailed) && !resolvedImage" class="text-subtitle1 ellipsis">{{ fileName }}</div>
        <q-space />
        <template v-if="kind === 'image' || resolvedImage">
          <q-btn flat round dense icon="remove" :disable="zoomScale <= 0.25" aria-label="Zoom out" @click="zoomBy(-0.25)" />
          <div class="image-zoom-value">{{ Math.round(zoomScale * 100) }}%</div>
          <q-btn flat round dense icon="add" :disable="zoomScale >= 4" aria-label="Zoom in" @click="zoomBy(0.25)" />
          <q-btn flat round dense icon="fit_screen" aria-label="Reset zoom" @click="resetZoom" />
        </template>
        <q-btn flat round icon="close" v-close-popup />
      </q-card-section>
      <q-separator />
      <q-card-section class="col preview-content">
        <div v-if="loading" class="q-pa-lg">{{ $t('labborrow.attachment_reading') }}</div>
        <div
          v-else-if="kind === 'image' || resolvedImage"
          class="image-preview-stage"
          :class="{ 'image-preview-stage--dragging': isPanning }"
          @wheel.prevent="zoomWithWheel"
          @pointerdown="startPan"
          @pointermove="movePan"
          @pointerup="endPan"
          @pointercancel="endPan"
          @lostpointercapture="endPan"
        >
          <img
            :src="url"
            class="image-preview"
            :style="{ transform: 'translate3d(' + panX + 'px, ' + panY + 'px, 0) scale(' + zoomScale + ')' }"
            draggable="false"
            @dragstart.prevent
            @error="onImageError"
            @load="onImageLoad"
          />
        </div>
        <iframe v-else-if="kind === 'pdf'" :src="url" style="width: 100%; height: 100%; min-height: 75vh; border: 0" />
        <pre v-else-if="kind === 'text' || kind === 'docx'" class="text-left" style="white-space: pre-wrap">{{ text }}</pre>
        <div v-else-if="kind === 'sheet'" class="text-left">
          <q-tabs v-model="sheetName" dense align="left"><q-tab v-for="name in sheetNames" :key="name" :name="name" :label="name" /></q-tabs>
          <q-markup-table dense flat bordered><tbody><tr v-for="(row, rowIndex) in sheetRows" :key="rowIndex"><td v-for="(cell, cellIndex) in row" :key="cellIndex">{{ cell }}</td></tr></tbody></q-markup-table>
        </div>
        <div v-else-if="kind === 'download' && !imageProbeFailed" class="q-pa-lg">{{ $t('labborrow.attachment_reading') }}</div>
        <div v-else class="q-pa-lg">{{ $t('labborrow.attachment_unsupported') }}</div>
        <img
          v-if="open && kind === 'download' && !resolvedImage && !imageProbeFailed"
          :src="url"
          class="image-preview-probe"
          @load="onImageLoad"
          @error="onImageError"
        />
      </q-card-section>
    </q-card>
  </q-dialog>
</template>

<script>
import JSZip from 'jszip'
import XLSX from 'components/xlsx.full.min.js'

export default {
  name: 'AttachmentPreview',
  props: { value: { type: Boolean, default: false }, url: { type: String, default: '' }, fileName: { type: String, default: '' } },
  data () { return { loading: false, text: '', sheetNames: [], sheetName: '', sheets: {}, zoomScale: 1, panX: 0, panY: 0, isPanning: false, panPointerId: null, panStartX: 0, panStartY: 0, panOriginX: 0, panOriginY: 0, resolvedImage: false, imageProbeFailed: false } },
  computed: {
    open: { get () { return this.value }, set (value) { this.$emit('input', value) } },
    ext () {
      const candidates = [this.fileName, this.url]
      for (const candidate of candidates) {
        if (!candidate) continue
        let pathname = candidate.split(/[?#]/)[0]
        try { pathname = decodeURIComponent(pathname) } catch (error) {}
        const match = pathname.match(/\.([a-z\d]+)$/i)
        const extension = match ? match[1].toLowerCase() : ''
        if (['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp', 'avif', 'pdf', 'txt', 'csv', 'xls', 'xlsx', 'docx'].includes(extension)) return extension
      }
      return ''
    },
    kind () {
      if (['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp', 'avif'].includes(this.ext)) return 'image'
      if (this.ext === 'pdf') return 'pdf'
      if (['txt', 'csv'].includes(this.ext)) return 'text'
      if (['xls', 'xlsx'].includes(this.ext)) return 'sheet'
      if (this.ext === 'docx') return 'docx'
      return 'download'
    },
    sheetRows () { return this.sheets[this.sheetName] || [] }
  },
  watch: {
    value (shown) {
      if (shown) {
        this.resetZoom()
        this.resolvedImage = false
        this.imageProbeFailed = false
        this.readFile()
      }
    },
    url () {
      this.resetZoom()
      this.resolvedImage = false
      this.imageProbeFailed = false
    }
  },
  methods: {
    zoomBy (amount) {
      this.zoomScale = Math.min(4, Math.max(0.25, Math.round((this.zoomScale + amount) * 100) / 100))
    },
    zoomWithWheel (event) {
      this.zoomBy(event.deltaY < 0 ? 0.1 : -0.1)
    },
    resetZoom () {
      this.zoomScale = 1
      this.panX = 0
      this.panY = 0
      this.isPanning = false
      this.panPointerId = null
    },
    startPan (event) {
      if (event.button !== 0) return
      this.isPanning = true
      this.panPointerId = event.pointerId
      this.panStartX = event.clientX
      this.panStartY = event.clientY
      this.panOriginX = this.panX
      this.panOriginY = this.panY
      if (event.currentTarget.setPointerCapture) event.currentTarget.setPointerCapture(event.pointerId)
      event.preventDefault()
    },
    movePan (event) {
      if (!this.isPanning || event.pointerId !== this.panPointerId) return
      this.panX = this.panOriginX + event.clientX - this.panStartX
      this.panY = this.panOriginY + event.clientY - this.panStartY
    },
    endPan (event) {
      if (!this.isPanning || (event.pointerId !== undefined && event.pointerId !== this.panPointerId)) return
      this.isPanning = false
      this.panPointerId = null
    },
    onImageLoad () {
      this.resolvedImage = true
      this.imageProbeFailed = false
    },
    onImageError () {
      if (this.kind === 'download' && !this.resolvedImage) this.imageProbeFailed = true
    },
    async readFile () {
      if (this.kind === 'pdf' || this.kind === 'image' || this.kind === 'download') return
      this.loading = true
      try {
        const response = await fetch(this.url)
        const buffer = await response.arrayBuffer()
        if (this.kind === 'text') this.text = new TextDecoder('utf-8').decode(buffer)
        if (this.kind === 'sheet') {
          const book = XLSX.read(buffer, { type: 'array' })
          this.sheetNames = book.SheetNames
          this.sheets = {}
          book.SheetNames.forEach(name => { this.$set(this.sheets, name, XLSX.utils.sheet_to_json(book.Sheets[name], { header: 1, defval: '' })) })
          this.sheetName = this.sheetNames[0] || ''
        }
        if (this.kind === 'docx') {
          const zip = await JSZip.loadAsync(buffer)
          const xml = await zip.file('word/document.xml').async('text')
          const document = new DOMParser().parseFromString(xml, 'application/xml')
          this.text = Array.from(document.getElementsByTagName('w:p')).map(p => p.textContent).join('\n')
        }
      } catch (error) {
        this.text = this.$t('labborrow.attachment_failed')
      } finally { this.loading = false }
    }
  }
}
</script>

<style scoped>
.preview-content {
  display: flex;
  min-height: 0;
  overflow: auto;
}

.image-preview-stage {
  display: flex;
  flex: 1 1 auto;
  min-height: 0;
  align-items: center;
  justify-content: center;
  overflow: auto;
  background: #202124;
  cursor: grab;
  user-select: none;
  touch-action: none;
}

.image-preview-stage--dragging {
  cursor: grabbing;
}

.image-preview {
  max-width: 100%;
  max-height: calc(100vh - 100px);
  object-fit: contain;
  transform-origin: center center;
  transition: transform 80ms ease-out;
  pointer-events: none;
}

.image-zoom-value {
  min-width: 44px;
  text-align: center;
  font-size: 12px;
}
</style>
