<template>
  <div class="barcode-image text-center">
    <svg v-show="mode === 'barcode'" ref="svg"></svg>
    <img v-show="mode === 'qr'" :src="qrDataUrl" alt="barcode" style="max-width: 220px; width: 100%;" />
    <div class="text-caption q-mt-sm" style="word-break: break-all; font-family: monospace;">{{ value || '-' }}</div>
  </div>
</template>

<script>
import JsBarcode from 'jsbarcode'
import QRCode from 'qrcode'

function isAscii (s) {
  return /^[\x20-\x7E]+$/.test(s || '')
}

export default {
  name: 'BarcodeImage',
  props: {
    value: {
      type: String,
      default: ''
    }
  },
  data () {
    return {
      mode: 'barcode',
      qrDataUrl: ''
    }
  },
  watch: {
    value: {
      immediate: true,
      handler () {
        this.$nextTick(() => this.render())
      }
    }
  },
  methods: {
    render () {
      const val = (this.value || '').trim()
      if (!val) {
        this.mode = 'barcode'
        this.qrDataUrl = ''
        return
      }
      if (isAscii(val) && this.$refs.svg) {
        try {
          JsBarcode(this.$refs.svg, val, {
            format: 'CODE128',
            displayValue: false,
            height: 64,
            margin: 6,
            width: 1.6
          })
          this.mode = 'barcode'
          this.qrDataUrl = ''
          return
        } catch (e) {
          // fall through to QR
        }
      }
      this.mode = 'qr'
      QRCode.toDataURL(val, { width: 220, margin: 1 }).then(url => {
        this.qrDataUrl = url
      }).catch(() => {
        this.qrDataUrl = ''
      })
    }
  }
}
</script>

