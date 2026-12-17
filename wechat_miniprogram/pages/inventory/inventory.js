const api = require('../../utils/api')

Page({
  data: { types: [], keyword: '', loading: false, error: '', auth: false },
  onShow() {
    const auth = wx.getStorageSync('labborrow_auth')
    getApp().globalData.auth = auth || null
    this.setData({ auth: !!(auth && auth.session) })
    this.load()
  },
  onPullDownRefresh() { this.load().finally(() => wx.stopPullDownRefresh()) },
  onSearch(event) { this.setData({ keyword: event.detail.value }) },
  async load() {
    this.setData({ loading: true, error: '' })
    try {
      const path = `labborrow/material/product_overview/${this.data.keyword.trim() ? `?q=${encodeURIComponent(this.data.keyword.trim())}` : ''}`
      const response = await api.request(path)
      const types = (response.type_tree || []).map(type => ({ ...type, open: type.open || false, products: type.products || [] }))
      this.setData({ types })
    } catch (error) {
      this.setData({ error: error.message || '库存加载失败' })
    } finally {
      this.setData({ loading: false })
    }
  },
  toggleType(event) {
    const target = event.currentTarget.dataset.type
    this.setData({ types: this.data.types.map(type => ({ ...type, open: type.product_type === target ? !type.open : type.open })) })
  },
  borrow(event) {
    const material = event.currentTarget.dataset
    wx.setStorageSync('labborrow_pending_materials', [{ id: material.id, product_name: material.name, serial_no: material.serial }])
    wx.switchTab({ url: '/pages/borrow/borrow' })
  }
})
