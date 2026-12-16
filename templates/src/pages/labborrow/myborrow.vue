<template>
  <div>
    <transition appear enter-active-class="animated fadeIn">
      <q-table
        v-if="loading || displayRows.length"
        class="my-sticky-header-column-table shadow-24 align-fix-table"
        :data="displayRows"
        row-key="row_key"
        :loading="loading"
        :columns="columns"
        :pagination.sync="pagination"
        hide-bottom
        flat
        bordered
        :table-style="{ height: height }"
      >
        <template v-slot:top>
          <q-btn :label="$t('refresh')" icon="refresh" @click="getList" />
          <q-space />
          <div class="text-caption text-grey">
            {{ isDetailView ? $t('labborrow.borrow_detail') : $t('labborrow.myborrow') }}
          </div>
        </template>
        <template v-slot:body="props">
          <q-tr :props="props">
            <q-td key="product_name" :props="props">
              <div>{{ props.row.product_label }}</div>
              <div class="text-caption text-grey">{{ props.row.borrow_matter || '-' }}</div>
              <div v-if="props.row.is_group" class="text-caption text-primary">
                {{ $t('labborrow.batch_items', { count: props.row.items.length }) }}
              </div>
            </q-td>
            <q-td key="serial_no" :props="props">
              <div v-for="(s, idx) in props.row.serial_list" :key="idx">{{ s }}</div>
            </q-td>
            <q-td key="borrower_name" :props="props">
              {{ props.row.borrower_name }}
              <q-badge v-if="props.row.borrower_changed" color="orange" class="q-ml-xs">{{ $t('labborrow.borrower_changed_badge') }}</q-badge>
            </q-td>
            <q-td key="use_org" :props="props">{{ props.row.use_org || '-' }}</q-td>
            <q-td key="use_period" :props="props" class="text-center">
              {{ props.row.start_date || '-' }} ~ {{ props.row.due_date }}
            </q-td>
            <q-td key="status" :props="props" class="text-center">{{ statusLabel(props.row.status) }}</q-td>
            <q-td key="deposit_amount" :props="props" class="text-right">{{ props.row.deposit_amount }}</q-td>
            <q-td key="action" :props="props" class="text-center" style="min-width: 220px">
              <template v-if="!isDetailView && props.row.need_refund_confirm">
                <q-btn
                  dense
                  color="positive"
                  class="q-ma-xs"
                  :label="$t('labborrow.confirm_refund_received')"
                  @click="openRefundDetail(props.row)"
                />
              </template>
              <template v-else>
                <q-btn dense flat color="primary" class="q-ma-xs" :label="$t('labborrow.view_detail')" @click="openDetail(props.row)" />
                <template v-if="!isDetailView">
                  <q-btn
                    v-if="['pending_deposit','rejected'].includes(props.row.status)"
                    dense
                    color="primary"
                    class="q-ma-xs"
                    :label="$t('labborrow.submit_deposit')"
                    @click="openDeposit(props.row)"
                  />
                  <q-btn
                    v-if="props.row.status === 'borrowed' && !props.row.is_group"
                    dense
                    color="secondary"
                    class="q-ma-xs"
                    :label="$t('labborrow.request_return')"
                    @click="requestReturn(props.row.primary)"
                  />
                  <q-btn
                    v-if="props.row.status === 'borrowed' && props.row.is_group"
                    dense
                    color="secondary"
                    class="q-ma-xs"
                    :label="$t('labborrow.request_return')"
                    @click="requestReturnGroup(props.row)"
                  />
                  <q-btn
                    v-if="props.row.status === 'borrowed'"
                    dense
                    outline
                    color="primary"
                    class="q-ma-xs"
                    :label="props.row.extend_request_status === 'pending' ? $t('labborrow.extend_pending') : $t('labborrow.extend')"
                    :disable="props.row.extend_request_status === 'pending'"
                    @click="extendDueGroup(props.row)"
                  />
                  <q-btn
                    v-if="props.row.status === 'borrowed'"
                    dense
                    outline
                    color="deep-orange"
                    class="q-ma-xs"
                    :label="$t('labborrow.resale')"
                    @click="openBorrowResale(props.row)"
                  />
                  <q-btn
                    v-if="props.row.status === 'borrowed'"
                    dense
                    outline
                    color="negative"
                    class="q-ma-xs"
                    :label="$t('labborrow.damage')"
                    @click="openBorrowDamage(props.row)"
                  />
                  <q-btn
                    v-if="['pending_deposit','pending_approve','rejected'].includes(props.row.status)"
                    dense
                    flat
                    color="negative"
                    class="q-ma-xs"
                    :label="$t('labborrow.cancel')"
                    @click="cancelGroup(props.row)"
                  />
                </template>
              </template>
            </q-td>
          </q-tr>
        </template>
      </q-table>
    </transition>
    <div v-if="!loading && loadError" class="text-negative q-pa-md">{{ loadError }}</div>
    <div v-else-if="!loading && !displayRows.length" class="text-grey q-pa-md">暂无借用申请</div>

    <q-dialog v-model="detailDlg">
      <q-card style="min-width: 420px; max-width: 640px">
        <q-card-section>
          <div class="text-h6">{{ detailMode === 'refund' ? $t('labborrow.confirm_refund_received') : $t('labborrow.view_detail') }}</div>
        </q-card-section>
        <q-card-section class="q-gutter-xs">
          <div><b>{{ $t('labborrow.borrow_matter') }}：</b>{{ current.borrow_matter || '-' }}</div>
          <div><b>{{ $t('labborrow.use_org') }}：</b>{{ current.use_org || '-' }}</div>
          <div><b>{{ $t('labborrow.use_period') }}：</b>{{ current.start_date || '-' }} ~ {{ current.due_date }}</div>
          <div><b>{{ $t('labborrow.usage_purpose') }}：</b>{{ current.usage_purpose || '-' }}</div>
          <div><b>{{ $t('labborrow.equipment_demand') }}：</b>{{ current.equipment_demand || '-' }}</div>
          <div><b>{{ $t('labborrow.responsible_person') }}：</b>{{ current.responsible_person || '-' }}</div>
          <div>
            <b>{{ $t('labborrow.borrower') }}：</b>{{ current.borrower_name }}
            <q-badge v-if="current.borrower_changed" color="orange" class="q-ml-xs">{{ $t('labborrow.borrower_changed_badge') }}</q-badge>
          </div>
          <div v-if="current.apply_group_id"><b>{{ $t('labborrow.apply_group') }}：</b>{{ current.apply_group_id }}</div>
          <template v-if="detailMode === 'refund'">
            <q-separator class="q-my-sm" />
            <div><b>{{ $t('labborrow.deposit_amount') }}合计：</b>{{ current.deposit_amount }}</div>
            <div><b>{{ $t('labborrow.refund_amount') }}合计：</b>{{ current.refund_amount_total }}</div>
            <div class="text-caption text-grey">{{ $t('labborrow.confirm_refund_received_tip') }}</div>
          </template>
          <div class="q-mt-sm"><b>{{ $t('labborrow.equipment_demand') }} / {{ $t('labborrow.serial_no') }}：</b></div>
          <q-markup-table flat dense bordered>
            <thead>
              <tr>
                <th class="text-left">{{ $t('labborrow.product_name') }}</th>
                <th class="text-left">{{ $t('labborrow.serial_no') }}</th>
                <th class="text-right">{{ $t('labborrow.deposit_amount') }}</th>
                <th v-if="detailMode === 'refund'" class="text-right">{{ $t('labborrow.refund_amount') }}</th>
                <th class="text-center">{{ $t('labborrow.status') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="it in current.items || (current.primary ? [current.primary] : [])" :key="it && it.id">
                <td>{{ it.product_name }}</td>
                <td>{{ it.serial_no }}</td>
                <td class="text-right">{{ it.deposit_amount }}</td>
                <td v-if="detailMode === 'refund'" class="text-right">{{ it.refund_amount }}</td>
                <td class="text-center">{{ statusLabel(it.status) }}</td>
              </tr>
            </tbody>
          </q-markup-table>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('close')" v-close-popup :disable="refundConfirming" />
          <q-btn
            v-if="detailMode === 'refund'"
            color="positive"
            :label="$t('labborrow.confirm_refund_received')"
            :loading="refundConfirming"
            @click="submitRefundReceived"
          />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="resaleDlg" persistent>
      <q-card style="min-width: 420px; max-width: 560px">
        <q-card-section class="text-h6">{{ $t('labborrow.resale_from_borrow') }}</q-card-section>
        <q-card-section class="form-stack q-gutter-sm">
          <q-select
            v-if="resaleCandidates.length > 1"
            dense
            outlined
            emit-value
            map-options
            v-model="resaleBorrowId"
            :options="resaleCandidates"
            :label="$t('labborrow.resale_pick_item')"
          />
          <div v-else class="text-caption">{{ resaleCandidates[0] && resaleCandidates[0].label }}</div>
          <q-input dense outlined v-model="resaleCustomer" :label="$t('labborrow.customer_name')" />
          <file-attach-input v-model="resaleFiles" :label="$t('labborrow.resale_attachment')" :paste-active="resaleDlg" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('submit')" :loading="resaleSubmitting" @click="submitBorrowResale" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="damageDlg" persistent>
      <q-card style="min-width: 420px; max-width: 560px">
        <q-card-section class="text-h6">{{ $t('labborrow.damage_from_borrow') }}</q-card-section>
        <q-card-section class="form-stack q-gutter-sm">
          <q-select
            v-if="damageCandidates.length > 1"
            dense
            outlined
            emit-value
            map-options
            v-model="damageBorrowId"
            :options="damageCandidates"
            :label="$t('labborrow.damage_pick_item')"
          />
          <div v-else class="text-caption">{{ damageCandidates[0] && damageCandidates[0].label }}</div>
          <q-input
            dense
            outlined
            type="textarea"
            autogrow
            v-model="damageReason"
            :label="$t('labborrow.damage_reason')"
            :hint="$t('labborrow.damage_no_attachment_tip')"
          />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="negative" :label="$t('submit')" :loading="damageSubmitting" @click="submitBorrowDamage" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="returnDlg" persistent>
      <q-card style="min-width: 420px; max-width: 640px">
        <q-card-section>
          <div class="text-h6">{{ $t('labborrow.request_return') }}</div>
          <div class="text-caption text-grey q-mt-xs">{{ $t('labborrow.batch_return_tip', { count: returnScanRows.length }) }}</div>
        </q-card-section>
        <q-card-section class="q-pt-none form-stack">
          <div
            v-for="(row, idx) in returnScanRows"
            :key="row.id"
            class="row items-center q-col-gutter-sm q-mb-sm"
          >
            <div class="col-12 col-sm-5">
              <div class="text-body2">{{ row.product_name }}</div>
              <div class="text-caption text-grey">应还序列号：{{ row.serial_no || '-' }}</div>
            </div>
            <div class="col-12 col-sm-7">
              <q-input
                :ref="'returnScan_' + idx"
                dense
                outlined
                stack-label
                hide-bottom-space
                v-model="row.scan"
                :label="$t('labborrow.serial_no') + ' #' + (idx + 1)"
                :hint="idx === 0 ? $t('labborrow.batch_return_scan_hint') : ''"
                clearable
                @keyup.enter="onReturnScanEnter(idx)"
              />
            </div>
          </div>
          <div class="text-caption text-grey">
            {{ $t('labborrow.batch_return_partial_tip', { filled: returnFilledCount, total: returnScanRows.length }) }}
          </div>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup :disable="returnSubmitting" />
          <q-btn
            color="primary"
            :label="$t('submit')"
            :loading="returnSubmitting"
            :disable="returnFilledCount < 1 || returnSubmitting"
            @click="submitReturnScans"
          />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="depositDlg" persistent>
      <q-card style="min-width: 420px; max-width: 560px">
        <q-card-section>
          <div class="text-h6">{{ $t('labborrow.submit_deposit') }}</div>
          <div class="text-center q-my-sm">
            <div class="text-caption">{{ $t('labborrow.payment_code_tip') }}</div>
            <img :src="paymentCodeUrl" :alt="$t('labborrow.payment_code_alt')" style="max-width: 220px; max-height: 220px" />
          </div>
          <div class="text-caption">
            <span v-if="current.is_group">
              {{ $t('labborrow.batch_deposit_tip', { count: (current.items || []).length }) }}
            </span>
            <span v-else>{{ current.product_label }} / {{ (current.serial_list || [])[0] }}</span>
          </div>
        </q-card-section>
        <q-card-section class="form-stack">
          <div
            ref="depositPasteArea"
            class="deposit-paste-area"
            tabindex="0"
            @click="focusDepositPasteArea"
          >
            <q-input
              dense
              outlined
              stack-label
              hide-bottom-space
              readonly
              :value="depositFileName"
              :label="$t('labborrow.deposit_screenshot')"
              :placeholder="$t('labborrow.deposit_paste_hint')"
              :disable="depositUploading"
            >
              <template v-slot:append>
                <q-btn
                  flat
                  round
                  dense
                  icon="folder_open"
                  :aria-label="$t('labborrow.deposit_choose_file')"
                  :disable="depositUploading"
                  @click.stop="$refs.depositFilePicker.pickFiles()"
                />
              </template>
            </q-input>
          </div>
          <q-file
            ref="depositFilePicker"
            v-model="depositFile"
            accept="image/*"
            style="display: none"
            :disable="depositUploading"
            @input="uploadFile"
          />
          <div v-if="screenshotPath" class="text-caption text-positive">{{ $t('labborrow.uploaded') }}: {{ screenshotFileName }}</div>
          <q-linear-progress v-if="depositUploading" indeterminate color="primary" />
          <q-input dense outlined stack-label hide-bottom-space :value="current.deposit_amount" type="number" :label="$t('labborrow.deposit_amount')" readonly />
          <q-input dense outlined stack-label hide-bottom-space v-model="depositForm.deposit_payer" :label="$t('labborrow.deposit_payer')" />
          <q-input dense outlined stack-label hide-bottom-space v-model="depositForm.deposit_pay_time" :label="$t('labborrow.deposit_pay_time')" />
          <q-input dense outlined stack-label hide-bottom-space v-model="depositForm.deposit_pay_account" :label="$t('labborrow.deposit_pay_account')" />
          <q-banner dense :class="ocrNeedsReview ? 'bg-amber-1 text-dark' : 'bg-grey-2'">{{ ocrHint }}</q-banner>
          <q-checkbox v-model="depositForm.deposit_confirmed" :label="$t('labborrow.deposit_confirm')" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('submit')" :loading="depositUploading" :disable="!depositForm.deposit_confirmed || depositUploading || !screenshotPath" @click="submitDeposit" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </div>
</template>

<script>
import { getauth, postauth, baseurl } from 'boot/axios_request'
import { LocalStorage, Notify } from 'quasar'
import FileAttachInput from 'components/FileAttachInput.vue'
import Bus from 'boot/bus.js'

export default {
  name: 'LabMyBorrow',
  components: { FileAttachInput },
  data () {
    return {
      table_list: [],
      loading: false,
      loadError: '',
      height: this.$q.screen.height - 280 + 'px',
      pagination: { page: 1, rowsPerPage: 30 },
      depositDlg: false,
      returnDlg: false,
      returnScanRows: [],
      returnSubmitting: false,
      detailDlg: false,
      detailMode: 'view',
      refundConfirming: false,
      current: {},
      depositFile: null,
      depositUploading: false,
      screenshotPath: '',
      screenshotFileName: '',
      paymentCodeUrl: baseurl + '/labborrow/payment-code/',
      ocrHint: '',
      ocrNeedsReview: false,
      depositForm: {
        deposit_payer: '',
        deposit_pay_time: '',
        deposit_pay_account: '',
        deposit_confirmed: false
      },
      resaleDlg: false,
      resaleBorrowId: null,
      resaleCandidates: [],
      resaleCustomer: '',
      resaleFiles: [],
      resaleSubmitting: false,
      damageDlg: false,
      damageBorrowId: null,
      damageCandidates: [],
      damageReason: '',
      damageSubmitting: false,
      columns: [
        { name: 'product_name', label: this.$t('labborrow.product_name'), field: 'product_label', align: 'left' },
        { name: 'serial_no', label: this.$t('labborrow.serial_no'), field: 'serial_no', align: 'left' },
        { name: 'borrower_name', label: this.$t('labborrow.borrower'), field: 'borrower_name', align: 'left' },
        { name: 'use_org', label: this.$t('labborrow.use_org'), field: 'use_org', align: 'left' },
        { name: 'use_period', label: this.$t('labborrow.use_period'), field: 'due_date', align: 'center' },
        { name: 'status', label: this.$t('labborrow.status'), field: 'status', align: 'center' },
        { name: 'deposit_amount', label: this.$t('labborrow.deposit_amount'), field: 'deposit_amount', align: 'right' },
        { name: 'action', label: this.$t('action'), field: 'action', align: 'center' }
      ]
    }
  },
  computed: {
    returnFilledCount () {
      return (this.returnScanRows || []).filter(r => String(r.scan || '').trim()).length
    },
    depositFileName () {
      return (this.depositFile && this.depositFile.name) || this.screenshotFileName || ''
    },
    isManager () {
      const t = LocalStorage.getItem('staff_type') || ''
      return LocalStorage.getItem('auth') === '1' && Boolean(LocalStorage.getItem('openid')) &&
        ['Master', 'Admin', '总管', '管理员', 'system'].includes(t)
    },
    isDetailView () {
      return this.$route.name === 'labborrowdetail'
    },
    displayRows () {
      const groups = {}
      const singles = []
      const rows = Array.isArray(this.table_list) ? this.table_list : []
      rows.forEach(row => {
        if (!row || typeof row !== 'object' || row.id == null) return
        const gid = (row.apply_group_id || '').trim()
        if (gid) {
          if (!groups[gid]) groups[gid] = []
          groups[gid].push(row)
        } else {
          singles.push(this.wrapRow([row]))
        }
      })
      const merged = Object.keys(groups).map(gid => this.wrapRow(groups[gid], gid))
      return merged.concat(singles).sort((a, b) => (b.primary.id || 0) - (a.primary.id || 0))
    }
  },
  methods: {
    wrapRow (items, groupId) {
      const list = (items || []).slice().sort((a, b) => (a.id || 0) - (b.id || 0))
      const primary = list[0] || {}
      const names = []
      list.forEach(i => {
        if (i.product_name && names.indexOf(i.product_name) === -1) names.push(i.product_name)
      })
      const statuses = list.map(i => i.status)
      let status = primary.status
      if (statuses.every(s => s === statuses[0])) status = statuses[0]
      else if (statuses.includes('pending_deposit')) status = 'pending_deposit'
      else if (statuses.includes('pending_approve')) status = 'pending_approve'
      else if (statuses.includes('borrowed')) status = 'borrowed'
      else if (statuses.includes('pending_return')) status = 'pending_return'
      const depositSum = list.reduce((s, i) => s + Number(i.deposit_amount || 0), 0)
      const refundSum = list.reduce((s, i) => s + Number(i.refund_amount || 0), 0)
      const needRefundConfirm = list.some(i =>
        i.status === 'returned' &&
        ['refunded', 'partial_refund'].includes(i.deposit_status) &&
        !i.refund_confirmed
      )
      return {
        row_key: groupId || ('b-' + primary.id),
        is_group: list.length > 1,
        apply_group_id: groupId || primary.apply_group_id || '',
        items: list,
        primary,
        product_label: names.join('、') || primary.product_name || '-',
        serial_list: list.map(i => i.serial_no || '-'),
        borrower_name: primary.borrower_name,
        borrower_changed: list.some(i => i.borrower_changed),
        use_org: primary.use_org,
        borrow_matter: primary.borrow_matter,
        usage_purpose: primary.usage_purpose,
        equipment_demand: primary.equipment_demand,
        responsible_person: primary.responsible_person,
        start_date: primary.start_date,
        due_date: primary.due_date,
        status,
        extend_request_status: primary.extend_request_status || '',
        deposit_amount: Math.round(depositSum * 100) / 100,
        refund_amount_total: Math.round(refundSum * 100) / 100,
        need_refund_confirm: needRefundConfirm
      }
    },
    openDetail (row) {
      this.detailMode = 'view'
      this.current = row
      this.detailDlg = true
    },
    openRefundDetail (row) {
      this.detailMode = 'refund'
      this.current = row
      this.detailDlg = true
    },
    submitRefundReceived () {
      const targets = (this.current.items || [this.current.primary || this.current]).filter(i =>
        i && i.status === 'returned' &&
        ['refunded', 'partial_refund'].includes(i.deposit_status) &&
        !i.refund_confirmed
      )
      if (!targets.length) {
        this.detailDlg = false
        return
      }
      this.refundConfirming = true
      Promise.all(targets.map(i => postauth('labborrow/borrow/' + i.id + '/confirm_refund_received/', {}))).then(() => {
        Notify.create({ message: this.$t('labborrow.confirm_refund_received_ok'), color: 'positive' })
        this.detailDlg = false
        this.refundConfirming = false
        this.getList()
      }).catch(() => {
        this.refundConfirming = false
      })
    },
    statusLabel (s) {
      // 仅借用详情对管理员展示「未提交押金」；审批页不再展示该状态
      if (s === 'pending_deposit' && this.isDetailView) {
        return this.$t('labborrow.admin_pending_deposit')
      }
      return this.$t('labborrow.borrow_status_' + s) || s
    },
    getList () {
      this.loading = true
      this.loadError = ''
      const params = ['max_page=500']
      // 我的借用：只看自己；借用详情（管理员/system）：看全部
      if (!this.isDetailView) params.push('mine=1')
      getauth('labborrow/borrow/?' + params.join('&')).then(res => {
        if (Array.isArray(res)) this.table_list = res
        else if (res && Array.isArray(res.results)) this.table_list = res.results
        else this.table_list = []
        this.loading = false
      }).catch(error => {
        this.table_list = []
        this.loadError = (error && (error.detail || error.msg || (error.response && error.response.data && error.response.data.detail))) || this.$t('labborrow.load_borrow_failed')
        this.loading = false
      })
    },
    openDeposit (row) {
      this.current = row
      this.depositFile = null
      this.depositUploading = false
      const primary = row.primary || row
      this.screenshotPath = primary.deposit_screenshot || ''
      this.screenshotFileName = this.screenshotPath.split('/').pop().split('?')[0]
      this.ocrHint = this.$t('labborrow.ocr_hint')
      this.ocrNeedsReview = false
      this.depositForm = {
        deposit_payer: primary.deposit_payer || primary.borrower_name,
        deposit_pay_time: primary.deposit_pay_time || '',
        deposit_pay_account: primary.deposit_pay_account || '',
        deposit_confirmed: false
      }
      this.depositDlg = true
    },
    focusDepositPasteArea () {
      this.$nextTick(() => {
        if (this.$refs.depositPasteArea) this.$refs.depositPasteArea.focus()
      })
    },
    uploadFile (file) {
      if (!file) return
      if (this.depositUploading) return
      this.depositUploading = true
      const fd = new FormData()
      fd.append('file', file)
      this.$axios.post(baseurl + '/labborrow/deposit/upload/', fd, {
        headers: {
          token: LocalStorage.getItem('openid'),
          operator: LocalStorage.getItem('login_id'),
          session: LocalStorage.getItem('session') || ''
        }
      }).then(res => {
        const data = res.data
        const uploadedPath = data && typeof data.path === 'string' ? data.path.trim() : ''
        if (!uploadedPath) throw new Error(this.$t('labborrow.deposit_upload_failed'))
        this.screenshotPath = uploadedPath
        this.screenshotFileName = file.name || uploadedPath.split('/').pop()
        this.ocrNeedsReview = Boolean(data.ocr && data.ocr.status === 'no_data')
        this.ocrHint = this.ocrNeedsReview
          ? this.$t('labborrow.ocr_no_data_hint')
          : ((data.ocr && data.ocr.hint) || this.$t('labborrow.ocr_hint'))
        if (data.ocr) {
          if (data.ocr.deposit_pay_time) this.depositForm.deposit_pay_time = data.ocr.deposit_pay_time
          if (data.ocr.deposit_payer) this.depositForm.deposit_payer = data.ocr.deposit_payer
          if (data.ocr.deposit_pay_account) this.depositForm.deposit_pay_account = data.ocr.deposit_pay_account
        }
        Notify.create({ message: this.$t('labborrow.uploaded'), color: 'positive' })
      }).catch(error => {
        this.depositFile = null
        this.ocrHint = (error && error.response && error.response.data && error.response.data.detail) || error.message || this.$t('labborrow.deposit_upload_failed')
        this.ocrNeedsReview = true
        Notify.create({ message: this.ocrHint, color: 'negative', timeout: 4000 })
      }).then(() => {
        this.depositUploading = false
      })
    },
    handlePaste (event) {
      if (!this.depositDlg || this.depositUploading) return
      const items = event.clipboardData && event.clipboardData.items
      if (!items) return
      for (let i = 0; i < items.length; i++) {
        if (items[i].type.indexOf('image/') === 0) {
          const file = items[i].getAsFile()
          if (!file) continue
          this.depositFile = file
          this.uploadFile(file)
          event.preventDefault()
          return
        }
      }
    },
    submitDeposit () {
      const screenshotPath = String(this.screenshotPath || '').trim()
      if (!screenshotPath) {
        Notify.create({ message: this.$t('labborrow.deposit_upload_failed'), color: 'warning' })
        return
      }
      const primary = this.current.primary || this.current
      postauth('labborrow/borrow/' + primary.id + '/submit_deposit/', {
        ...this.depositForm,
        deposit_screenshot: screenshotPath,
        deposit_confirmed: true
      }).then(res => {
        Notify.create({ message: (res && res.detail) || this.$t('success'), color: 'positive', icon: 'check' })
        this.depositDlg = false
        this.getList()
      })
    },
    requestReturn (row) {
      this.openReturnScan([row])
    },
    requestReturnGroup (group) {
      const pending = (group.items || []).filter(i => i.status === 'borrowed')
      this.openReturnScan(pending)
    },
    openReturnScan (items) {
      const list = (items || []).filter(i => i && i.status === 'borrowed')
      if (!list.length) return
      this.returnScanRows = list.map(i => ({
        id: i.id,
        product_name: i.product_name || '',
        serial_no: i.serial_no || '',
        barcode: i.barcode || '',
        scan: ''
      }))
      this.returnSubmitting = false
      this.returnDlg = true
      this.$nextTick(() => this.focusReturnScan(0))
    },
    focusReturnScan (idx) {
      const ref = this.$refs['returnScan_' + idx]
      const el = Array.isArray(ref) ? ref[0] : ref
      if (el && typeof el.focus === 'function') el.focus()
    },
    onReturnScanEnter (idx) {
      const current = this.returnScanRows[idx]
      if (!current) return
      const code = String(current.scan || '').trim()
      if (!code) {
        this.focusReturnScan(idx)
        return
      }
      // 扫入后若匹配本组任一未填项，自动落到对应框并跳到下一空框
      const matched = this.returnScanRows.find(r =>
        !String(r.scan || '').trim() && (r.serial_no === code || r.barcode === code)
      )
      if (matched && matched.id !== current.id) {
        // 当前框扫的是另一件：挪到正确框，当前框清空
        if (!(current.serial_no === code || current.barcode === code)) {
          matched.scan = code
          current.scan = ''
        }
      }
      const nextEmpty = this.returnScanRows.findIndex((r, i) => i > idx && !String(r.scan || '').trim())
      if (nextEmpty >= 0) {
        this.focusReturnScan(nextEmpty)
        return
      }
      const anyEmpty = this.returnScanRows.findIndex(r => !String(r.scan || '').trim())
      if (anyEmpty >= 0) this.focusReturnScan(anyEmpty)
    },
    submitReturnScans () {
      const filled = this.returnScanRows.filter(r => String(r.scan || '').trim())
      if (!filled.length) {
        Notify.create({ message: this.$t('labborrow.batch_return_need_one'), color: 'warning' })
        return
      }
      const used = new Set()
      const tasks = []
      for (const row of filled) {
        const code = String(row.scan || '').trim()
        // 允许扫到任意框：按序列号/二维码内容匹配本组物料
        let target = this.returnScanRows.find(r =>
          !used.has(r.id) && (r.serial_no === code || r.barcode === code)
        )
        if (!target && (row.serial_no === code || row.barcode === code) && !used.has(row.id)) {
          target = row
        }
        if (!target) {
          Notify.create({
            message: this.$t('labborrow.serial_invalid') + `（${code}）`,
            color: 'negative'
          })
          return
        }
        if (used.has(target.id)) {
          Notify.create({ message: this.$t('labborrow.batch_return_dup', { code }), color: 'negative' })
          return
        }
        used.add(target.id)
        tasks.push(postauth('labborrow/borrow/' + target.id + '/request_return/', {
          serial_no: target.serial_no || code,
          barcode: target.barcode || ''
        }))
      }
      this.returnSubmitting = true
      Promise.all(tasks).then(() => {
        const left = this.returnScanRows.length - tasks.length
        Notify.create({
          message: left > 0
            ? this.$t('labborrow.batch_return_partial_ok', { done: tasks.length, left })
            : this.$t('success'),
          color: 'positive'
        })
        this.returnDlg = false
        this.returnSubmitting = false
        this.getList()
      }).catch(() => {
        this.returnSubmitting = false
      })
    },
    extendDueGroup (group) {
      const targets = (group.items || []).filter(i => i.status === 'borrowed')
      if (!targets.length) return
      this.$q.dialog({
        title: this.$t('labborrow.extend_apply'),
        message: this.$t('labborrow.extend_apply_message'),
        prompt: { model: '7', type: 'number', label: this.$t('labborrow.extend_days') },
        cancel: true
      }).onOk(days => {
        const value = Number(days)
        if (!value || value < 1 || value > 365) {
          Notify.create({ message: this.$t('labborrow.extend_invalid'), color: 'negative' })
          return
        }
        Promise.all(targets.map(i => postauth('labborrow/borrow/' + i.id + '/extend/', { days: value }))).then(() => {
          Notify.create({ message: this.$t('labborrow.extend_submitted'), color: 'positive' })
          this.getList()
        })
      })
    },
    openBorrowResale (group) {
      const items = (group.items || [group.primary || group]).filter(i => i && i.status === 'borrowed')
      if (!items.length) return
      this.resaleCandidates = items.map(i => ({
        label: `${i.product_name} / ${i.serial_no}`,
        value: i.id,
        material_id: i.material_id
      }))
      this.resaleBorrowId = this.resaleCandidates[0].value
      this.resaleCustomer = ''
      this.resaleFiles = []
      this.resaleDlg = true
    },
    submitBorrowResale () {
      if (!(this.resaleCustomer || '').trim()) {
        Notify.create({ message: this.$t('labborrow.customer_name_required'), color: 'warning' })
        return
      }
      if (!this.resaleFiles.length) {
        Notify.create({ message: this.$t('labborrow.resale_attachment_required'), color: 'warning' })
        return
      }
      const fd = new FormData()
      fd.append('borrow_id', this.resaleBorrowId)
      fd.append('customer_name', this.resaleCustomer.trim())
      this.resaleFiles.forEach(f => fd.append('attachments', f))
      this.resaleSubmitting = true
      postauth('labborrow/resale/', fd).then(res => {
        Notify.create({ message: (res && res.detail) || this.$t('labborrow.resale_submitted'), color: 'positive' })
        this.resaleDlg = false
        this.resaleSubmitting = false
        this.getList()
      }).catch(() => {
        this.resaleSubmitting = false
      })
    },
    openBorrowDamage (group) {
      const items = (group.items || [group.primary || group]).filter(i => i && i.status === 'borrowed')
      if (!items.length) return
      this.damageCandidates = items.map(i => ({
        label: `${i.product_name} / ${i.serial_no}`,
        value: i.id
      }))
      this.damageBorrowId = this.damageCandidates[0].value
      this.damageReason = ''
      this.damageDlg = true
    },
    submitBorrowDamage () {
      if (!(this.damageReason || '').trim()) {
        Notify.create({ message: this.$t('labborrow.damage_reason_required'), color: 'warning' })
        return
      }
      if (!this.damageBorrowId) return
      this.damageSubmitting = true
      postauth('labborrow/damage/', {
        borrow_id: this.damageBorrowId,
        reason: this.damageReason.trim()
      }).then(res => {
        Notify.create({ message: (res && res.detail) || this.$t('labborrow.damage_submitted'), color: 'positive' })
        this.damageDlg = false
        this.damageSubmitting = false
        this.getList()
        Bus.$emit('refreshNotifyCounts')
      }).catch(() => {
        this.damageSubmitting = false
      })
    },
    cancelGroup (group) {
      const primary = group.primary || (group.items && group.items[0])
      if (!primary) return
      postauth('labborrow/borrow/' + primary.id + '/cancel/', {}).then(res => {
        Notify.create({ message: (res && res.detail) || this.$t('success'), color: 'positive' })
        this.getList()
      })
    }
  },
  watch: {
    '$route.name' () {
      this.getList()
    }
  },
  mounted () {
    window.addEventListener('paste', this.handlePaste)
    this.getList()
  },
  beforeDestroy () {
    window.removeEventListener('paste', this.handlePaste)
  }
}
</script>

<style scoped>
.deposit-paste-area {
  cursor: text;
  border-radius: 4px;
}

.deposit-paste-area:focus {
  outline: 2px solid rgba(25, 118, 210, 0.45);
  outline-offset: 2px;
}
</style>
