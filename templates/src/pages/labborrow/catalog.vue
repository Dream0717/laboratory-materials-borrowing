<template>
  <div>
    <transition appear enter-active-class="animated fadeIn">
      <q-table
        class="my-sticky-header-column-table shadow-24 align-fix-table"
        :data="tableRows"
        row-key="id"
        :loading="loading"
        :columns="columns"
        hide-header
        hide-bottom
        flat
        bordered
        :pagination="{ rowsPerPage: 0 }"
        :table-style="{ height: height }"
      >
        <template v-slot:top>
          <q-btn-group push>
            <q-btn :label="$t('refresh')" icon="refresh" @click="load" />
          </q-btn-group>
          <q-space />
          <q-btn
            v-if="isAuthenticated"
            color="orange"
            icon="shopping_cart"
            :label="$t('labborrow.cart_count', { count: cart.length })"
            class="q-mr-sm"
            @click="openCart"
          />
          <q-input dense outlined style="min-width: 220px" v-model="filter" :placeholder="$t('search')" clearable @keyup.enter="load">
            <template v-slot:append>
              <q-icon name="search" class="cursor-pointer" @click="load" />
            </template>
          </q-input>
        </template>

        <template v-slot:body>
          <q-tr>
            <q-td colspan="100%" style="padding: 0; vertical-align: top;">
              <div v-if="!loading && !typeTree.length" class="text-grey q-pa-md">
                {{ loadError || $t('labborrow.no_materials') }}
              </div>
              <q-list v-else separator>
                <q-expansion-item
                  v-for="t in typeTree"
                  :key="'type-' + t.product_type"
                  group="borrow-type-groups"
                  header-class="bg-blue-1"
                  :default-opened="!!filter"
                >
                  <template v-slot:header>
                    <q-item-section>
                      <q-item-label class="text-subtitle1 text-weight-medium">{{ t.product_type }}</q-item-label>
                    </q-item-section>
                    <q-item-section side>
                      <div class="row q-gutter-sm">
                        <q-badge color="primary">总 {{ t.total_qty }}</q-badge>
                        <q-badge color="positive">可借 {{ t.onhand_qty }}</q-badge>
                        <q-badge color="warning">借用 {{ t.borrow_qty }}</q-badge>
                      </div>
                    </q-item-section>
                  </template>
                  <q-list separator class="q-ml-md">
                    <q-expansion-item
                      v-for="g in t.products"
                      :key="g.product_type + '::' + g.product_name"
                      group="borrow-name-groups"
                      header-class="bg-grey-2"
                      :default-opened="!!filter"
                    >
                      <template v-slot:header>
                        <q-item-section>
                          <q-item-label class="text-subtitle2">{{ g.product_name }}</q-item-label>
                        </q-item-section>
                        <q-item-section side>
                          <div class="row q-gutter-sm">
                            <q-badge color="primary">总 {{ g.total_qty }}</q-badge>
                            <q-badge color="positive">可借 {{ g.onhand_qty }}</q-badge>
                            <q-badge color="warning">借用 {{ g.borrow_qty }}</q-badge>
                          </div>
                        </q-item-section>
                      </template>
                      <q-markup-table flat bordered dense>
                        <thead>
                          <tr>
                            <th class="text-left">{{ $t('labborrow.serial_no') }}</th>
                            <th class="text-center">{{ $t('labborrow.status') }}</th>
                            <th class="text-right">{{ $t('labborrow.deposit_amount') }}</th>
                            <th class="text-left">{{ $t('labborrow.location') }}</th>
                            <th class="text-center">{{ $t('action') }}</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr v-for="item in g.items" :key="item.id">
                            <td class="text-left">{{ item.serial_no }}</td>
                            <td class="text-center">
                              <q-badge :color="statusColor(item.status)">{{ item.status_label }}</q-badge>
                            </td>
                            <td class="text-right">{{ item.deposit_amount }}</td>
                            <td class="text-left">{{ item.location }}</td>
                            <td class="text-center">
                              <q-btn
                                v-if="isAuthenticated && isManager"
                                round
                                flat
                                push
                                color="purple"
                                icon="view_week"
                                @click="showBarcode(item)"
                              />
                              <q-btn
                                v-if="isAuthenticated && item.status === 'in_stock' && !cart.some(c => c.id === item.id)"
                                round
                                flat
                                push
                                color="orange"
                                icon="add_shopping_cart"
                                @click="addToCart(item)"
                              />
                              <q-btn
                                v-if="isAuthenticated && item.status === 'in_stock'"
                                round
                                flat
                                push
                                color="primary"
                                icon="login"
                                @click="startBorrow([item])"
                              />
                            </td>
                          </tr>
                        </tbody>
                      </q-markup-table>
                    </q-expansion-item>
                  </q-list>
                </q-expansion-item>
              </q-list>
            </q-td>
          </q-tr>
        </template>
      </q-table>
    </transition>

    <!-- 购物车 -->
    <q-dialog v-model="cartDlg">
      <q-card style="min-width: 520px; max-width: 720px">
        <q-card-section class="row items-center">
          <div class="text-h6">{{ $t('labborrow.cart') }}</div>
          <q-space />
          <q-btn flat dense color="negative" :label="$t('labborrow.cart_clear')" :disable="!cart.length" @click="clearCart" />
        </q-card-section>
        <q-card-section v-if="!cart.length" class="text-grey">{{ $t('labborrow.cart_empty') }}</q-card-section>
        <q-card-section v-else class="q-pt-none">
          <q-list bordered separator>
            <q-item v-for="(c, idx) in cart" :key="c.id">
              <q-item-section>
                <q-item-label>{{ c.product_name }} / {{ c.serial_no }}</q-item-label>
                <q-item-label caption>押金 {{ c.deposit_amount }} · {{ c.location || '-' }}</q-item-label>
              </q-item-section>
              <q-item-section side>
                <q-btn flat dense round icon="remove_circle_outline" color="negative" @click="removeFromCart(idx)" />
              </q-item-section>
            </q-item>
          </q-list>
          <div class="q-mt-sm text-caption">合计押金：{{ cartDepositTotal }}</div>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('close')" v-close-popup />
          <q-btn color="primary" :label="$t('labborrow.cart_submit')" :disable="!cart.length" @click="startBorrowFromCart" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <!-- 借用申请表单 -->
    <q-dialog v-model="borrowForm" persistent>
      <q-card style="min-width: 480px; max-width: 640px">
        <q-card-section>
          <div class="text-h6">{{ $t('labborrow.borrow') }}</div>
          <div class="text-caption">共 {{ borrowTargets.length }} 件 · 设备需求将自动填写</div>
        </q-card-section>
        <q-card-section class="form-stack q-gutter-sm">
          <q-input dense outlined stack-label v-model="form.borrow_matter" :label="$t('labborrow.borrow_matter')" />
          <q-input dense outlined stack-label v-model="form.use_org" :label="$t('labborrow.use_org')" />
          <div class="row q-col-gutter-sm">
            <div class="col-6">
              <q-input dense outlined stack-label v-model="form.start_date" type="date" :label="$t('labborrow.start_date')" />
            </div>
            <div class="col-6">
              <q-input dense outlined stack-label v-model="form.due_date" type="date" :label="$t('labborrow.due_date')" />
            </div>
          </div>
          <q-input dense outlined stack-label v-model="form.usage_purpose" :label="$t('labborrow.usage_purpose')" />
          <q-input dense outlined stack-label v-model="form.equipment_demand" :label="$t('labborrow.equipment_demand')" readonly />
          <q-input dense outlined stack-label v-model="form.responsible_person" :label="$t('labborrow.responsible_person')" />
          <q-input dense outlined stack-label v-model="form.borrower_name" :label="$t('labborrow.borrower')" />
          <q-banner v-if="borrowerChanged" dense class="bg-orange-1 text-orange-10">
            {{ $t('labborrow.borrower_changed_tip') }}
          </q-banner>
          <q-markup-table flat dense bordered class="q-mt-sm">
            <thead>
              <tr>
                <th class="text-left">设备</th>
                <th class="text-left">序列号</th>
                <th class="text-right">押金</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="t in borrowTargets" :key="t.id">
                <td>{{ t.product_name }}</td>
                <td>{{ t.serial_no }}</td>
                <td class="text-right">{{ t.deposit_amount }}</td>
              </tr>
            </tbody>
          </q-markup-table>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('submit')" :loading="submitting" @click="submitBorrow" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="barcodeDlg">
      <q-card style="min-width: 360px">
        <q-card-section>
          <div class="text-h6">{{ $t('labborrow.show_barcode') }}</div>
        </q-card-section>
        <q-card-section>
          <barcode-display :value="barcodeRow.barcode" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('close')" v-close-popup />
          <q-btn v-if="isManager" color="primary" icon="print" :label="$t('labborrow.print_barcode')" @click="printBarcode" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </div>
</template>

<script>
import { get, getauth, postauth } from 'boot/axios_request'
import { LocalStorage, Notify } from 'quasar'
import BarcodeDisplay from 'components/BarcodeDisplay.vue'

const CART_KEY = 'labborrow_cart'

export default {
  name: 'LabCatalog',
  components: { BarcodeDisplay },
  data () {
    return {
      groups: [],
      rawTypeTree: [],
      loading: false,
      loadError: '',
      filter: '',
      height: this.$q.screen.height - 220 + 'px',
      tableRows: [{ id: 1 }],
      columns: [{ name: 'content', label: '', field: 'content', align: 'left' }],
      borrowForm: false,
      barcodeDlg: false,
      barcodeRow: {},
      borrowTargets: [],
      cart: [],
      cartDlg: false,
      submitting: false,
      form: {
        borrow_matter: '',
        use_org: '',
        start_date: '',
        due_date: '',
        usage_purpose: '',
        equipment_demand: '',
        responsible_person: '',
        borrower_name: ''
      }
    }
  },
  computed: {
    isAuthenticated () {
      return LocalStorage.getItem('auth') === '1' && Boolean(LocalStorage.getItem('openid'))
    },
    isManager () {
      if (!this.isAuthenticated) return false
      const t = LocalStorage.getItem('staff_type') || ''
      return ['Master', 'Admin', '总管', '管理员', 'system'].includes(t)
    },
    displayName () {
      return LocalStorage.getItem('real_name') || LocalStorage.getItem('login_name') || ''
    },
    borrowerChanged () {
      const current = (this.form.borrower_name || '').trim()
      const aliases = [
        LocalStorage.getItem('real_name') || '',
        LocalStorage.getItem('login_name') || ''
      ].map(n => n.trim()).filter(Boolean)
      return current && aliases.length ? aliases.indexOf(current) === -1 : false
    },
    cartDepositTotal () {
      return this.cart.reduce((s, c) => s + Number(c.deposit_amount || 0), 0).toFixed(2)
    },
    typeTree () {
      const kw = (this.filter || '').trim().toLowerCase()
      let groups = this.groups || []
      if (kw) {
        groups = groups.filter(g => {
          if ((g.product_name || '').toLowerCase().includes(kw)) return true
          if ((g.product_type || '').toLowerCase().includes(kw)) return true
          return (g.items || []).some(i => (i.serial_no || '').toLowerCase().includes(kw))
        }).map(g => {
          if ((g.product_name || '').toLowerCase().includes(kw) || (g.product_type || '').toLowerCase().includes(kw)) return g
          return { ...g, items: (g.items || []).filter(i => (i.serial_no || '').toLowerCase().includes(kw)) }
        })
      }
      if (this.rawTypeTree && this.rawTypeTree.length && !kw) return this.rawTypeTree
      const map = {}
      groups.forEach(g => {
        const t = g.product_type || '未分类'
        if (!map[t]) map[t] = { product_type: t, total_qty: 0, onhand_qty: 0, borrow_qty: 0, damage_qty: 0, products: [] }
        map[t].products.push(g)
        map[t].total_qty += g.total_qty || 0
        map[t].onhand_qty += g.onhand_qty || 0
        map[t].borrow_qty += g.borrow_qty || 0
        map[t].damage_qty += g.damage_qty || 0
      })
      return Object.values(map)
    }
  },
  methods: {
    statusColor (s) {
      if (s === 'in_stock') return 'positive'
      if (s === 'maintenance') return 'negative'
      return 'warning'
    },
    loadCart () {
      try {
        this.cart = LocalStorage.getItem(CART_KEY) || []
      } catch (e) {
        this.cart = []
      }
    },
    saveCart () {
      LocalStorage.set(CART_KEY, this.cart)
    },
    addToCart (item) {
      if (!this.isAuthenticated) return
      if (this.cart.some(c => c.id === item.id)) {
        Notify.create({ message: this.$t('labborrow.cart_exists'), color: 'warning' })
        return
      }
      this.cart.push({
        id: item.id,
        product_name: item.product_name,
        product_type: item.product_type,
        serial_no: item.serial_no,
        deposit_amount: item.deposit_amount,
        location: item.location,
        barcode: item.barcode
      })
      this.saveCart()
      Notify.create({ message: this.$t('labborrow.cart_added'), color: 'positive', icon: 'check' })
    },
    removeFromCart (idx) {
      this.cart.splice(idx, 1)
      this.saveCart()
    },
    clearCart () {
      this.cart = []
      this.saveCart()
    },
    openCart () {
      if (!this.isAuthenticated) return
      this.loadCart()
      this.cartDlg = true
    },
    startBorrowFromCart () {
      this.cartDlg = false
      this.startBorrow(this.cart.slice())
    },
    load () {
      this.loading = true
      this.loadError = ''
      const getOverview = this.isAuthenticated ? getauth : get
      getOverview('labborrow/material/product_overview/').then(res => {
        this.groups = res.groups || res.results || []
        this.rawTypeTree = res.type_tree || []
        this.loading = false
      }).catch(error => {
        this.groups = []
        this.rawTypeTree = []
        this.loadError = (error && error.response && error.response.data && error.response.data.detail) || this.$t('labborrow.load_stock_failed')
        this.loading = false
      })
    },
    defaultDates () {
      const start = new Date()
      const due = new Date()
      due.setDate(due.getDate() + 10)
      return {
        start_date: start.toISOString().slice(0, 10),
        due_date: due.toISOString().slice(0, 10)
      }
    },
    buildEquipmentDemand (items) {
      const names = []
      items.forEach(i => {
        if (i.product_name && !names.includes(i.product_name)) names.push(i.product_name)
      })
      return names.join('、')
    },
    startBorrow (items) {
      if (!this.isAuthenticated) return
      this.borrowTargets = items
      const dates = this.defaultDates()
      this.form = {
        borrow_matter: '',
        use_org: '',
        start_date: dates.start_date,
        due_date: dates.due_date,
        usage_purpose: '',
        equipment_demand: this.buildEquipmentDemand(items),
        responsible_person: '',
        borrower_name: this.displayName
      }
      this.borrowForm = true
    },
    submitBorrow () {
      if (!this.isAuthenticated) return
      if (!this.form.borrow_matter || !this.form.use_org || !this.form.usage_purpose || !this.form.responsible_person) {
        Notify.create({ message: this.$t('labborrow.fill_borrow_required'), color: 'warning' })
        return
      }
      if (!this.form.due_date) {
        Notify.create({ message: this.$t('labborrow.choose_due_date'), color: 'warning' })
        return
      }
      const ids = this.borrowTargets.map(t => t.id)
      const payload = {
        material_ids: ids,
        borrow_matter: this.form.borrow_matter,
        use_org: this.form.use_org,
        start_date: this.form.start_date || null,
        due_date: this.form.due_date,
        usage_purpose: this.form.usage_purpose,
        equipment_demand: this.form.equipment_demand,
        responsible_person: this.form.responsible_person,
        borrower_name: this.form.borrower_name || this.displayName
      }
      this.submitting = true
      postauth('labborrow/borrow/', payload).then(res => {
        const count = (res && res.count) || ids.length
        let msg = this.$t('labborrow.borrow_batch_created', { count })
        if (res && res.borrower_changed) {
          msg += '；' + this.$t('labborrow.borrower_changed_tip')
        }
        Notify.create({ message: msg, color: 'positive', icon: 'check', timeout: 4000 })
        // 提交成功后从购物车移除已申请设备
        const idSet = new Set(ids)
        this.cart = this.cart.filter(c => !idSet.has(c.id))
        this.saveCart()
        this.borrowForm = false
        this.submitting = false
        this.load()
        this.$router.push({ name: 'labmyborrow' })
      }).catch(() => {
        this.submitting = false
      })
    },
    showBarcode (row) {
      if (!this.isManager) return
      this.barcodeRow = row
      this.barcodeDlg = true
    },
    printBarcode () {
      // 打印功能后续实现
    }
  },
  mounted () {
    if (this.isAuthenticated) this.loadCart()
    this.load()
  }
}
</script>

