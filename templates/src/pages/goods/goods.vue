<template>
  <q-page class="page-shell">
    <div class="page-shell-tabs">
      <q-tabs v-model="detaillink" dense align="left">
        <q-route-tab
          name="goodslist"
          :label="$t('menuItem.goods')"
          icon="img:statics/goods/goodslist.png"
          :to="{ name: 'goodslist' }"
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
  name: 'Pagegoods',
  data () {
    return {
      detaillink: 'goodslist'
    }
  }
}
</script>

