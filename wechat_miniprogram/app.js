App({
  globalData: {
    baseUrl: 'https://dream.bj.cn',
    auth: null
  },
  onLaunch() {
    this.globalData.auth = wx.getStorageSync('labborrow_auth') || null
  }
})
