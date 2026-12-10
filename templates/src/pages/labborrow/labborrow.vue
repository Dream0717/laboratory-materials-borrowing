<template>
  <q-page class="page-shell">
    <div class="page-shell-tabs">
      <q-tabs v-model="detaillink" dense align="left">
        <q-route-tab v-if="isAuthenticated" name="labmyborrow" :label="$t('labborrow.myborrow')" icon="assignment" :to="{ name: 'labmyborrow' }" exact />
        <q-route-tab v-if="isAuthenticated" name="labresale" :label="$t('labborrow.resale')" icon="sell" :to="{ name: 'labresale' }" exact />
        <q-route-tab v-if="isManager" name="labapprove" :label="$t('labborrow.approve')" icon="fact_check" :to="{ name: 'labapprove' }" exact />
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
  name: 'Pagelabborrow',
  data () {
    return {
      detaillink: 'labmyborrow'
    }
  },
  computed: {
    isAuthenticated () {
      return LocalStorage.getItem('auth') === '1' && Boolean(LocalStorage.getItem('openid'))
    },
    isManager () {
      if (!this.isAuthenticated) return false
      const t = LocalStorage.getItem('staff_type') || ''
      return t === 'Master' || t === 'Admin' || t === '总管' || t === '管理员'
    }
  }
}
</script>

