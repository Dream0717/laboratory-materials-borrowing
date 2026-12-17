const api = require('../../utils/api')

Page({
  data: { auth: null, profile: {}, materials: [], isManager: false, error: '' },
  onShow() {
    const auth = wx.getStorageSync('labborrow_auth') || null
    getApp().globalData.auth = auth
    const isManager = !!(auth && ['Master', 'Admin', '总管', '管理员', 'system'].includes(auth.staff_type))
    this.setData({ auth, isManager })
    if (auth) this.load()
  },
  async load() {
    try {
      const responses = await Promise.all([api.request('staff/me/'), api.request('labborrow/profile/')])
      this.setData({ profile: responses[0] || {}, materials: (responses[1] && responses[1].my_borrows) || [], error: '' })
    } catch (error) { this.setData({ error: error.message || '加载个人资料失败' }) }
  },
  login() { wx.navigateTo({ url: '/pages/login/login' }) },
  openAdmin() { wx.navigateTo({ url: '/pages/admin/admin' }) },
  openWebSystem() {
    wx.showModal({ title: '打开完整业务界面', content: 'Web 工作区需要单独登录。系统按单设备会话规则工作，网页登录会使小程序当前会话失效。继续？', success: result => {
      if (!result.confirm) return
      wx.removeStorageSync('labborrow_auth')
      wx.removeStorageSync('labborrow_pending_materials')
      getApp().globalData.auth = null
      this.setData({ auth: null })
      wx.navigateTo({ url: '/pages/web/web' })
    } })
  },
  logout() {
    wx.showModal({ title: '退出登录', content: '退出后需要重新登录才能办理业务。', success: result => {
      if (!result.confirm) return
      wx.removeStorageSync('labborrow_auth')
      wx.removeStorageSync('labborrow_pending_materials')
      getApp().globalData.auth = null
      this.setData({ auth: null, profile: {}, materials: [] })
      wx.switchTab({ url: '/pages/inventory/inventory' })
    } })
  },
  editProfile() {
    wx.showActionSheet({ itemList: ['修改邮箱', '修改密码'], success: result => {
      if (result.tapIndex === 0) this.editEmail()
      else this.editPassword()
    } })
  },
  editEmail() {
    wx.showModal({ title: '修改邮箱', editable: true, placeholderText: this.data.profile.email || '请输入邮箱', success: async result => {
      if (!result.confirm || !result.content.trim()) return
      try { await api.request('staff/me/update/', { method: 'POST', data: { email: result.content.trim() } }); wx.showToast({ title: '邮箱已更新', icon: 'success' }); this.load() }
      catch (error) { wx.showToast({ title: error.message || '更新失败', icon: 'none' }) }
    } })
  },
  editPassword() {
    wx.showModal({ title: '输入新密码', editable: true, placeholderText: '至少 6 位', success: first => {
      if (!first.confirm || !first.content) return
      wx.showModal({ title: '确认新密码', editable: true, placeholderText: '再次输入新密码', success: async second => {
        if (!second.confirm || !second.content) return
        try {
          await api.request('staff/me/update/', { method: 'POST', data: { password: first.content, password2: second.content } })
          wx.showToast({ title: '密码已更新', icon: 'success' })
        } catch (error) { wx.showToast({ title: error.message || '更新失败', icon: 'none' }) }
      } })
    } })
  }
})
