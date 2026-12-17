const api = require('../../utils/api')

Page({
  data: { name: '', password: '', loading: false, error: '' },
  onLoad() {
    const auth = wx.getStorageSync('labborrow_auth')
    if (auth && auth.session) wx.switchTab({ url: '/pages/inventory/inventory' })
  },
  onName(event) { this.setData({ name: event.detail.value }) },
  onPassword(event) { this.setData({ password: event.detail.value }) },
  browse() { wx.switchTab({ url: '/pages/inventory/inventory' }) },
  async submit() {
    if (!this.data.name.trim() || !this.data.password) {
      this.setData({ error: '请输入账号和密码' })
      return
    }
    this.setData({ loading: true, error: '' })
    try {
      await api.login(this.data.name.trim(), this.data.password)
      wx.switchTab({ url: '/pages/inventory/inventory' })
    } catch (error) {
      this.setData({ error: error.message || '登录失败' })
    } finally {
      this.setData({ loading: false })
    }
  }
})
