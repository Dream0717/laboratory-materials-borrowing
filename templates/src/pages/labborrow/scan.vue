<template>
  <div class="q-pa-md" style="max-width: 720px">
    <q-card flat bordered class="shadow-24">
      <q-card-section>
        <div class="text-h6">{{ $t('labborrow.scan') }}</div>
        <div class="text-caption text-grey">{{ $t('labborrow.scan_tip') }}</div>
      </q-card-section>
      <q-card-section class="form-stack">
        <q-input
          outlined
          dense
          stack-label
          hide-bottom-space
          autofocus
          v-model="barcode"
          :label="$t('labborrow.barcode')"
          @keyup.enter="lookup"
        >
          <template v-slot:append>
            <q-icon name="search" class="cursor-pointer" @click="lookup" />
          </template>
        </q-input>
        <q-btn color="primary" icon="qr_code_scanner" :label="$t('labborrow.lookup')" :loading="loading" @click="lookup" />
      </q-card-section>
      <q-separator v-if="material" />
      <q-card-section v-if="material">
        <div class="text-subtitle1">{{ material.barcode }}</div>
        <div class="q-mt-sm">{{ $t('labborrow.product_type') }}：{{ material.product_type }}</div>
        <div>{{ $t('labborrow.product_name') }}：{{ material.product_name }}</div>
        <div>{{ $t('labborrow.serial_no') }}：{{ material.serial_no }}</div>
        <div>{{ $t('labborrow.status') }}：{{ statusLabel(material.status) }}</div>
        <div>{{ $t('labborrow.deposit_amount') }}：{{ material.deposit_amount }}</div>
        <div>{{ $t('labborrow.location') }}：{{ material.location || '-' }}</div>
        <div class="q-mt-md q-gutter-sm">
          <q-btn v-if="material.status === 'in_stock'" color="primary" :label="$t('labborrow.borrow')" @click="borrowNow" />
          <q-btn outline color="primary" :label="$t('labborrow.go_catalog')" :to="{ name: 'labcatalog' }" />
        </div>
      </q-card-section>
    </q-card>

    <q-dialog v-model="borrowForm">
      <q-card style="min-width: 360px">
        <q-card-section>
          <div class="text-h6">{{ $t('labborrow.borrow') }}</div>
        </q-card-section>
        <q-card-section>
          <q-input dense outlined v-model="due_date" type="date" :label="$t('labborrow.due_date')" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('submit')" @click="submitBorrow" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </div>
</template>

<script>
import { getauth, postauth } from 'boot/axios_request'
import { LocalStorage, Notify } from 'quasar'

export default {
  name: 'LabScan',
  data () {
    return {
      barcode: '',
      material: null,
      loading: false,
      borrowForm: false,
      due_date: ''
    }
  },
  methods: {
    statusLabel (s) {
      return this.$t('labborrow.status_' + s) || s
    },
    lookup () {
      const code = (this.barcode || '').trim()
      if (!code) {
        Notify.create({ message: this.$t('labborrow.barcode_required'), color: 'warning' })
        return
      }
      this.loading = true
      getauth('labborrow/material/by_barcode/?barcode=' + encodeURIComponent(code)).then(res => {
        this.material = res
        this.loading = false
      }).catch(() => {
        this.material = null
        this.loading = false
      })
    },
    borrowNow () {
      const d = new Date()
      d.setDate(d.getDate() + 7)
      this.due_date = d.toISOString().slice(0, 10)
      this.borrowForm = true
    },
    submitBorrow () {
      postauth('labborrow/borrow/', {
        material_id: this.material.id,
        due_date: this.due_date,
        borrower_name: LocalStorage.getItem('login_name') || ''
      }).then(() => {
        Notify.create({ message: this.$t('labborrow.borrow_created'), color: 'positive' })
        this.borrowForm = false
        this.$router.push({ name: 'labmyborrow' })
      })
    }
  }
}
</script>

