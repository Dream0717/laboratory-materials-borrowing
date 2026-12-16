import Vue from 'vue'
import axios from 'axios'
import { SessionStorage, LocalStorage, Notify, Loading } from 'quasar'
import { i18n } from './i18n'
import Bus from './bus.js'

axios.defaults.xsrfCookieName = 'csrftoken'
axios.defaults.xsrfHeaderName = 'X-CSRFToken'

function getBaseUrl (name) {
  const xhr = new XMLHttpRequest()
  const okStatus = document.location.protocol === 'file:' ? 0 : 200
  const configUrl = new URL('statics/' + name, document.location.href)
  xhr.open('GET', configUrl.pathname + configUrl.search, false)
  xhr.overrideMimeType('text/html; charset=utf-8')
  xhr.send(null)
  return xhr.status === okStatus ? xhr.responseText : null
}

const baseurl = getBaseUrl('baseurl.txt')

function errorText (value) {
  if (typeof value === 'string') return value
  if (Array.isArray(value)) return value.map(errorText).filter(Boolean).join('，')
  if (value && typeof value === 'object') {
    return Object.keys(value).map(key => errorText(value[key])).filter(Boolean).join('，')
  }
  return ''
}

function isLoginRequest (error) {
  const url = String((error && error.config && error.config.url) || '')
  return /(^|\/)login\/?(\?|$)/.test(url)
}

function notifyRequestError (error, options = {}) {
  // 登录页自己展示文案，避免拦截器再弹一次「未知错误」
  if (options.skipLogin || isLoginRequest(error)) {
    return
  }
  const response = error && error.response
  const data = response && response.data
  let message = ''
  if (typeof data === 'string') {
    // Django CSRF/HTML 错误页：不要把整页 HTML 当提示
    if (!/<html/i.test(data)) message = data.trim()
  } else {
    message = errorText(data && (data.detail || data.msg || data.non_field_errors || data.error))
  }
  if (!message && response && response.status) {
    const key = 'notice.' + response.status
    message = i18n.te(key) ? i18n.t(key) : ''
  }
  if (!message && error && (error.code === 'ECONNABORTED' || /timeout|network error/i.test(error.message || ''))) {
    message = i18n.t('notice.network_error')
  }
  if (!message && error && error.message && !/^request failed with status code/i.test(error.message)) {
    message = error.message
  }
  if (!message) message = i18n.t('notice.unknow_error')
  Notify.create({ message, icon: 'close', color: 'negative', timeout: 3000, group: true })
}

function authGateOpen () {
  const auth = LocalStorage.getItem('auth')
  const login = SessionStorage.getItem('axios_check')
  // 仅 '1'/'true' 视为登录中放行；历史代码曾写入字符串 'false'（truthy）导致误放行
  return auth === '1' || auth === 1 || login === '1' || login === 'true' || login === true
}

function isAuthFailureMessage (message) {
  const msg = String(message || '')
  return (
    msg.indexOf('请重新登录') !== -1 ||
    msg.indexOf('请先登录') !== -1 ||
    msg.indexOf('登录会话') !== -1 ||
    msg.indexOf('登录已失效') !== -1 ||
    msg.indexOf('其他设备') !== -1 ||
    msg.indexOf('未登录') !== -1 ||
    msg.indexOf('操作员不匹配') !== -1
  )
}

function forceClientLogout (message) {
  // 后端会话已失效时，同步清掉前端“已登录”假状态，避免仍显示个人中心
  const keys = ['auth', 'session', 'openid', 'login_name', 'login_id', 'login_mode', 'staff_type', 'staff_type_label', 'real_name']
  keys.forEach(key => LocalStorage.remove(key))
  SessionStorage.remove('axios_check')
  Bus.$emit('sessionExpired', message || '')
  Bus.$emit('needLogin', true)
}

function handleAuthResponseError (error) {
  const response = error && error.response
  const status = response && response.status
  const data = response && response.data
  const message = errorText(data && (data.detail || data.msg || data.error))
  // 仅会话失效退出；业务 403（无权限）不应清登录态
  if (status === 401 || isAuthFailureMessage(message)) {
    forceClientLogout(message)
  }
  notifyRequestError(error)
  Loading.hide()
  return Promise.reject(error)
}

function setRequestHeader (config, key, value) {
  // Axios 1.x: headers 是 AxiosHeaders，不再保证存在 headers.post / headers.get
  if (!config.headers) config.headers = {}
  if (typeof config.headers.set === 'function') {
    config.headers.set(key, value)
  } else {
    config.headers[key] = value
  }
}

function applyJsonContentType (config) {
  const method = String(config.method || 'get').toLowerCase()
  if (method === 'post' || method === 'patch' || method === 'put') {
    if (!(typeof FormData !== 'undefined' && config.data instanceof FormData)) {
      setRequestHeader(config, 'Content-Type', 'application/json; charset=utf-8')
    }
  }
}

const axiosInstance = axios.create({
  baseURL: baseurl
})

const axiosInstanceVersion = axios.create({
  baseURL: baseurl
})

const axiosInstanceAuth = axios.create({
  baseURL: baseurl
})

const axiosInstanceAuthScan = axios.create({
  baseURL: baseurl
})

var lang = LocalStorage.getItem('lang')
var allowedLangs = ['zh-hans', 'zh-hant', 'en-US']
if (!LocalStorage.has('lang') || !lang || allowedLangs.indexOf(lang) === -1) {
  LocalStorage.set('lang', 'zh-hans')
  lang = 'zh-hans'
}

const axiosFile = axios.create({
  baseURL: baseurl
})

axiosInstanceAuth.interceptors.request.use(
  function (config) {
    if (authGateOpen()) {
      applyJsonContentType(config)
      setRequestHeader(config, 'token', LocalStorage.getItem('openid'))
      setRequestHeader(config, 'operator', LocalStorage.getItem('login_id'))
      setRequestHeader(config, 'session', LocalStorage.getItem('session') || '')
      setRequestHeader(config, 'language', lang)
      if (config.method === 'post' || config.method === 'patch' || config.method === 'put' || config.method === 'delete') {
        Loading.show()
      }
      return config
    }
    Loading.hide()
    Bus.$emit('needLogin', true)
    return Promise.reject(new Error(i18n.t('notice.loginerror')))
  },
  function (error) {
    Loading.hide()
    return Promise.reject(error)
  }
)

function isBizErrorPayload (data) {
  if (!data || typeof data !== 'object') return false
  const sc = Number(data.status_code || 0)
  if (sc >= 400) return true
  if (data.ok === false || data.success === false) return true
  // HTTP 200 下很多成功接口也会返回中文 detail（如“已更新…”），不能一律当失败。
  // 仅拦截明确的会话/登录类错误；真正业务错误通常走 4xx。
  if (data.detail && data.detail !== 'success') {
    if (data.results !== undefined || data.id !== undefined || data.count !== undefined) return false
    if (data.path || data.url || data.openid || data.stats) return false
    if (data.updated !== undefined || data.deposit_amount !== undefined || data.valuation !== undefined) return false
    const d = String(data.detail)
    if (
      d.indexOf('其他设备') !== -1 ||
      d.indexOf('会话') !== -1 ||
      d.indexOf('请重新登录') !== -1 ||
      d.indexOf('登录已失效') !== -1 ||
      d.indexOf('未登录') !== -1 ||
      d.indexOf('请先登录') !== -1
    ) {
      return true
    }
    return false
  }
  return false
}

axiosInstanceAuth.interceptors.response.use(
  function (response) {
    if (isBizErrorPayload(response.data)) {
      const msg = errorText(response.data && response.data.detail) || i18n.t('notice.unknow_error')
      Notify.create({
        message: msg,
        icon: 'close',
        color: 'negative',
        timeout: 2000,
        group: true
      })
      if (isAuthFailureMessage(msg)) {
        forceClientLogout(msg)
      }
      Loading.hide()
      return Promise.reject(response.data)
    }
    if (response.data.results) {
      var sslcheck = baseurl.split(':')
      if (response.data.next != null && response.data.next !== '') {
        if (sslcheck.length === 2) {
          var nextlinkcheck = (response.data.next).toString().split(sslcheck[1])
          response.data.next = nextlinkcheck[1]
        } else {
          var nextlinkcheck1 = (response.data.next).toString().split(sslcheck[1] + ':' + sslcheck[2])
          response.data.next = nextlinkcheck1[1]
        }
      } else {
        response.data.next = null
      }
      if (response.data.previous != null && response.data.previous !== '') {
        if (sslcheck.length === 2) {
          var previouslinkcheck = (response.data.previous).toString().split(sslcheck[1])
          response.data.previous = previouslinkcheck[1]
        } else {
          var previouslinkcheck1 = (response.data.previous).toString().split(sslcheck[1] + ':' + sslcheck[2])
          response.data.previous = previouslinkcheck1[1]
        }
      } else {
        response.data.previous = null
      }
      Loading.hide()
      return response.data
    }
    Loading.hide()
    return response.data
  },
  handleAuthResponseError
)

axiosInstanceAuthScan.interceptors.request.use(
  function (config) {
    if (authGateOpen()) {
      applyJsonContentType(config)
      setRequestHeader(config, 'token', LocalStorage.getItem('openid'))
      setRequestHeader(config, 'operator', LocalStorage.getItem('login_id'))
      setRequestHeader(config, 'session', LocalStorage.getItem('session') || '')
      setRequestHeader(config, 'language', lang)
      if (config.method === 'post' || config.method === 'patch' || config.method === 'put' || config.method === 'delete') {
        Loading.show()
      }
      return config
    }
    Loading.hide()
    Bus.$emit('needLogin', true)
    return Promise.reject(new Error(i18n.t('notice.loginerror')))
  },
  function (error) {
    Loading.hide()
    return Promise.reject(error)
  }
)

axiosInstanceAuthScan.interceptors.response.use(
  function (response) {
    if (response.data.results) {
      var sslcheck = baseurl.split(':')
      if (response.data.next != null && response.data.next !== '') {
        if (sslcheck.length === 2) {
          var nextlinkcheck = (response.data.next).toString().split(sslcheck[1])
          response.data.next = nextlinkcheck[1]
        } else {
          var nextlinkcheck1 = (response.data.next).toString().split(sslcheck[1] + ':' + sslcheck[2])
          response.data.next = nextlinkcheck1[1]
        }
      } else {
        response.data.next = null
      }
      if (response.data.previous != null && response.data.previous !== '') {
        if (sslcheck.length === 2) {
          var previouslinkcheck = (response.data.previous).toString().split(sslcheck[1])
          response.data.previous = previouslinkcheck[1]
        } else {
          var previouslinkcheck1 = (response.data.previous).toString().split(sslcheck[1] + ':' + sslcheck[2])
          response.data.previous = previouslinkcheck1[1]
        }
      } else {
        response.data.previous = null
      }
      Loading.hide()
      return response.data
    }
    Loading.hide()
    return response.data
  },
  handleAuthResponseError
)

axiosInstance.interceptors.request.use(
  function (config) {
    applyJsonContentType(config)
    setRequestHeader(config, 'language', lang)
    if (config.method === 'post' || config.method === 'patch' || config.method === 'put' || config.method === 'delete') {
      Loading.show()
    }
    return config
  },
  function (error) {
    Loading.hide()
    return Promise.reject(error)
  }
)

axiosInstance.interceptors.response.use(
  function (response) {
    Loading.hide()
    return response.data
  },
  function (error) {
    notifyRequestError(error)
    Loading.hide()
    return Promise.reject(error)
  }
)

axiosInstanceVersion.interceptors.request.use(
  function (config) {
    if (authGateOpen()) {
      if (config.method === 'post' || config.method === 'patch' || config.method === 'put' || config.method === 'delete') {
        Loading.show()
      }
      return config
    }
    Loading.hide()
    Bus.$emit('needLogin', true)
    return Promise.reject(new Error(i18n.t('notice.loginerror')))
  },
  function (error) {
    Loading.hide()
    return Promise.reject(error)
  }
)

axiosInstanceVersion.interceptors.response.use(
  function (response) {
    Loading.hide()
    return response.data
  },
  function (error) {
    Loading.hide()
    return Promise.reject(error)
  }
)

axiosFile.interceptors.request.use(
  function (config) {
    if (authGateOpen()) {
      setRequestHeader(config, 'Content-Type', 'application/vnd.ms-excel')
      setRequestHeader(config, 'token', LocalStorage.getItem('openid'))
      setRequestHeader(config, 'operator', LocalStorage.getItem('login_id'))
      setRequestHeader(config, 'session', LocalStorage.getItem('session') || '')
      setRequestHeader(config, 'language', lang)
      if (config.method === 'post' || config.method === 'patch' || config.method === 'put' || config.method === 'delete') {
        Loading.show()
      }
      return config
    }
    Loading.hide()
    Bus.$emit('needLogin', true)
    return Promise.reject(new Error(i18n.t('notice.loginerror')))
  },
  function (error) {
    Loading.hide()
    return Promise.reject(error)
  }
)

axiosFile.interceptors.response.use(
  function (response) {
    Loading.hide()
    return response
  },
  function (error) {
    notifyRequestError(error)
    Loading.hide()
    return Promise.reject(error)
  }
)

function getauth (url) {
  return axiosInstanceAuth.get(url)
}

function get (url) {
  return axiosInstance.get(url)
}

function versioncheck (url) {
  return axiosInstanceVersion.get(url)
}

function post (url, data) {
  return axiosInstance.post(url, data)
}

function postauth (url, data) {
  return axiosInstanceAuth.post(url, data)
}

function putauth (url, data) {
  return axiosInstanceAuth.put(url, data)
}

function patchauth (url, data) {
  return axiosInstanceAuth.patch(url, data)
}

function deleteauth (url) {
  return axiosInstanceAuth.delete(url)
}

function ViewPrintAuth (url) {
  return axiosInstanceAuth.get(url)
}

function scangetauth (url) {
  return axiosInstanceAuthScan.get(url)
}

function scanpostauth (url, data) {
  return axiosInstanceAuthScan.post(url, data)
}

function getfile (url, config = {}) {
  return axiosFile.get(url, config)
}

Vue.prototype.$axios = axios

export { baseurl, get, versioncheck, post, getauth, postauth, putauth, deleteauth, patchauth, ViewPrintAuth, getfile, scangetauth, scanpostauth }
