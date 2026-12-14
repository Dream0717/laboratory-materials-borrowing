<template>
  <div>
    <transition appear enter-active-class="animated fadeIn">
      <q-table
        class="my-sticky-header-column-table shadow-24 align-fix-table"
        :data="tableRows"
        row-key="id"
        :columns="columns"
        hide-header
        hide-bottom
        flat
        bordered
        :pagination="{ rowsPerPage: 0 }"
        :table-style="{ height: height }"
      >
        <template v-slot:top>
          <div class="text-subtitle1">{{ $t('labborrow.batch_inbound') }}</div>
          <q-space />
          <q-btn outline color="primary" icon="add" :label="$t('labborrow.add_serial')" @click="addSerial" />
          <q-btn class="q-ml-sm" color="primary" icon="cloud_upload" :label="$t('submit')" :loading="loading" @click="submit" />
        </template>

        <template v-slot:body>
          <q-tr>
            <q-td colspan="100%" style="padding: 12px 16px; vertical-align: top;">
              <div class="form-stack" style="max-width: 520px">
                <div class="text-subtitle2">产品信息</div>

                <q-select
                  dense
                  outlined
                  stack-label
                  hide-bottom-space
                  use-input
                  hide-selected
                  fill-input
                  input-debounce="0"
                  new-value-mode="add-unique"
                  v-model="form.product_type"
                  :options="filteredTypes"
                  :label="$t('labborrow.product_type')"
                  @filter="filterTypes"
                  @filter-abort="abortFilter"
                  @input-value="v => { typeInput = v }"
                  @new-value="onNewType"
                  @input="onTypePicked"
                  @blur="commitType"
                />

                <q-select
                  dense
                  outlined
                  stack-label
                  hide-bottom-space
                  use-input
                  hide-selected
                  fill-input
                  input-debounce="0"
                  new-value-mode="add-unique"
                  v-model="form.product_name"
                  :options="filteredNames"
                  :label="$t('labborrow.product_name')"
                  @filter="filterNames"
                  @filter-abort="abortFilter"
                  @input-value="v => { nameInput = v }"
                  @new-value="onNewName"
                  @input="onNamePicked"
                  @blur="commitName"
                />

                <q-input dense outlined stack-label hide-bottom-space v-model="form.valuation" type="number" :label="$t('labborrow.valuation')" @input="syncDeposit" />
                <q-input dense outlined stack-label hide-bottom-space v-model="form.deposit_amount" type="number" :label="$t('labborrow.deposit_amount')" />
                <q-select dense outlined stack-label hide-bottom-space emit-value map-options v-model="form.location" :options="locationOptions" :label="$t('labborrow.location')" />

                <q-separator class="q-my-sm" />
                <div class="text-subtitle2">{{ $t('labborrow.serial_no') }}</div>

                <div v-for="(row, idx) in serials" :key="idx" class="row items-center q-col-gutter-sm q-mb-sm">
                  <div class="col">
                    <q-input
                      dense
                      outlined
                      stack-label
                      hide-bottom-space
                      v-model="row.serial_no"
                      :label="$t('labborrow.serial_n', { n: idx + 1 })"
                    />
                  </div>
                  <div class="col-auto">
                    <q-btn flat dense round color="negative" icon="remove" @click="removeSerial(idx)" :disable="serials.length <= 1" />
                  </div>
                </div>
              </div>
            </q-td>
          </q-tr>
        </template>
      </q-table>
    </transition>
  </div>
</template>

<script>
import { getauth, postauth } from 'boot/axios_request'
import { Notify } from 'quasar'

export default {
  name: 'LabInbound',
  data () {
    return {
      form: {
        product_type: '',
        product_name: '',
        valuation: 0,
        deposit_amount: 0,
        location: '实验室',
        remark: ''
      },
      serials: [{ serial_no: '' }],
      loading: false,
      height: this.$q.screen.height - 220 + 'px',
      tableRows: [{ id: 1 }],
      columns: [{ name: 'content', label: '', field: 'content', align: 'left' }],
      locationOptions: [
        { label: this.$t('labborrow.location_lab'), value: '实验室' },
        { label: this.$t('labborrow.location_virtual'), value: '虚拟库' }
      ],
      depositRatio: 0.4,
      typeOptions: [],
      nameOptions: [],
      namesByType: {},
      pricingByKey: {},
      pricingByName: {},
      filteredTypes: [],
      filteredNames: [],
      typeInput: '',
      nameInput: '',
      pricingLocked: false
    }
  },
  computed: {
    allTypes () {
      return (this.typeOptions || []).slice()
    },
    allNames () {
      if (this.form.product_type && this.namesByType[this.form.product_type]) {
        return this.namesByType[this.form.product_type].slice()
      }
      return (this.nameOptions || []).slice()
    }
  },
  methods: {
    abortFilter () {},
    loadOptions () {
      getauth('labborrow/material/options/').then(res => {
        this.typeOptions = res.types || []
        this.nameOptions = res.names || []
        this.namesByType = res.names_by_type || {}
        this.pricingByKey = res.pricing_by_key || {}
        this.pricingByName = res.pricing_by_name || {}
        if (res.locations && res.locations.length) this.locationOptions = res.locations
        this.filteredTypes = this.allTypes.slice()
        this.filteredNames = this.allNames.slice()
      }).catch(() => {})
    },
    filterTypes (val, update) {
      update(() => {
        const all = this.allTypes
        const needle = (val || '').trim().toLowerCase()
        this.filteredTypes = needle
          ? all.filter(v => String(v).toLowerCase().includes(needle))
          : all.slice()
      })
    },
    filterNames (val, update) {
      update(() => {
        const all = this.allNames
        const needle = (val || '').trim().toLowerCase()
        this.filteredNames = needle
          ? all.filter(v => String(v).toLowerCase().includes(needle))
          : all.slice()
      })
    },
    onNewType (val, done) {
      const v = String(val || '').trim()
      if (!v) return
      done(v, 'add-unique')
    },
    onNewName (val, done) {
      const v = String(val || '').trim()
      if (!v) return
      done(v, 'add-unique')
    },
    onTypePicked () {
      this.filteredNames = this.allNames.slice()
      this.applyExistingPricing()
    },
    onNamePicked () {
      this.applyExistingPricing()
    },
    commitType () {
      const v = String(this.typeInput || this.form.product_type || '').trim()
      if (!v) return
      this.form.product_type = v
      this.applyExistingPricing()
    },
    commitName () {
      const v = String(this.nameInput || this.form.product_name || '').trim()
      if (!v) return
      this.form.product_name = v
      this.applyExistingPricing()
    },
    applyExistingPricing () {
      const t = String(this.form.product_type || '').trim()
      const n = String(this.form.product_name || '').trim()
      if (!n) return
      let info = null
      if (t) info = this.pricingByKey[t + '||' + n]
      if (!info) info = this.pricingByName[n]
      if (!info) {
        this.pricingLocked = false
        return
      }
      if (info.product_type && !t) {
        this.form.product_type = info.product_type
      }
      this.form.valuation = Number(info.valuation || 0)
      this.form.deposit_amount = Number(info.deposit_amount || 0)
      this.pricingLocked = true
    },
    syncDeposit () {
      // 已从库存带出时，手动改面价仍按比例重算押金；选中同名产品时会被 applyExistingPricing 覆盖
      this.pricingLocked = false
      const v = Number(this.form.valuation || 0)
      this.form.deposit_amount = Math.round(v * this.depositRatio * 100) / 100
    },
    addSerial () {
      this.serials.push({ serial_no: '' })
    },
    removeSerial (idx) {
      this.serials.splice(idx, 1)
    },
    submit () {
      this.commitType()
      this.commitName()
      if (!this.form.product_type || !this.form.product_name) {
        Notify.create({ message: this.$t('labborrow.fill_type_name'), color: 'warning' })
        return
      }
      if (!this.serials.length) {
        Notify.create({ message: this.$t('labborrow.batch_need_row'), color: 'warning' })
        return
      }
      const deposit = (!this.form.deposit_amount && this.form.valuation)
        ? Math.round(Number(this.form.valuation) * this.depositRatio * 100) / 100
        : this.form.deposit_amount
      const items = this.serials.map(s => ({
        product_type: this.form.product_type,
        product_name: this.form.product_name,
        serial_no: (s.serial_no || '').trim(),
        valuation: this.form.valuation,
        deposit_amount: deposit,
        location: this.form.location,
        remark: this.form.remark
      }))
      this.loading = true
      postauth('labborrow/material/batch_inbound/', { items }).then(res => {
        Notify.create({
          message: this.$t('labborrow.batch_ok', { count: res.count }),
          color: 'positive',
          icon: 'check'
        })
        this.serials = [{ serial_no: '' }]
        this.loading = false
        this.loadOptions()
        this.$router.push({ name: 'stocklist' })
      }).catch(() => { this.loading = false })
    }
  },
  mounted () {
    this.loadOptions()
    getauth('labborrow/settings/').then(res => {
      if (res && res.deposit_ratio) this.depositRatio = Number(res.deposit_ratio)
    }).catch(() => {})
  }
}
</script>

