<template>
  <q-page class="flex flex-center">
    <div style="margin-top: -4%; text-align: center;">
      <img
        src="statics/brand/hikrobot-logo.png"
        class="hik-logo-home q-mb-lg"
        alt="HIKROBOT"
        style="max-height: 110px; max-width: 420px; width: auto; height: auto;"
      />
      <div class="q-mb-lg" style="color: #4C5875; font-size: 18px; letter-spacing: 2px;">
        {{ $t('index.index_title') }}
      </div>
      <div class="flex flex-center">
        <lottie-web-cimo ref="lottie_web" style="width: 50%; max-width: 80%" />
      </div>
    </div>
    <div style="position: absolute; right: 2%; bottom: 8%; font-size: 16px; color: #4C5875;">
      —— &nbsp;&nbsp; 库存管理 · 物料借用 &nbsp; &nbsp;——
    </div>
  </q-page>
</template>
<script>
import LottieWebCimo from 'components/lottie-web-cimo'
import { database } from '../db/database'
import { Platform, LocalStorage, Screen } from 'quasar'

export default {
  name: 'PageIndex',
  components: { LottieWebCimo },
  data () {
    return {
      cleardata: [],
      height: '',
      width: '100%'
    }
  },
  created () {
    LocalStorage.set('menulink', '')
  },
  mounted () {
    var _this = this
    var page = database.getInstance().get().test
    page.toArray().then(res => {
      if (res.length > 0) {
        this.cleardata = []
        page.each(result => {
          this.cleardata.push(result.id)
        })
        page.bulkDelete(this.cleardata)
        this.cleardata = []
      } else {
        page.add({ id: 1, test: 'next' })
      }
    })
    if (Platform.is.electron) {
      _this.height = String(Screen.height) + 'px'
    } else {
      _this.height = Screen.height + '' + 'px'
    }
  }
}
</script>

