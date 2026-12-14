import Quasar from 'quasar'
import { LocalStorage } from 'quasar'

const langLoaders = {
  'zh-hans': () => import('quasar/lang/zh-hans'),
  'zh-hant': () => import('quasar/lang/zh-hant'),
  'en-US': () => import('quasar/lang/en-US')
}

export default async () => {
  const stored = LocalStorage.getItem('lang')
  const langIso = (stored === 'zh-hans' || stored === 'zh-hant' || stored === 'en-US')
    ? stored
    : 'zh-hans'

  try {
    const loader = langLoaders[langIso] || langLoaders['zh-hans']
    const lang = await loader()
    Quasar.lang.set(lang.default)
  } catch (err) {
    // Requested Quasar Language Pack does not exist — keep app usable
  }
}
