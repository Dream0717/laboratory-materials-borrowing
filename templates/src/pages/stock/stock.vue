<template>
  <q-page class="page-shell">
    <div class="page-shell-tabs">
      <q-tabs v-model="detaillink" dense align="left">
        <q-route-tab name="stocklist" :label="$t('stock.stocklist')" icon="img:statics/stock/stocklist.png" :to="{ name: 'stocklist' }" exact />
        <q-route-tab v-if="isManager" name="cyclecount" :label="$t('cyclecount')" icon="img:statics/stock/cyclecount.png" :to="{ name: 'cyclecount' }" exact />
        <q-route-tab v-if="isManager" name="stockbatchinbound" :label="$t('labborrow.inbound')" icon="add_box" :to="{ name: 'stockbatchinbound' }" exact />
        <q-route-tab v-if="isManager" name="stockmaterialnew" :label="$t('labborrow.new_material')" icon="playlist_add" :to="{ name: 'stockmaterialnew' }" exact />
      </q-tabs>
    </div>
    <div class="main-table">
      <router-view />
    </div>
  </q-page>
</template>

<script>
import { LocalStorage } from 'quasar'

export default {
  name: 'Pagestock',
  data () {
    return {
      detaillink: 'stocklist'
    }
  },
  computed: {
    isManager () {
      const t = LocalStorage.getItem('staff_type') || ''
      return t === 'Master' || t === 'Admin' || t === '总管' || t === '管理员'
    }
  }
}
</script>

