<template>
  <div>
    <transition appear enter-active-class="animated fadeIn">
      <q-table
        class="my-sticky-header-column-table shadow-24"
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
          <div class="text-subtitle1">{{ $t('labborrow.new_material') }}</div>
          <q-space />
          <q-btn flat icon="refresh" label="重置" @click="reset" />
          <q-btn class="q-ml-sm" color="primary" :label="$t('submit')" :loading="loading" @click="submit" />
        </template>

        <template v-slot:body>
          <q-tr>
            <q-td colspan="100%" style="padding: 12px 16px; vertical-align: top;">
              <div class="form-stack" style="max-width: 520px">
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

                <q-input dense outlined stack-label hide-bottom-space v-model="form.serial_no" :label="$t('labborrow.serial_no')" />
                <q-input dense outlined stack-label hide-bottom-space v-model="form.valuation" type="number" :label="$t('labborrow.valuation')" @input="syncDeposit" />
                <q-input dense outlined stack-label hide-bottom-space v-model="form.deposit_amount" type="number" :label="$t('labborrow.deposit_amount')" />
                <q-select dense outlined stack-label hide-bottom-space v-model="form.location" :options="locationOptions" :label="$t('labborrow.location')" />
                <q-input dense outlined stack-label hide-bottom-space v-model="form.remark" :label="$t('labborrow.remark')" />
                <barcode-display align="left" :value="previewBarcode === '-' ? '' : previewBarcode" />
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
import { LocalStorage, Notify } from 'quasar'
import BarcodeDisplay from 'components/BarcodeDisplay.vue'

export default {
  name: 'StockMaterialNew',
  components: { BarcodeDisplay },
  data () {
    return {
      loading: false,
      height: this.$q.screen.height - 220 + 'px',
      tableRows: [{ id: 1 }],
      columns: [{ name: 'content', label: '', field: 'content', align: 'left' }],
      locationOptions: ['实验室', '虚拟库'],
      depositRatio: 0.4,
      typeOptions: [],
      nameOptions: [],
      namesByType: {},
      filteredTypes: [],
      filteredNames: [],
      typeInput: '',
      nameInput: '',
      form: {
        product_type: '',
        product_name: '',
        serial_no: '',
        valuation: 0,
        deposit_amount: 0,
        location: '实验室',
        remark: ''
      }
    }
  },
  computed: {
    previewBarcode () {
      const f = this.form
      if (!f.product_type || !f.product_name || !f.serial_no) return '-'
      return `${f.product_type}${f.product_name}${f.serial_no}`
    },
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
    },
    onNamePicked () {},
    commitType () {
      const v = String(this.typeInput || this.form.product_type || '').trim()
      if (!v) return
      this.form.product_type = v
    },
    commitName () {
      const v = String(this.nameInput || this.form.product_name || '').trim()
      if (!v) return
      this.form.product_name = v
    },
    syncDeposit () {
      const v = Number(this.form.valuation || 0)
      this.form.deposit_amount = Math.round(v * this.depositRatio * 100) / 100
    },
    reset () {
      this.form = {
        product_type: '',
        product_name: '',
        serial_no: '',
        valuation: 0,
        deposit_amount: 0,
        location: '实验室',
        remark: ''
      }
      this.typeInput = ''
      this.nameInput = ''
    },
    submit () {
      this.commitType()
      this.commitName()
      const data = { ...this.form, creater: LocalStorage.getItem('login_name') || 'admin' }
      if (!data.product_type || !data.product_name || !data.serial_no) {
        Notify.create({ message: '请填写产品类型、名称、序列号', color: 'warning' })
        return
      }
      this.loading = true
      postauth('labborrow/material/', data).then(() => {
        Notify.create({ message: '新增成功', color: 'positive', icon: 'check' })
        this.reset()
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

