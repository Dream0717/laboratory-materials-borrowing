<template>
  <div class="qrcode-display" :class="align === 'left' ? 'is-left' : 'is-center'">
    <canvas ref="canvas" class="qrcode-canvas" :width="size" :height="size"></canvas>
    <div v-if="value" class="text-body2 q-mt-sm qrcode-text">{{ value }}</div>
  </div>
</template>

<script>
import QRCode from 'qrcode'

export default {
  name: 'QrCodeDisplay',
  props: {
    value: { type: String, default: '' },
    height: { type: Number, default: 240 },
    align: { type: String, default: 'center' }
  },
  computed: {
    size () {
      return Math.max(160, Number(this.height) || 240)
    }
  },
  watch: {
    value () {
      this.render()
    }
  },
  mounted () {
    this.render()
  },
  methods: {
    async render () {
      const canvas = this.$refs.canvas
      if (!canvas) return
      const value = this.value || ''
      const context = canvas.getContext('2d')
      context.clearRect(0, 0, canvas.width, canvas.height)
      if (!value) return
      try {
        await QRCode.toCanvas(canvas, value, {
          width: this.size,
          margin: 2,
          errorCorrectionLevel: 'M',
          color: { dark: '#000000', light: '#ffffff' }
        })
        if (this.value !== value) this.render()
      } catch (error) {
        context.clearRect(0, 0, canvas.width, canvas.height)
      }
    }
  }
}
</script>

<style scoped>
.qrcode-display {
  display: flex;
  flex-direction: column;
}
.qrcode-display.is-center {
  align-items: center;
  text-align: center;
}
.qrcode-display.is-left {
  align-items: flex-start;
  text-align: left;
}
.qrcode-canvas {
  display: block;
  max-width: 100%;
  height: auto;
  image-rendering: pixelated;
}
.qrcode-text {
  word-break: break-all;
  font-family: Consolas, 'Courier New', monospace;
  letter-spacing: 0.5px;
}
</style>
