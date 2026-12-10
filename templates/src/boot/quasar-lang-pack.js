import Quasar from 'quasar'

import { LocalStorage } from 'quasar'

export default async () => {
  const stored = LocalStorage.getItem('lang')
  const langIso = (stored === 'zh-hans' || stored === 'zh-hant' || stored === 'en-US')
    ? (stored === 'zh-hant' ? 'zh-hans' : stored)
    : 'zh-hans'

  try {
    await import(
      /* webpackInclude: /(zh-hans|en-US)\.js$/ */
      `quasar/lang/${langIso}`
      )
      .then(lang => {
        Quasar.lang.set(lang.default)
      })
  }
  catch (err) {
    // Requested Quasar Language Pack does not exist,
    // let's not break the app, so catching error
  }
}
