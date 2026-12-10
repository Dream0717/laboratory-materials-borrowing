<template>
  <q-dialog v-model="open" maximized>
    <q-card class="column">
      <q-card-section class="row items-center q-py-sm"><div class="text-subtitle1">{{ fileName }}</div><q-space /><q-btn flat round icon="close" v-close-popup /></q-card-section>
      <q-separator />
      <q-card-section class="col scroll text-center">
        <div v-if="loading" class="q-pa-lg">{{ $t('labborrow.attachment_reading') }}</div>
        <img v-else-if="kind === 'image'" :src="url" style="max-width: 100%; max-height: 100%" />
        <iframe v-else-if="kind === 'pdf'" :src="url" style="width: 100%; height: 100%; min-height: 75vh; border: 0" />
        <pre v-else-if="kind === 'text' || kind === 'docx'" class="text-left" style="white-space: pre-wrap">{{ text }}</pre>
        <div v-else-if="kind === 'sheet'" class="text-left">
          <q-tabs v-model="sheetName" dense align="left"><q-tab v-for="name in sheetNames" :key="name" :name="name" :label="name" /></q-tabs>
          <q-markup-table dense flat bordered><tbody><tr v-for="(row, rowIndex) in sheetRows" :key="rowIndex"><td v-for="(cell, cellIndex) in row" :key="cellIndex">{{ cell }}</td></tr></tbody></q-markup-table>
        </div>
        <div v-else class="q-pa-lg">{{ $t('labborrow.attachment_unsupported') }}</div>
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
  data () { return { loading: false, text: '', sheetNames: [], sheetName: '', sheets: {} } },
  computed: {
    open: { get () { return this.value }, set (value) { this.$emit('input', value) } },
    ext () { return (this.fileName || this.url).split('?')[0].split('.').pop().toLowerCase() },
    kind () {
      if (['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'].includes(this.ext)) return 'image'
      if (this.ext === 'pdf') return 'pdf'
      if (['txt', 'csv'].includes(this.ext)) return 'text'
      if (['xls', 'xlsx'].includes(this.ext)) return 'sheet'
      if (this.ext === 'docx') return 'docx'
      return 'download'
    },
    sheetRows () { return this.sheets[this.sheetName] || [] }
  },
  watch: { value (shown) { if (shown) this.readFile() } },
  methods: {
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

