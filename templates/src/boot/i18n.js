import Vue from 'vue'
import VueI18n from 'vue-i18n'
import messages from 'src/i18n'
import { LocalStorage } from 'quasar'

Vue.use(VueI18n)

var lang = LocalStorage.getItem('lang')
var allowedLangs = ['zh-hans', 'zh-hant', 'en-US']
// 本地化部署：默认简体中文；仅保留简/繁/英
if (!LocalStorage.has('lang_default_zh') || !LocalStorage.has('lang') || !lang || allowedLangs.indexOf(lang) === -1) {
  LocalStorage.set('lang', 'zh-hans')
  LocalStorage.set('lang_default_zh', '1')
  lang = 'zh-hans'
}

const i18n = new VueI18n({
  locale: lang,
  fallbackLocale: 'zh-hans',
  messages
})

export default ({ app }) => {
  app.i18n = i18n
}

export { i18n }
