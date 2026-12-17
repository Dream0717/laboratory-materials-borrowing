const api = require('../../utils/api')

function dateAfter(days) {
  const date = new Date()
  date.setDate(date.getDate() + days)
  const offset = date.getTimezoneOffset() * 60000
  return new Date(date.getTime() - offset).toISOString().slice(0, 10)
}

Page({
  data: {
    auth: false, loading: false, submitting: false, error: '', borrows: [], pendingMaterials: [],
    form: { borrow_matter: '', use_org: '', start_date: dateAfter(0), due_date: dateAfter(10), usage_purpose: '', responsible_person: '', borrower_name: '' },
    showPaymentCode: false, paymentCodeUrl: `${getApp().globalData.baseUrl}/labborrow/payment-code/`, depositId: ''
  },
  onShow() {
    const auth = wx.getStorageSync('labborrow_auth')
    getApp().globalData.auth = auth || null
    const pendingMaterials = wx.getStorageSync('labborrow_pending_materials') || []
    this.setData({ auth: !!(auth && auth.session), pendingMaterials })
    this.load()
  },
  onPullDownRefresh() { this.load().finally(() => wx.stopPullDownRefresh()) },
  onFormInput(event) { this.setData({ [`form.${event.currentTarget.dataset.field}`]: event.detail.value }) },
  async load() {
    if (!this.data.auth) return this.setData({ borrows: [] })
    this.setData({ loading: true, error: '' })
    try {
      const response = await api.request('labborrow/borrow/?mine=1&max_page=500')
      this.setData({ borrows: api.rowsOf(response) })
    } catch (error) { this.setData({ error: error.message || '加载借用记录失败' }) }
    finally { this.setData({ loading: false }) }
  },
  clearPending() {
    wx.removeStorageSync('labborrow_pending_materials')
    this.setData({ pendingMaterials: [] })
  },
  async submitBorrow() {
    if (!this.data.auth) {
      this.setData({ error: '请先登录后再提交借用申请' })
      return
    }
    const form = this.data.form
    if (!form.borrow_matter || !form.use_org || !form.usage_purpose || !form.responsible_person || !form.due_date) {
      return this.setData({ error: '请填写借用事宜、单位、用途、责任人和归还日期' })
    }
    this.setData({ submitting: true, error: '' })
    try {
      await api.request('labborrow/borrow/', {
        method: 'POST',
        data: {
          material_ids: this.data.pendingMaterials.map(row => row.id),
          ...form,
          equipment_demand: [...new Set(this.data.pendingMaterials.map(row => row.product_name))].join('、')
        }
      })
      wx.removeStorageSync('labborrow_pending_materials')
      this.setData({ pendingMaterials: [], form: { ...form, borrow_matter: '', use_org: '', usage_purpose: '', responsible_person: '' } })
      wx.showToast({ title: '申请已提交', icon: 'success' })
      await this.load()
    } catch (error) { this.setData({ error: error.message || '提交失败' }) }
    finally { this.setData({ submitting: false }) }
  },
  openDeposit(event) {
    const order = this.data.borrows.find(row => String(row.id) === String(event.currentTarget.dataset.id))
    if (!order) return
    this.setData({ showPaymentCode: true, depositId: order.id })
  },
  chooseDepositImage(event) {
    const order = this.data.borrows.find(row => String(row.id) === String(event.currentTarget.dataset.id))
    if (!order) return
    wx.chooseImage({ count: 1, sizeType: ['compressed'], success: async result => {
      try {
        wx.showLoading({ title: '上传截图' })
        const uploaded = await api.upload('labborrow/deposit/upload/', result.tempFilePaths[0])
        const ocr = uploaded.ocr || {}
        const payer = await new Promise(resolve => wx.showModal({ title: '确认付款信息', content: '付款截图已上传。OCR 未识别到的信息请在备注中核对。', editable: true, placeholderText: order.borrower_name || '', success: modal => resolve(modal.confirm ? modal.content : null) }))
        if (payer === null) return
        await api.request(`labborrow/borrow/${order.id}/submit_deposit/`, { method: 'POST', data: { deposit_screenshot: uploaded.path, deposit_payer: payer || order.borrower_name, deposit_pay_time: ocr.deposit_pay_time || '', deposit_pay_account: ocr.deposit_pay_account || '', deposit_confirmed: true } })
        wx.showToast({ title: '押金信息已提交', icon: 'success' })
        await this.load()
      } catch (error) { wx.showToast({ title: error.message || '上传失败', icon: 'none' }) }
      finally { wx.hideLoading() }
    } })
  },
  extend(event) {
    const id = event.currentTarget.dataset.id
    wx.showActionSheet({ itemList: ['延期 7 天', '延期 14 天', '延期 30 天'], success: async result => {
      const days = [7, 14, 30][result.tapIndex]
      try {
        await api.request(`labborrow/borrow/${id}/extend/`, { method: 'POST', data: { days } })
        wx.showToast({ title: '延期申请已提交', icon: 'success' })
        await this.load()
      } catch (error) { wx.showToast({ title: error.message || '申请失败', icon: 'none' }) }
    } })
  },
  returnScan(event) {
    wx.scanCode({ onlyFromCamera: false, success: async scan => {
      const id = event.currentTarget.dataset.id
      const expected = event.currentTarget.dataset.serial
      const barcode = event.currentTarget.dataset.barcode
      if (scan.result !== expected && scan.result !== barcode) return wx.showToast({ title: '扫码序列号不匹配', icon: 'none' })
      try {
        await api.request(`labborrow/borrow/${id}/request_return/`, { method: 'POST', data: scan.result === expected ? { serial_no: scan.result } : { barcode: scan.result } })
        wx.showToast({ title: '已提交归还验收', icon: 'success' })
        await this.load()
      } catch (error) { wx.showToast({ title: error.message || '归还申请失败', icon: 'none' }) }
    } })
  },
  cancelBorrow(event) {
    const id = event.currentTarget.dataset.id
    wx.showModal({ title: '取消借用', content: '确定取消此借用申请吗？', success: async result => {
      if (!result.confirm) return
      try { await api.request(`labborrow/borrow/${id}/cancel/`, { method: 'POST' }); wx.showToast({ title: '已取消', icon: 'success' }); await this.load() }
      catch (error) { wx.showToast({ title: error.message || '取消失败', icon: 'none' }) }
    } })
  }
})
