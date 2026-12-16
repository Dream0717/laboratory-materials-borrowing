<template>
  <div
    class="file-attach-input"
    :class="{ 'file-attach-input--drag': dragging }"
    @dragenter.prevent="onDragEnter"
    @dragover.prevent="onDragOver"
    @dragleave.prevent="onDragLeave"
    @drop.prevent="onDrop"
  >
    <q-file
      ref="fileInput"
      dense
      outlined
      multiple
      use-chips
      clearable
      :value="files"
      :label="label"
      :accept="accept"
      :hint="hintText"
      @input="onPick"
    >
      <template v-slot:prepend>
        <q-icon name="attach_file" />
      </template>
      <template v-slot:append>
        <q-btn
          flat
          round
          dense
          icon="folder_open"
          aria-label="选择文件"
          @click.stop="openFilePicker"
        >
          <q-tooltip>选择文件</q-tooltip>
        </q-btn>
      </template>
    </q-file>
    <div class="text-caption text-grey q-mt-xs">
      支持选择文件、拖拽到此处，或 Ctrl+V 粘贴
    </div>
  </div>
</template>

<script>
export default {
  name: 'FileAttachInput',
  props: {
    value: { type: Array, default: () => [] },
    label: { type: String, default: '附件' },
    accept: { type: String, default: '.pdf,.png,.jpg,.jpeg,.webp,.xls,.xlsx,.txt,.doc,.docx,image/*' },
    pasteActive: { type: Boolean, default: true }
  },
  data () {
    return {
      dragging: false,
      dragDepth: 0
    }
  },
  computed: {
    files () {
      return this.value || []
    },
    hintText () {
      return this.files.length ? `已选 ${this.files.length} 个文件` : ''
    }
  },
  methods: {
    emitFiles (list) {
      const merged = []
      const seen = new Set()
      ;[...(this.files || []), ...(list || [])].forEach(f => {
        if (!f) return
        const key = `${f.name || ''}|${f.size || 0}|${f.lastModified || 0}`
        if (seen.has(key)) return
        seen.add(key)
        merged.push(f)
      })
      this.$emit('input', merged)
    },
    onPick (val) {
      const arr = Array.isArray(val) ? val : (val ? [val] : [])
      this.$emit('input', arr)
    },
    openFilePicker () {
      const input = this.$refs.fileInput && this.$refs.fileInput.$el.querySelector('input[type="file"]')
      if (input) input.click()
    },
    onDragEnter () {
      this.dragDepth += 1
      this.dragging = true
    },
    onDragOver () {
      this.dragging = true
    },
    onDragLeave () {
      this.dragDepth = Math.max(0, this.dragDepth - 1)
      if (this.dragDepth === 0) this.dragging = false
    },
    onDrop (e) {
      this.dragging = false
      this.dragDepth = 0
      const list = Array.from((e.dataTransfer && e.dataTransfer.files) || [])
      if (list.length) this.emitFiles(list)
    },
    handlePaste (e) {
      if (!this.pasteActive) return
      const items = (e.clipboardData && e.clipboardData.items) || []
      const files = []
      for (let i = 0; i < items.length; i++) {
        const it = items[i]
        if (it.kind === 'file') {
          const f = it.getAsFile()
          if (f) files.push(f)
        }
      }
      if (files.length) {
        e.preventDefault()
        this.emitFiles(files)
      }
    }
  },
  mounted () {
    window.addEventListener('paste', this.handlePaste)
  },
  beforeDestroy () {
    window.removeEventListener('paste', this.handlePaste)
  }
}
</script>

<style scoped>
.file-attach-input {
  border: 1px dashed transparent;
  border-radius: 6px;
  padding: 4px;
  transition: border-color .15s ease, background .15s ease;
}
.file-attach-input--drag {
  border-color: #1976d2;
  background: rgba(25, 118, 210, 0.06);
}
</style>
