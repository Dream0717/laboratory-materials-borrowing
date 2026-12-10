<template>
  <q-page class="page-shell">
    <div class="page-shell-tabs">
      <q-tabs v-model="detaillink" dense align="left">
        <q-route-tab
          name="outbounddashboard"
          :label="$t('dashboards.outbound_statements')"
          icon="img:statics/dashboard/out_statement.png"
          :to="{ name: 'outbounddashboard' }"
          exact
        />
        <q-route-tab
          name="inbounddashboard"
          :label="$t('dashboards.inbound_statements')"
          icon="img:statics/dashboard/in_statement.svg"
          :to="{ name: 'inbounddashboard' }"
          exact
        />
        <q-route-tab
          name="inboundAndOutbound"
          :label="$t('dashboards.inbound_and_outbound_statements')"
          icon="img:statics/dashboard/in_and_out_statement.svg"
          :to="{ name: 'inboundAndOutbound' }"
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
export default {
  name: 'Pagedashboard',
  data () {
    return {
      detaillink: 'outbounddashboard'
    }
  }
}
</script>

