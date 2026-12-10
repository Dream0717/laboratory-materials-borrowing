<template>
  <q-page class="page-shell">
    <div class="page-shell-tabs">
      <q-tabs v-model="detaillink" dense align="left">
        <q-route-tab name="company" :label="$t('baseinfo.company_info')" icon="img:statics/baseinfo/company.png" :to="{ name: 'company' }" exact />
        <q-route-tab name="supplier" :label="$t('baseinfo.supplier')" icon="img:statics/baseinfo/supplier.png" :to="{ name: 'supplier' }" exact />
        <q-route-tab name="customer" :label="$t('baseinfo.customer')" icon="img:statics/baseinfo/customer.png" :to="{ name: 'customer' }" exact />
      </q-tabs>
    </div>
    <div class="main-table">
      <router-view />
    </div>
  </q-page>
</template>

<script>
export default {
  name: 'Pagebaseinfo',
  data () {
    return {
      detaillink: 'company'
    }
  }
}
</script>

