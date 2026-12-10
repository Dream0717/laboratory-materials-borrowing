<template>
  <q-page class="page-shell">
    <template>
      <div class="page-shell-tabs"><div>
          <q-tabs v-model="detaillink">
            <transition appear enter-active-class="animated zoomIn">
              <q-route-tab
                name="driverlist"
                :label="$t('driver.driver')"
                icon="img:statics/staff/driver.png"
                :to="{ name: 'driverlist' }"
                exact
              />
            </transition>
            <transition appear enter-active-class="animated zoomIn">
              <q-route-tab
                name="dispatchlist"
                :label="$t('driver.dispatchlist')"
                icon="img:statics/outbound/dispatchlist.png"
                :to="{ name: 'dispatchlist' }"
                exact
              />
            </transition>
          </q-tabs>
        </div>
      </div>
    </template>
    <div class="main-table"><router-view /></div>
  </q-page>
</template>

<script>
export default {
  name: 'Pagedriver',
  data () {
    return {
      detaillink: 'driverlist'
    }
  },
  methods: {}
}
</script>


