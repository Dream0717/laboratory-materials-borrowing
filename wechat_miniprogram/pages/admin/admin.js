const api = require('../../utils/api')
const filters = [
  { key: 'pending_approve', label: '借用审批' },
  { key: 'pending_return', label: '归还验收' },
  { key: 'extend_pending', label: '延期审批' },
  { key: 'resale_pending', label: '转销审批' },
  { key: 'damage_pending', label: '报损审批' }
]

Page({
  data: { filters, filter: filters[0].key, rows: [], loading: false, error: '' },
  onLoad() {
    const auth = wx.getStorageSync('labborrow_auth')
    if (!auth || !['Master', 'Admin', '总管', '管理员', 'system'].includes(auth.staff_type)) {
      wx.showToast({ title: '没有审批权限', icon: 'none' })
      wx.navigateBack()
      return
    }
    getApp().globalData.auth = auth
    this.load()
  },
  onPullDownRefresh() { this.load().finally(() => wx.stopPullDownRefresh()) },
  selectFilter(event) { this.setData({ filter: event.currentTarget.dataset.key }, () => this.load()) },
  async load() {
    this.setData({ loading: true, error: '' })
    try {
      const path = this.data.filter === 'resale_pending' ? 'labborrow/resale/' : this.data.filter === 'damage_pending' ? 'labborrow/damage/' : `labborrow/borrow/?status=${this.data.filter}&max_page=500`
      const response = await api.request(path)
      const rows = api.rowsOf(response)
      this.setData({ rows: ['resale_pending', 'damage_pending'].includes(this.data.filter) ? rows.filter(row => row.status === 'pending') : rows })
    } catch (error) { this.setData({ error: error.message || '加载审批列表失败' }) }
    finally { this.setData({ loading: false }) }
  },
  async act(event) {
    const { id, action } = event.currentTarget.dataset
    let path
    let body = { action: action === 'pass' ? 'pass' : 'reject' }
    if (this.data.filter === 'resale_pending') path = `labborrow/resale/${id}/action/`
    else if (this.data.filter === 'damage_pending') path = `labborrow/damage/${id}/action/`
    else if (this.data.filter === 'extend_pending') { path = `labborrow/borrow/${id}/extend/action/`; body.action = action === 'pass' ? 'approve' : 'reject' }
    else if (this.data.filter === 'pending_return') { path = `labborrow/borrow/${id}/confirm_return/`; body = { refund_amount: 0, return_remark: '' } }
    else { path = `labborrow/borrow/${id}/approve/`; body.approve_remark = '' }
    try {
      await api.request(path, { method: 'POST', data: body })
      wx.showToast({ title: '处理成功', icon: 'success' })
      this.load()
    } catch (error) { wx.showToast({ title: error.message || '处理失败', icon: 'none' }) }
  }
})
