<template>
  <div class="barcode-display" :class="align === 'left' ? 'is-left' : 'is-center'">
    <svg ref="svg" class="barcode-svg"></svg>
    <div v-if="value" class="text-body2 q-mt-sm barcode-text">{{ value }}</div>
  </div>
</template>

<script>
import JsBarcode from 'jsbarcode'

function isAscii (str) {
  return /^[\x00-\x7F]*$/.test(str || '')
}

/** CODE128 只能编码 ASCII；中文内容用 encodeURIComponent 生成可扫条码 */
function toCode128Value (val) {
  if (!val) return ''
  if (isAscii(val)) return val
  return encodeURIComponent(val)
}

export default {
  name: 'BarcodeDisplay',
  props: {
    value: { type: String, default: '' },
    height: { type: Number, default: 64 },
    align: { type: String, default: 'center' }
  },
  watch: {
    value () {
      this.$nextTick(() => this.render())
    }
  },
  mounted () {
    this.render()
  },
  methods: {
    render () {
      const val = (this.value || '').trim()
      if (!this.$refs.svg) return
      if (!val) {
        this.$refs.svg.innerHTML = ''
        return
      }
      const encoded = toCode128Value(val)
      try {
        JsBarcode(this.$refs.svg, encoded, {
          format: 'CODE128',
          displayValue: false,
          height: this.height,
          margin: 8,
          width: encoded.length > 40 ? 1.2 : 1.6
        })
      } catch (e) {
        this.$refs.svg.innerHTML = ''
      }
    }
  }
}
</script>

<style scoped>
.barcode-display {
  display: flex;
  flex-direction: column;
}
.barcode-display.is-center {
  align-items: center;
  text-align: center;
}
.barcode-display.is-left {
  align-items: flex-start;
  text-align: left;
}
.barcode-svg {
  max-width: 100%;
}
.barcode-text {
  word-break: break-all;
  font-family: Consolas, 'Courier New', monospace;
  letter-spacing: 0.5px;
}
</style>

