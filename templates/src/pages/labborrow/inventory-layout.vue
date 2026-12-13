<template>
  <q-page class="page-shell">
    <div class="page-shell-tabs">
      <q-tabs v-model="tab" dense align="left">
        <q-route-tab
          name="stocklist"
          :label="$t('menuItem.stock_query')"
          icon="inventory_2"
          :to="{ name: 'stocklist' }"
          exact
        />
        <q-route-tab
          v-if="isManager"
          name="stockbatchinbound"
          :label="$t('labborrow.batch_inbound')"
          icon="add_box"
          :to="{ name: 'stockbatchinbound' }"
          exact
        />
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
  name: 'InventoryLayout',
  data () {
    return { tab: 'stocklist' }
  },
  computed: {
    isManager () {
      const role = LocalStorage.getItem('staff_type') || ''
      return ['Master', 'Admin', '总管', '管理员', 'system'].includes(role)
    }
  }
}
</script>
