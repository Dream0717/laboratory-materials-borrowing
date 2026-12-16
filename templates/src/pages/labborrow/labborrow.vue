<template>
  <q-page class="page-shell">
    <div class="page-shell-tabs">
      <q-tabs v-model="detaillink" dense align="left">
        <q-route-tab v-if="isAuthenticated" name="labmyborrow" :label="$t('labborrow.myborrow')" icon="assignment" :to="{ name: 'labmyborrow' }" exact />
        <q-route-tab v-if="isManager" name="labborrowdetail" icon="list_alt" :to="{ name: 'labborrowdetail' }" exact>
          <div class="row items-center no-wrap">
            <span>{{ $t('labborrow.borrow_detail') }}</span>
            <q-badge v-if="(notify.pending_deposit || 0) > 0" color="orange" class="q-ml-xs">{{ notify.pending_deposit }}</q-badge>
          </div>
        </q-route-tab>
        <q-route-tab v-if="isManager" name="labapprove" icon="fact_check" :to="{ name: 'labapprove' }" exact>
          <div class="row items-center no-wrap">
            <span>{{ $t('labborrow.approve') }}</span>
            <q-badge v-if="approveBadge > 0" color="red" class="q-ml-xs">{{ approveBadge }}</q-badge>
          </div>
        </q-route-tab>
      </q-tabs>
    </div>
    <div class="main-table">
      <router-view />
    </div>
  </q-page>
</template>

<script>
import { LocalStorage } from 'quasar'
import Bus from 'boot/bus.js'

export default {
  name: 'Pagelabborrow',
  data () {
    return {
      detaillink: 'labmyborrow',
      notify: {
        pending_deposit: 0,
        pending_approve: 0,
        pending_return: 0,
        extend_pending: 0,
        resale_pending: 0,
        damage_pending: 0
      }
    }
  },
  computed: {
    isAuthenticated () {
      return LocalStorage.getItem('auth') === '1' && Boolean(LocalStorage.getItem('openid'))
    },
    isManager () {
      if (!this.isAuthenticated) return false
      const t = LocalStorage.getItem('staff_type') || ''
      return ['Master', 'Admin', '总管', '管理员', 'system'].includes(t)
    },
    approveBadge () {
      return (this.notify.pending_approve || 0) +
        (this.notify.pending_return || 0) +
        (this.notify.extend_pending || 0) +
        (this.notify.resale_pending || 0) +
        (this.notify.damage_pending || 0)
    }
  },
  methods: {
    updateNotifyCounts (counts) {
      this.notify = Object.assign({}, this.notify, counts || {})
    }
  },
  mounted () {
    Bus.$on('notifyCountsUpdated', this.updateNotifyCounts)
    Bus.$emit('refreshNotifyCounts')
  },
  beforeDestroy () {
    Bus.$off('notifyCountsUpdated', this.updateNotifyCounts)
  }
}
</script>
