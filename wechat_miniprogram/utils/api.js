const app = getApp()

function request(path, options = {}) {
  const auth = app.globalData.auth || wx.getStorageSync('labborrow_auth') || {}
  return new Promise((resolve, reject) => {
    wx.request({
      url: `${app.globalData.baseUrl}/${path.replace(/^\//, '')}`,
      method: options.method || 'GET',
      data: options.data,
      header: {
        Accept: 'application/json',
        'Content-Type': 'application/json',
        language: 'zh-hans',
        ...(auth.openid ? { token: auth.openid } : {}),
        ...(auth.user_id ? { operator: String(auth.user_id) } : {}),
        ...(auth.session ? { session: auth.session } : {}),
        ...(options.header || {})
      },
      success(response) {
        const body = response.data
        if (response.statusCode < 200 || response.statusCode >= 300 || (body && body.code && String(body.code) !== '200')) {
          reject(new Error((body && (body.detail || body.msg)) || `请求失败（${response.statusCode}）`))
          return
        }
        resolve(body)
      },
      fail(error) { reject(new Error(error.errMsg || '网络请求失败')) }
    })
  })
}

function upload(path, filePath, name = 'file') {
  const auth = app.globalData.auth || wx.getStorageSync('labborrow_auth') || {}
  return new Promise((resolve, reject) => {
    wx.uploadFile({
      url: `${app.globalData.baseUrl}/${path.replace(/^\//, '')}`,
      filePath,
      name,
      header: {
        language: 'zh-hans',
        ...(auth.openid ? { token: auth.openid } : {}),
        ...(auth.user_id ? { operator: String(auth.user_id) } : {}),
        ...(auth.session ? { session: auth.session } : {})
      },
      success(response) {
        let body
        try { body = JSON.parse(response.data) } catch (_) { body = {} }
        if (response.statusCode < 200 || response.statusCode >= 300) {
          reject(new Error(body.detail || body.msg || `上传失败（${response.statusCode}）`))
          return
        }
        resolve(body)
      },
      fail(error) { reject(new Error(error.errMsg || '上传失败')) }
    })
  })
}

function rowsOf(body) {
  if (Array.isArray(body)) return body
  if (body && Array.isArray(body.results)) return body.results
  return []
}

function login(name, password) {
  return request('login/', { method: 'POST', data: { name, password } }).then(body => {
    const auth = body.data || {}
    if (!auth.openid || !auth.session) throw new Error('登录响应缺少会话信息')
    app.globalData.auth = auth
    wx.setStorageSync('labborrow_auth', auth)
    return auth
  })
}

module.exports = { request, upload, rowsOf, login }
