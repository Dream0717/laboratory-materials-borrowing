<template>
  <q-page class="page-shell">
    <div class="page-shell-tabs">
      <q-tabs v-model="detaillink" dense align="left">
        <q-route-tab name="warehouseset" :label="$t('warehouse.warehouse')" icon="img:statics/warehouse/warehouseset.png" :to="{ name: 'warehouseset' }" exact />
        <q-route-tab name="binset" :label="$t('warehouse.binset')" icon="img:statics/warehouse/binset.png" :to="{ name: 'binset' }" exact />
        <q-route-tab name="binsize" :label="$t('warehouse.binsize')" icon="img:statics/warehouse/binsize.png" :to="{ name: 'binsize' }" exact />
        <q-route-tab name="property" :label="$t('warehouse.property')" icon="img:statics/warehouse/property.png" :to="{ name: 'property' }" exact />
      </q-tabs>
    </div>
    <div class="main-table">
      <router-view />
    </div>
  </q-page>
</template>

<script>
export default {
  name: 'Pagewarehouse',
  data () {
    return {
      detaillink: 'warehouseset'
    }
  }
}
</script>

