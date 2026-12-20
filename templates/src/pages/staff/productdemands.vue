<template>
  <div>
    <q-table
      class="my-sticky-header-column-table shadow-24 align-fix-table"
      :data="rows"
      row-key="id"
      :loading="loading"
      :columns="columns"
      flat
      bordered
      hide-bottom
      :pagination="{ rowsPerPage: 0 }"
      :table-style="{ height: height }"
    >
      <template v-slot:top>
        <q-btn v-if="canSubmitDemand" color="primary" icon="add" :label="$t('labborrow.demand_add')" @click="openDialog" />
        <q-space />
        <q-btn-group v-if="canReviewDemands" push>
          <q-btn :label="$t('labborrow.demand_all')" :outline="status !== ''" color="grey-8" @click="setStatus('')" />
          <q-btn :label="$t('labborrow.demand_pending')" :outline="status !== 'pending'" color="primary" @click="setStatus('pending')" />
          <q-btn :label="$t('labborrow.demand_purchased')" :outline="status !== 'purchased'" color="positive" @click="setStatus('purchased')" />
          <q-btn :label="$t('labborrow.demand_rejected')" :outline="status !== 'rejected'" color="negative" @click="setStatus('rejected')" />
        </q-btn-group>
        <q-space />
        <q-btn-group push>
          <q-btn :label="$t('refresh')" icon="refresh" @click="load" />
        </q-btn-group>
      </template>
      <template v-slot:body-cell-product_link="props">
        <q-td :props="props" class="text-center">
          <a v-if="props.row.product_link" :href="props.row.product_link" target="_blank" rel="noopener noreferrer">{{ $t('labborrow.demand_open_link') }}</a>
          <span v-else>-</span>
        </q-td>
      </template>
      <template v-slot:body-cell-routing="props">
        <q-td :props="props" class="text-center">
          {{ props.row.is_incoming ? $t('labborrow.demand_received') : $t('labborrow.demand_submitted') }}
        </q-td>
      </template>
      <template v-slot:body-cell-status="props">
        <q-td :props="props" class="text-center">
          <q-badge :color="statusColor(props.row.status)">{{ statusLabel(props.row.status) }}</q-badge>
          <div v-if="props.row.review_remark" class="text-caption text-grey-7">{{ props.row.review_remark }}</div>
        </q-td>
      </template>
      <template v-slot:body-cell-action="props">
        <q-td :props="props" class="text-center">
          <template v-if="props.row.is_incoming && props.row.status === 'pending'">
            <q-btn dense flat color="positive" icon="shopping_cart" :label="$t('labborrow.demand_mark_purchased')" @click="review(props.row, 'purchased')" />
            <q-btn dense flat color="negative" icon="block" :label="$t('labborrow.demand_reject')" @click="review(props.row, 'rejected')" />
          </template>
          <span v-else class="text-grey">{{ props.row.reviewed_by || '-' }}</span>
        </q-td>
      </template>
    </q-table>

    <q-dialog v-model="dlg" persistent>
      <q-card class="product-demand-dialog">
        <q-card-section class="row items-center">
          <div class="text-h6">{{ $t('labborrow.demand_add') }}</div>
          <q-space />
          <q-btn flat round dense icon="close" v-close-popup />
        </q-card-section>
        <q-separator />
        <q-card-section class="q-gutter-md product-demand-dialog__body">
          <q-card v-for="(item, index) in draftItems" :key="index" flat bordered>
            <q-card-section class="row items-center q-pb-none">
              <div class="text-subtitle1">{{ $t('labborrow.demand_item') }} {{ index + 1 }}</div>
              <q-space />
              <q-btn v-if="draftItems.length > 1" flat round dense color="negative" icon="delete" @click="removeItem(index)" />
            </q-card-section>
            <q-card-section class="row q-col-gutter-md">
              <div class="col-12 col-md-6">
                <q-input dense outlined v-model="item.product_name" :label="$t('labborrow.demand_product_name')" maxlength="255" />
              </div>
              <div class="col-12 col-md-3">
                <q-input dense outlined v-model="item.price" type="number" min="0" step="0.01" :label="$t('labborrow.demand_price')" />
              </div>
              <div class="col-12 col-md-3">
                <q-input dense outlined v-model="item.product_link" type="url" :label="$t('labborrow.demand_link')" />
              </div>
              <div class="col-12">
                <q-input dense outlined type="textarea" autogrow v-model="item.purpose" :label="$t('labborrow.demand_purpose')" maxlength="5000" />
              </div>
            </q-card-section>
          </q-card>
          <q-btn outline color="primary" icon="add" :label="$t('labborrow.demand_add_row')" :disable="draftItems.length >= 50" @click="addItem" />
        </q-card-section>
        <q-separator />
        <q-card-actions align="right" class="q-pa-md">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('submit')" :loading="submitting" @click="submit" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </div>
</template>

<script>
import { getauth, postauth } from 'boot/axios_request'
import { LocalStorage, Notify } from 'quasar'

const emptyItem = () => ({ product_name: '', purpose: '', price: '', product_link: '' })

export default {
  name: 'PageProductDemands',
  computed: {
    canReviewDemands () {
      return ['Admin', 'Master', '管理员', '总管', 'system'].includes(LocalStorage.getItem('staff_type') || '')
    },
    canSubmitDemand () {
      return ['Sales', 'Technical', 'Admin', '销售', '技术', '管理员'].includes(LocalStorage.getItem('staff_type') || '')
    }
  },
  data () {
    return {
      loading: false,
      submitting: false,
      dlg: false,
      status: '',
      rows: [],
      draftItems: [emptyItem()],
      height: this.$q.screen.height - 220 + 'px',
      columns: [
        { name: 'product_name', label: this.$t('labborrow.demand_product_name'), field: 'product_name', align: 'left' },
        { name: 'purpose', label: this.$t('labborrow.demand_purpose'), field: 'purpose', align: 'left' },
        { name: 'price', label: this.$t('labborrow.demand_price'), field: row => row.price || '-', align: 'center' },
        { name: 'product_link', label: this.$t('labborrow.demand_link'), field: 'product_link', align: 'center' },
        { name: 'routing', label: this.$t('labborrow.demand_direction'), field: 'recipient_role', align: 'center' },
        { name: 'submitter_name', label: this.$t('labborrow.suggestion_submitter'), field: 'submitter_name', align: 'center' },
        { name: 'status', label: this.$t('labborrow.status'), field: 'status', align: 'center' },
        { name: 'create_time', label: this.$t('createtime'), field: 'create_time', align: 'center' },
        { name: 'action', label: this.$t('action'), field: 'action', align: 'center' }
      ]
    }
  },
  methods: {
    load () {
      this.loading = true
      const query = this.status ? '?status=' + encodeURIComponent(this.status) : ''
      getauth('labborrow/product-demands/' + query).then(res => {
        this.rows = res.results || []
      }).catch(() => {
        this.rows = []
      }).finally(() => {
        this.loading = false
      })
    },
    setStatus (status) {
      this.status = status
      this.load()
    },
    statusLabel (status) {
      return this.$t('labborrow.demand_' + status)
    },
    statusColor (status) {
      return status === 'purchased' ? 'positive' : (status === 'rejected' ? 'negative' : 'orange')
    },
    openDialog () {
      this.draftItems = [emptyItem()]
      this.dlg = true
    },
    addItem () {
      this.draftItems.push(emptyItem())
    },
    removeItem (index) {
      this.draftItems.splice(index, 1)
    },
    submit () {
      const items = this.draftItems.map(item => ({
        product_name: (item.product_name || '').trim(),
        purpose: (item.purpose || '').trim(),
        price: (item.price || '').toString().trim(),
        product_link: (item.product_link || '').trim()
      }))
      const emptyIndex = items.findIndex(item => !item.product_name || !item.purpose)
      if (emptyIndex !== -1) {
        Notify.create({ message: this.$t('labborrow.demand_required', { row: emptyIndex + 1 }), color: 'warning' })
        return
      }
      this.submitting = true
      postauth('labborrow/product-demands/', { items }).then(res => {
        Notify.create({ message: res.detail || this.$t('labborrow.demand_submitted_success'), color: 'positive', icon: 'check' })
        this.dlg = false
        this.load()
      }).catch(err => {
        Notify.create({ message: (err && (err.detail || err.message)) || this.$t('labborrow.demand_failed'), color: 'negative' })
      }).finally(() => {
        this.submitting = false
      })
    },
    review (row, action) {
      const isReject = action === 'rejected'
      this.$q.dialog({
        title: isReject ? this.$t('labborrow.demand_reject') : this.$t('labborrow.demand_mark_purchased'),
        message: this.$t('labborrow.demand_review_confirm', { name: row.product_name }),
        prompt: { model: '', type: 'text', label: this.$t('labborrow.demand_review_remark') },
        cancel: true,
        persistent: true
      }).onOk(remark => {
        postauth('labborrow/product-demands/' + row.id + '/review/', { action, remark: remark || '' }).then(res => {
          Notify.create({ message: res.detail || this.$t('labborrow.demand_reviewed'), color: 'positive', icon: 'check' })
          this.load()
        }).catch(err => {
          Notify.create({ message: (err && (err.detail || err.message)) || this.$t('labborrow.demand_failed'), color: 'negative' })
        })
      })
    }
  },
  mounted () {
    this.load()
  }
}
</script>

<style scoped>
.product-demand-dialog {
  display: flex;
  flex-direction: column;
  width: min(760px, calc(100vw - 32px));
  max-width: calc(100vw - 32px);
  max-height: 86vh;
}

.product-demand-dialog__body {
  overflow-y: auto;
  min-height: 0;
}
</style>
