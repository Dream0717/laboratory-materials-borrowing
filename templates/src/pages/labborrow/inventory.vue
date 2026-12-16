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
            <q-btn v-if="isManager" outline color="primary" :label="$t('labborrow.deposit_ratio')" icon="percent" @click="openRatio" />
            <q-btn v-if="isSystem" outline color="positive" icon="download" :label="$t('labborrow.batch_export_serials')" @click="openSerialExport" />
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
          <q-input
            dense
            outlined
            style="min-width: 260px"
            v-model="keyword"
            :label="$t('labborrow.stock_search')"
            clearable
            debounce="280"
            @input="load"
            @clear="onSearchClear"
            @keyup.enter="load"
          >
            <template v-slot:append>
              <q-icon name="search" class="cursor-pointer" @click="load" />
            </template>
          </q-input>
        </template>

        <template v-slot:body>
          <q-tr>
            <q-td colspan="100%" style="padding: 0; vertical-align: top;">
              <div v-if="!loading && !typeTree.length" class="text-grey q-pa-md">暂无产品数据</div>
              <q-list v-else separator>
                <q-expansion-item
                  v-for="t in typeTree"
                  :key="'type-' + t.product_type"
                  group="stock-type-groups"
                  header-class="bg-blue-1"
                  :default-opened="!!keyword"
                >
                  <template v-slot:header>
                    <q-item-section>
                      <q-item-label class="text-subtitle1 text-weight-medium">{{ t.product_type }}</q-item-label>
                      <q-item-label caption>类型汇总</q-item-label>
                    </q-item-section>
                    <q-item-section side>
                      <div class="row items-center q-gutter-sm">
                        <q-badge color="primary">总 {{ t.total_qty }}</q-badge>
                        <q-badge color="positive">现有 {{ t.onhand_qty }}</q-badge>
                        <q-badge color="warning">借用 {{ t.borrow_qty }}</q-badge>
                        <q-badge color="negative">报损 {{ t.damage_qty }}</q-badge>
                      </div>
                    </q-item-section>
                  </template>

                  <q-list separator class="q-ml-md">
                    <q-expansion-item
                      v-for="g in t.products"
                      :key="g.product_type + '::' + g.product_name"
                      group="stock-name-groups"
                      header-class="bg-grey-2"
                      :default-opened="!!keyword"
                    >
                      <template v-slot:header>
                        <q-item-section>
                          <q-item-label class="text-subtitle2">{{ g.product_name }}</q-item-label>
                          <q-item-label v-if="g.material_no" caption>
                            {{ $t('labborrow.material_no') }}：{{ g.material_no }}
                          </q-item-label>
                          <q-item-label caption>
                            面价：{{ formatMoney(g.valuation) }} 创建：{{ g.create_time || '-' }} 更新：{{ g.update_time || '-' }}
                          </q-item-label>
                        </q-item-section>
                        <q-item-section side>
                          <div class="row items-center q-gutter-sm">
                            <q-badge color="primary">总 {{ g.total_qty }}</q-badge>
                            <q-badge color="positive">现有 {{ g.onhand_qty }}</q-badge>
                            <q-badge color="warning">借用 {{ g.borrow_qty }}</q-badge>
                            <q-badge color="negative">报损 {{ g.damage_qty }}</q-badge>
                            <q-btn
                              v-if="isManager"
                              dense
                              flat
                              color="primary"
                              label="改面价"
                              @click.stop="openPrice(g)"
                            />
                          </div>
                        </q-item-section>
                      </template>

                      <q-markup-table flat bordered dense class="inventory-detail-table">
                        <thead>
                          <tr>
                            <th class="text-left">{{ $t('labborrow.serial_no') }}</th>
                            <th class="text-right">面价</th>
                            <th class="text-right">{{ $t('labborrow.deposit_amount') }}</th>
                            <th class="text-center">{{ $t('labborrow.location') }}</th>
                            <th class="text-center">{{ $t('labborrow.status') }}</th>
                            <th class="text-left">创建时间</th>
                            <th class="text-left">更新时间</th>
                            <th class="text-center">{{ $t('action') }}</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr v-for="item in g.items" :key="item.id">
                            <td class="text-left">{{ item.serial_no }}</td>
                            <td class="text-right">{{ formatMoney(item.valuation) }}</td>
                            <td class="text-right">{{ formatMoney(item.deposit_amount) }}</td>
                            <td class="text-center">{{ item.location }}</td>
                            <td class="text-center">
                              <q-badge :color="statusColor(item.status)">{{ item.status_label }}</q-badge>
                            </td>
                            <td class="text-left">{{ item.create_time }}</td>
                            <td class="text-left">{{ item.update_time }}</td>
                            <td class="text-center inventory-row-actions">
                              <div class="inventory-row-actions__inner">
                                <template v-if="isAuthenticated">
                                  <q-btn
                                    v-if="item.status === 'in_stock' && !isInCart(item.id)"
                                    dense
                                    flat
                                    color="orange"
                                    icon="add_shopping_cart"
                                    @click="addToCart(item)"
                                  />
                                  <q-btn
                                    v-if="item.status === 'in_stock'"
                                    dense
                                    flat
                                    color="primary"
                                    :label="$t('labborrow.borrow')"
                                    @click="startBorrow([item])"
                                  />
                                  <q-btn
                                    v-if="item.status === 'in_stock'"
                                    dense
                                    flat
                                    color="deep-orange"
                                    :label="$t('labborrow.resale')"
                                    @click="openDirectResale(item)"
                                  />
                                  <q-btn
                                    v-if="item.status === 'in_stock'"
                                    dense
                                    flat
                                    color="negative"
                                    :label="$t('labborrow.damage')"
                                    @click="openDirectDamage(item)"
                                  />
                                  <q-btn dense flat color="primary" :label="$t('labborrow.edit_deposit')" @click="openDeposit(item)" />
                                  <q-btn
                                    v-if="isManager"
                                    dense
                                    flat
                                    color="purple"
                                    icon="qr_code_2"
                                    @click="showBarcode(item)"
                                  />
                                  <q-btn
                                    v-if="isManager"
                                    dense
                                    flat
                                    color="negative"
                                    icon="delete"
                                    @click="removeRow(item)"
                                  />
                                </template>
                                <span v-else class="text-grey">{{ $t('labborrow.login_to_borrow') }}</span>
                              </div>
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

    <q-dialog v-model="cartDlg">
      <q-card style="width: 640px; max-width: calc(100vw - 32px)">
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

    <q-dialog v-model="borrowForm" persistent>
      <q-card style="width: 560px; max-width: calc(100vw - 32px)">
        <q-card-section>
          <div class="text-h6">{{ $t('labborrow.borrow') }}</div>
          <div class="text-caption">共 {{ borrowTargets.length }} 件 · 设备需求将自动填写</div>
        </q-card-section>
        <q-card-section class="form-stack q-gutter-sm">
          <q-input dense outlined stack-label v-model="form.borrow_matter" :label="$t('labborrow.borrow_matter')" />
          <q-input dense outlined stack-label v-model="form.use_org" :label="$t('labborrow.use_org')" />
          <div class="borrow-date-row">
            <div>
              <q-input dense outlined stack-label v-model="form.start_date" type="date" :label="$t('labborrow.start_date')" />
            </div>
            <div>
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

    <q-dialog v-model="ratioDlg">
      <q-card style="min-width: 360px">
        <q-card-section class="text-h6">默认押金比例</q-card-section>
        <q-card-section class="form-stack">
          <q-input dense outlined stack-label type="number" v-model.number="ratioPercent" label="押金比例(%)" hint="默认 40，即产品价格的 40%" />
          <q-checkbox v-model="applyAll" label="同步更新全部已有产品押金" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat label="取消" v-close-popup />
          <q-btn color="primary" label="保存" @click="saveRatio" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="priceDlg">
      <q-card style="min-width: 360px">
        <q-card-section class="text-h6">修改一类面价</q-card-section>
        <q-card-section class="form-stack">
          <div class="text-caption">{{ priceGroup.product_type }} / {{ priceGroup.product_name }}</div>
          <q-input dense outlined stack-label type="number" v-model.number="newPrice" :label="$t('labborrow.face_price')" />
          <q-checkbox v-model="priceSyncDeposit" :label="$t('labborrow.sync_deposit_by_ratio')" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('labborrow.cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('labborrow.save')" @click="savePrice" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="depositDlg">
      <q-card style="min-width: 360px">
        <q-card-section class="text-h6">{{ $t('labborrow.edit_deposit_ratio') }}</q-card-section>
        <q-card-section class="form-stack">
          <div class="text-caption">{{ $t('labborrow.serial_colon') }}：{{ depositRow.serial_no }} {{ $t('labborrow.face_price') }}：{{ formatMoney(depositRow.valuation) }}</div>
          <q-input dense outlined stack-label type="number" v-model.number="depositRatioPercent" :label="$t('labborrow.deposit_ratio_pct')" />
          <q-input dense outlined stack-label type="number" :value="depositPreview" :label="$t('labborrow.deposit_auto')" readonly />
          <q-input v-if="!isManager" dense outlined stack-label v-model="depositReason" :label="$t('labborrow.apply_reason')" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('labborrow.cancel')" v-close-popup />
          <q-btn color="primary" :label="isManager ? $t('labborrow.save') : $t('labborrow.submit_apply')" @click="submitDeposit" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="barcodeDlg">
      <q-card style="min-width: 360px">
        <q-card-section class="text-h6">{{ $t('labborrow.show_barcode') }}</q-card-section>
        <q-card-section>
          <qr-code-display :value="barcodeRow.barcode" :height="280" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('close')" v-close-popup />
          <q-btn v-if="isManager" color="primary" icon="download" :label="$t('labborrow.export_one_serial')" :loading="serialExportDownloading" @click="exportOneSerial" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="serialExportDlg" persistent>
      <q-card style="width: 560px; max-width: calc(100vw - 32px)">
        <q-card-section class="text-h6">{{ $t('labborrow.batch_export_serials') }}</q-card-section>
        <q-card-section class="q-pt-none">
          <div class="row items-center justify-between q-mb-sm">
            <q-checkbox
              :value="serialExportAllSelected"
              :indeterminate="serialExportSomeSelected"
              :disable="serialExportLoading || !serialExportRows.length"
              :label="$t('labborrow.select_all_serials')"
              @input="toggleAllSerials"
            />
            <div class="text-caption text-grey">{{ $t('labborrow.selected_serials_count', { count: selectedSerialIds.length }) }}</div>
          </div>
          <q-linear-progress v-if="serialExportLoading" indeterminate color="primary" />
          <div v-else-if="!serialExportRows.length" class="text-grey q-pa-md text-center">
            {{ $t('labborrow.no_serials_to_export') }}
          </div>
          <q-scroll-area v-else style="height: 360px; border: 1px solid #ddd; border-radius: 4px">
            <q-list separator>
              <q-item v-for="item in serialExportRows" :key="item.id" dense>
                <q-item-section>
                  <q-checkbox v-model="selectedSerialIds" :val="item.id" :label="item.serial_no" />
                  <q-item-label caption class="q-ml-xl">{{ item.product_name }}</q-item-label>
                </q-item-section>
              </q-item>
            </q-list>
          </q-scroll-area>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" icon="download" :label="$t('labborrow.export_selected_serials')" :disable="serialExportLoading || !selectedSerialIds.length" :loading="serialExportDownloading" @click="exportSelectedSerials" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="resaleDlg" persistent>
      <q-card style="min-width: 420px; max-width: 560px">
        <q-card-section class="text-h6">{{ $t('labborrow.resale_direct') }}</q-card-section>
        <q-card-section class="form-stack q-gutter-sm">
          <div class="text-caption">{{ resaleRow.product_name }} / {{ resaleRow.serial_no }}</div>
          <q-input dense outlined v-model="resaleForm.customer_name" :label="$t('labborrow.customer_name')" />
          <file-attach-input v-model="resaleFiles" :label="$t('labborrow.resale_attachment')" :paste-active="resaleDlg" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('submit')" :loading="resaleSubmitting" @click="submitDirectResale" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="damageDlg" persistent>
      <q-card style="min-width: 420px; max-width: 560px">
        <q-card-section class="text-h6">{{ $t('labborrow.damage') }}</q-card-section>
        <q-card-section class="form-stack q-gutter-sm">
          <div class="text-caption">{{ damageRow.product_name }} / {{ damageRow.serial_no }}</div>
          <q-input dense outlined type="textarea" autogrow v-model="damageReason" :label="$t('labborrow.damage_reason')" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="negative" :label="$t('submit')" :loading="damageSubmitting" @click="submitDirectDamage" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </div>
</template>

<script>
import { get, getauth, postauth, deleteauth, getfile } from 'boot/axios_request'
import { LocalStorage, Notify } from 'quasar'
import QrCodeDisplay from 'components/QrCodeDisplay.vue'
import FileAttachInput from 'components/FileAttachInput.vue'
import Bus from 'boot/bus.js'

function cartStorageKey () {
  const id = LocalStorage.getItem('login_id') || 'guest'
  return 'labborrow_cart_' + id
}

export default {
  name: 'Pagestocklist',
  components: { QrCodeDisplay, FileAttachInput },
  data () {
    return {
      loading: false,
      height: this.$q.screen.height - 220 + 'px',
      keyword: '',
      types: [],
      groups: [],
      typeTree: [],
      tableRows: [{ id: 1 }],
      columns: [{ name: 'content', label: '', field: 'content', align: 'left' }],
      ratioDlg: false,
      ratioPercent: 40,
      applyAll: false,
      priceDlg: false,
      priceGroup: {},
      newPrice: 0,
      priceSyncDeposit: true,
      depositDlg: false,
      depositRow: {},
      depositRatioPercent: 40,
      depositReason: '',
      barcodeDlg: false,
      barcodeRow: {},
      serialExportDlg: false,
      serialExportLoading: false,
      serialExportDownloading: false,
      serialExportRows: [],
      selectedSerialIds: [],
      cart: [],
      cartDlg: false,
      borrowForm: false,
      borrowTargets: [],
      submitting: false,
      resaleDlg: false,
      resaleRow: {},
      resaleFiles: [],
      resaleSubmitting: false,
      resaleForm: { customer_name: '' },
      damageDlg: false,
      damageRow: {},
      damageReason: '',
      damageSubmitting: false,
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
    isSystem () {
      if (!this.isAuthenticated) return false
      return ['Master', '总管', 'system'].includes(LocalStorage.getItem('staff_type') || '')
    },
    serialExportAllSelected () {
      return this.serialExportRows.length > 0 && this.selectedSerialIds.length === this.serialExportRows.length
    },
    serialExportSomeSelected () {
      return this.selectedSerialIds.length > 0 && !this.serialExportAllSelected
    },
    displayName () {
      return LocalStorage.getItem('real_name') || LocalStorage.getItem('login_name') || ''
    },
    loginAliases () {
      const names = [
        LocalStorage.getItem('login_name') || '',
        LocalStorage.getItem('real_name') || '',
        (this.$store && this.$store.state && this.$store.state.login_name) || ''
      ]
      return names.map(n => String(n || '').trim()).filter(Boolean)
    },
    borrowerChanged () {
      const current = (this.form.borrower_name || '').trim().toLowerCase()
      if (!current) return false
      const aliases = this.loginAliases.map(n => n.toLowerCase())
      if (!aliases.length) return false
      return aliases.indexOf(current) === -1
    },
    cartDepositTotal () {
      return this.cart.reduce((s, c) => s + Number(c.deposit_amount || 0), 0).toFixed(2)
    },
    depositPreview () {
      const v = Number(this.depositRow.valuation || 0)
      const r = Number(this.depositRatioPercent || 0) / 100
      return Math.round(v * r * 100) / 100
    }
  },
  methods: {
    formatMoney (n) {
      return Number(n || 0).toFixed(2)
    },
    statusColor (s) {
      if (s === 'in_stock') return 'positive'
      if (s === 'maintenance') return 'negative'
      return 'warning'
    },
    loadCart () {
      try {
        this.cart = LocalStorage.getItem(cartStorageKey()) || []
      } catch (e) {
        this.cart = []
      }
    },
    saveCart () {
      LocalStorage.set(cartStorageKey(), this.cart)
    },
    isInCart (id) {
      return this.cart.some(c => c.id === id)
    },
    addToCart (item) {
      if (this.isInCart(item.id)) {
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
      this.loadCart()
      this.cartDlg = true
    },
    startBorrowFromCart () {
      this.cartDlg = false
      this.startBorrow(this.cart.slice())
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
        const msg = this.$t('labborrow.borrow_batch_created', { count })
        Notify.create({ message: msg, color: 'positive', icon: 'check', timeout: 3000 })
        if (res && res.borrower_changed) {
          Notify.create({
            message: this.$t('labborrow.borrower_changed_tip'),
            color: 'warning',
            icon: 'info',
            timeout: 3500
          })
        }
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
    onSearchClear () {
      this.keyword = ''
      this.load()
    },
    load () {
      this.loading = true
      let url = 'labborrow/material/product_overview/'
      if ((this.keyword || '').trim()) {
        url += '?q=' + encodeURIComponent(this.keyword.trim())
      }
      const fetchOverview = this.isAuthenticated ? getauth : get
      fetchOverview(url).then(res => {
        this.types = res.types || []
        this.groups = res.groups || res.results || []
        this.typeTree = res.type_tree || []
        if (!this.typeTree.length && this.groups.length) {
          const map = {}
          this.groups.forEach(g => {
            const t = g.product_type || '未分类'
            if (!map[t]) map[t] = { product_type: t, total_qty: 0, onhand_qty: 0, borrow_qty: 0, damage_qty: 0, products: [] }
            map[t].products.push(g)
            map[t].total_qty += g.total_qty || 0
            map[t].onhand_qty += g.onhand_qty || 0
            map[t].borrow_qty += g.borrow_qty || 0
            map[t].damage_qty += g.damage_qty || 0
          })
          this.typeTree = Object.values(map)
        }
        this.loading = false
      }).catch(() => {
        this.groups = []
        this.typeTree = []
        this.loading = false
      })
    },
    openDirectResale (item) {
      this.resaleRow = item
      this.resaleForm = { customer_name: '' }
      this.resaleFiles = []
      this.resaleDlg = true
    },
    submitDirectResale () {
      if (!(this.resaleForm.customer_name || '').trim()) {
        Notify.create({ message: this.$t('labborrow.customer_name_required'), color: 'warning' })
        return
      }
      if (!this.resaleFiles.length) {
        Notify.create({ message: this.$t('labborrow.resale_attachment_required'), color: 'warning' })
        return
      }
      const fd = new FormData()
      fd.append('material_id', this.resaleRow.id)
      fd.append('customer_name', this.resaleForm.customer_name.trim())
      this.resaleFiles.forEach(f => fd.append('attachments', f))
      this.resaleSubmitting = true
      postauth('labborrow/resale/', fd).then(res => {
        Notify.create({ message: (res && res.detail) || this.$t('labborrow.resale_submitted'), color: 'positive' })
        this.resaleDlg = false
        this.resaleSubmitting = false
        this.load()
      }).catch(() => {
        this.resaleSubmitting = false
      })
    },
    openDirectDamage (item) {
      this.damageRow = item
      this.damageReason = ''
      this.damageDlg = true
    },
    submitDirectDamage () {
      if (!(this.damageReason || '').trim()) {
        Notify.create({ message: this.$t('labborrow.damage_reason_required'), color: 'warning' })
        return
      }
      this.damageSubmitting = true
      postauth('labborrow/damage/', {
        material_id: this.damageRow.id,
        reason: this.damageReason.trim()
      }).then(res => {
        Notify.create({ message: (res && res.detail) || this.$t('labborrow.damage_submitted'), color: 'positive' })
        this.damageDlg = false
        this.damageSubmitting = false
        this.load()
        Bus.$emit('refreshNotifyCounts')
      }).catch(() => {
        this.damageSubmitting = false
      })
    },
    openRatio () {
      getauth('labborrow/settings/').then(res => {
        this.ratioPercent = res.deposit_ratio_percent || 40
        this.applyAll = false
        this.ratioDlg = true
      })
    },
    saveRatio () {
      postauth('labborrow/settings/', {
        deposit_ratio_percent: this.ratioPercent,
        apply_all: this.applyAll
      }).then(res => {
        Notify.create({
          message: '押金比例已保存' + (res.updated_materials ? `，已更新 ${res.updated_materials} 条` : ''),
          color: 'positive'
        })
        this.ratioDlg = false
        this.load()
      })
    },
    openPrice (g) {
      this.priceGroup = g
      this.newPrice = Number(g.valuation || (g.items && g.items[0] && g.items[0].valuation) || 0)
      this.priceSyncDeposit = true
      this.priceDlg = true
    },
    savePrice () {
      postauth('labborrow/material/update_group_valuation/', {
        product_type: this.priceGroup.product_type,
        product_name: this.priceGroup.product_name,
        valuation: this.newPrice,
        update_deposit: this.priceSyncDeposit
      }).then(res => {
        Notify.create({ message: res.detail || `已更新 ${res.updated} 条`, color: 'positive' })
        this.priceDlg = false
        this.load()
      })
    },
    openDeposit (row) {
      this.depositRow = row
      const v = Number(row.valuation || 0)
      const d = Number(row.deposit_amount || 0)
      this.depositRatioPercent = v > 0 ? Math.round((d / v) * 10000) / 100 : 40
      this.depositReason = ''
      this.depositDlg = true
    },
    submitDeposit () {
      postauth('labborrow/deposit/apply/', {
        material_id: this.depositRow.id,
        ratio_percent: this.depositRatioPercent,
        new_deposit: this.depositPreview,
        reason: this.depositReason
      }).then(res => {
        Notify.create({ message: res.detail || '成功', color: 'positive' })
        this.depositDlg = false
        this.load()
      })
    },
    showBarcode (row) {
      if (!this.isManager) return
      this.barcodeRow = row
      this.barcodeDlg = true
    },
    openSerialExport () {
      if (!this.isSystem) return
      this.serialExportDlg = true
      this.serialExportLoading = true
      getauth('labborrow/material/product_overview/').then(res => {
        const rows = []
        ;(res.type_tree || []).forEach(type => {
          ;(type.products || []).forEach(product => {
            ;(product.items || []).forEach(item => rows.push(item))
          })
        })
        this.serialExportRows = rows
        this.selectedSerialIds = rows.map(item => item.id)
      }).catch(() => {
        this.serialExportRows = []
        this.selectedSerialIds = []
      }).finally(() => {
        this.serialExportLoading = false
      })
    },
    toggleAllSerials (checked) {
      this.selectedSerialIds = checked ? this.serialExportRows.map(item => item.id) : []
    },
    exportOneSerial () {
      if (!this.isManager || !this.barcodeRow.id) return
      this.downloadSerialFile([this.barcodeRow.id])
    },
    exportSelectedSerials () {
      if (!this.isSystem || !this.selectedSerialIds.length) return
      this.downloadSerialFile(this.selectedSerialIds.slice())
    },
    downloadSerialFile (ids) {
      if (!this.isSystem || !Array.isArray(ids) || !ids.length) return
      this.serialExportDownloading = true
      const url = 'labborrow/material/export_serials/?ids=' + encodeURIComponent(ids.join(','))
      getfile(url, { responseType: 'blob' }).then(response => {
        const blob = response.data instanceof Blob
          ? response.data
          : new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = '产品序列号.xlsx'
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        window.URL.revokeObjectURL(url)
        this.serialExportDlg = false
      }).finally(() => {
        this.serialExportDownloading = false
      })
    },
    removeRow (row) {
      if (!this.isManager) return
      this.$q.dialog({
        title: '删除物料',
        message: `确认删除 ${row.product_name || ''} / ${row.serial_no || row.barcode || ''}？`,
        cancel: true,
        persistent: true
      }).onOk(() => {
        deleteauth('labborrow/material/' + row.id + '/').then(() => {
          Notify.create({ message: '已删除', color: 'positive', icon: 'check' })
          this.load()
        })
      })
    }
  },
  mounted () {
    this.loadCart()
    this.load()
  }
}
</script>

<style scoped>
.borrow-date-row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  width: 100%;
}

.borrow-date-row > div,
.borrow-date-row .q-field {
  min-width: 0;
  width: 100%;
}

@media (max-width: 420px) {
  .borrow-date-row {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
