<template>
  <q-page class="page-shell">
    <div class="page-shell-tabs">
      <q-tabs v-model="detaillink" dense align="left">
        <q-route-tab name="capitallist" :label="$t('finance.capital')" icon="img:statics/capital/capital.png" :to="{ name: 'capitallist' }" exact />
        <q-route-tab name="freight" :label="$t('finance.freight')" icon="img:statics/capital/freight.png" :to="{ name: 'freight' }" exact />
      </q-tabs>
    </div>
    <div class="main-table">
      <router-view />
    </div>
  </q-page>
</template>

<script>
export default {
  name: 'Pagecapital',
  data () {
    return {
      detaillink: 'capitallist'
    }
  }
}
</script>

