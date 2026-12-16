<template>
  <div>
    <transition appear enter-active-class="animated fadeIn">
      <q-table
        class="my-sticky-header-column-table shadow-24 align-fix-table"
        :data="filterStatus === 'resale_pending' ? resaleRows : (filterStatus === 'damage_pending' ? damageRows : displayRows)"
        :row-key="(filterStatus === 'resale_pending' || filterStatus === 'damage_pending') ? 'id' : 'row_key'"
        :loading="loading"
        :columns="filterStatus === 'resale_pending' ? resaleColumns : (filterStatus === 'damage_pending' ? damageColumns : columns)"
        :pagination.sync="pagination"
        hide-bottom
        flat
        bordered
        :table-style="{ height: height }"
      >
        <template v-slot:top>
          <q-btn-group push>
            <q-btn :label="$t('labborrow.pending_approve')" :outline="filterStatus !== 'pending_approve'" color="primary" @click="setFilter('pending_approve')" />
            <q-btn :label="$t('labborrow.pending_return')" :outline="filterStatus !== 'pending_return'" color="secondary" @click="setFilter('pending_return')" />
            <q-btn :label="$t('labborrow.extend_approve_tab')" :outline="filterStatus !== 'extend_pending'" color="deep-orange" @click="setFilter('extend_pending')" />
            <q-btn :label="$t('labborrow.resale_admin')" :outline="filterStatus !== 'resale_pending'" color="purple" @click="setFilter('resale_pending')" />
            <q-btn :label="$t('labborrow.damage_admin')" :outline="filterStatus !== 'damage_pending'" color="negative" @click="setFilter('damage_pending')" />
            <q-btn :label="$t('refresh')" icon="refresh" @click="getList" />
          </q-btn-group>
        </template>
        <template v-if="filterStatus === 'resale_pending'" v-slot:body="props">
          <q-tr :props="props">
            <q-td key="material_id" :props="props">{{ props.row.material_id }}</q-td>
            <q-td key="customer_name" :props="props">{{ props.row.customer_name || '-' }}</q-td>
            <q-td key="applicant_name" :props="props">{{ props.row.applicant_name || '-' }}</q-td>
            <q-td key="source" :props="props">{{ props.row.source === 'borrow' ? $t('labborrow.resale_from_borrow') : $t('labborrow.resale_direct') }}</q-td>
            <q-td key="attachments" :props="props">
              <q-btn v-for="(url, i) in (props.row.attachments || [])" :key="url" dense flat color="primary" :label="`${$t('attachment')} ${i + 1}`" @click="openMedia(url)" />
            </q-td>
            <q-td key="action" :props="props" class="text-center">
              <q-btn dense color="positive" class="q-ma-xs" :label="$t('labborrow.resale_approve')" @click="reviewResale(props.row, 'approve')" />
              <q-btn dense color="negative" class="q-ma-xs" :label="$t('labborrow.resale_reject')" @click="reviewResale(props.row, 'reject')" />
            </q-td>
          </q-tr>
        </template>
        <template v-else-if="filterStatus === 'damage_pending'" v-slot:body="props">
          <q-tr :props="props">
            <q-td key="product_name" :props="props">
              <div>{{ props.row.product_name || '-' }}</div>
              <div class="text-caption text-grey">{{ props.row.serial_no || '-' }}</div>
            </q-td>
            <q-td key="applicant_name" :props="props">{{ props.row.applicant_name || '-' }}</q-td>
            <q-td key="reason" :props="props">{{ props.row.reason || '-' }}</q-td>
            <q-td key="create_time" :props="props">{{ props.row.create_time || '-' }}</q-td>
            <q-td key="action" :props="props" class="text-center">
              <q-btn dense color="positive" class="q-ma-xs" :label="$t('labborrow.damage_approve')" @click="reviewDamage(props.row, 'approve')" />
              <q-btn dense color="negative" class="q-ma-xs" :label="$t('labborrow.damage_reject')" @click="reviewDamage(props.row, 'reject')" />
            </q-td>
          </q-tr>
        </template>
        <template v-else v-slot:body="props">
          <q-tr :props="props" :class="{ 'bg-orange-1': props.row.borrower_changed }">
            <q-td key="product_name" :props="props">
              <div>{{ props.row.product_label }}</div>
              <div class="text-caption text-grey">{{ props.row.serial_list.join('、') }}</div>
              <div v-if="props.row.is_group" class="text-caption text-primary">
                {{ $t('labborrow.batch_items', { count: props.row.items.length }) }}
              </div>
            </q-td>
            <q-td key="borrower_name" :props="props">
              {{ props.row.borrower_name }}
              <q-badge v-if="props.row.borrower_changed" color="orange" class="q-ml-xs">{{ $t('labborrow.borrower_changed_badge') }}</q-badge>
            </q-td>
            <q-td key="use_org" :props="props">{{ props.row.use_org || '-' }}</q-td>
            <q-td key="borrow_matter" :props="props">{{ props.row.borrow_matter || '-' }}</q-td>
            <q-td key="status" :props="props" class="text-center">{{ statusLabel(props.row.status) }}</q-td>
            <q-td key="deposit_amount" :props="props" class="text-right">{{ props.row.deposit_amount }}</q-td>
            <q-td key="due_date" :props="props" class="text-center">{{ formatPeriod(props.row) }}</q-td>
            <q-td key="action" :props="props" class="text-center" style="min-width: 220px">
              <q-btn dense flat color="primary" class="q-ma-xs" :label="$t('labborrow.view_detail')" @click="openDetail(props.row)" />
              <template v-if="props.row.status === 'pending_return'">
                <q-btn dense color="primary" class="q-ma-xs" :label="$t('labborrow.confirm_return')" @click="confirmReturn(props.row)" />
              </template>
              <template v-else-if="props.row.status === 'borrowed' && props.row.extend_request_status === 'pending'">
                <q-btn dense color="positive" class="q-ma-xs" :label="$t('labborrow.extend_agree')" @click="extendAction(props.row, 'approve')" />
                <q-btn dense color="negative" class="q-ma-xs" :label="$t('labborrow.extend_reject')" @click="extendAction(props.row, 'reject')" />
              </template>
            </q-td>
          </q-tr>
        </template>
      </q-table>
    </transition>

    <q-dialog v-model="detailDlg">
      <q-card style="width: 720px; max-width: 94vw">
        <q-card-section>
          <div class="text-h6">{{ $t('labborrow.view_detail') }}</div>
          <q-banner v-if="detail.borrower_changed" dense class="bg-orange-2 q-mt-sm">
            {{ $t('labborrow.borrower_changed_tip') }}
          </q-banner>
        </q-card-section>
        <q-card-section class="q-gutter-xs">
          <div><b>{{ $t('labborrow.borrow_matter') }}：</b>{{ detail.borrow_matter || '-' }}</div>
          <div><b>{{ $t('labborrow.use_org') }}：</b>{{ detail.use_org || '-' }}</div>
          <div><b>{{ $t('labborrow.use_period') }}：</b>{{ formatPeriod(detail) }}</div>
          <div><b>{{ $t('labborrow.usage_purpose') }}：</b>{{ detail.usage_purpose || '-' }}</div>
          <div><b>{{ $t('labborrow.equipment_demand') }}：</b>{{ detail.equipment_demand || '-' }}</div>
          <div><b>{{ $t('labborrow.responsible_person') }}：</b>{{ detail.responsible_person || '-' }}</div>
          <div><b>{{ $t('labborrow.borrower') }}：</b>{{ detail.borrower_name || '-' }}</div>
          <div><b>{{ $t('labborrow.apply_group') }}：</b>{{ detail.apply_group_id || '-' }}</div>
          <div><b>{{ $t('labborrow.deposit_payer') }}：</b>{{ detail.deposit_payer || '-' }}</div>
          <div><b>{{ $t('labborrow.deposit_pay_time') }}：</b>{{ detail.deposit_pay_time || '-' }}</div>
          <div><b>{{ $t('labborrow.deposit_pay_account') }}：</b>{{ detail.deposit_pay_account || '-' }}</div>
          <div v-if="detail.deposit_screenshot" class="q-mt-sm">
            <div class="text-weight-medium q-mb-xs">{{ $t('labborrow.deposit_screenshot') }}</div>
            <q-img :src="mediaUrl(detail.deposit_screenshot)" style="max-width: 440px; max-height: 320px; cursor: zoom-in" contain @click="imageDlg = true" />
            <q-btn flat dense color="primary" :label="$t('labborrow.view_detail')" @click="imageDlg = true" />
          </div>
          <q-markup-table flat dense bordered class="q-mt-sm">
            <thead>
              <tr>
                <th class="text-left">{{ $t('labborrow.product_name') }}</th>
                <th class="text-left">{{ $t('labborrow.serial_no') }}</th>
                <th class="text-right">{{ $t('labborrow.deposit_amount') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="it in detail.items || []" :key="it.id">
                <td>{{ it.product_name }}</td>
                <td>{{ it.serial_no }}</td>
                <td class="text-right">{{ it.deposit_amount }}</td>
              </tr>
            </tbody>
          </q-markup-table>
        </q-card-section>
        <q-card-actions align="right">
          <template v-if="detail.status === 'pending_approve'">
            <q-btn color="positive" :label="$t('labborrow.pass')" @click="approve(detail, 'pass')" />
            <q-btn color="negative" :label="$t('labborrow.reject')" @click="approve(detail, 'reject')" />
          </template>
          <q-btn flat :label="$t('close')" v-close-popup />
        </q-card-actions>
      </q-card>
    </q-dialog>
    <attachment-preview
      v-model="imageDlg"
      :url="mediaUrl(detail.deposit_screenshot)"
      :file-name="detail.deposit_screenshot || $t('labborrow.deposit_screenshot')"
    />
  </div>
</template>

<script>
import { getauth, postauth, baseurl } from 'boot/axios_request'
import { Notify, openURL } from 'quasar'
import Bus from 'boot/bus.js'
import AttachmentPreview from 'components/AttachmentPreview.vue'

export default {
  name: 'LabApprove',
  components: { AttachmentPreview },
  data () {
    return {
      table_list: [],
      resaleRows: [],
      damageRows: [],
      loading: false,
      filterStatus: 'pending_approve',
      height: this.$q.screen.height - 280 + 'px',
      pagination: { page: 1, rowsPerPage: 30 },
      detailDlg: false,
      imageDlg: false,
      detail: {},
      columns: [
        { name: 'product_name', label: this.$t('labborrow.product_name'), field: 'product_label', align: 'left' },
        { name: 'borrower_name', label: this.$t('labborrow.borrower'), field: 'borrower_name', align: 'left' },
        { name: 'use_org', label: this.$t('labborrow.use_org'), field: 'use_org', align: 'left' },
        { name: 'borrow_matter', label: this.$t('labborrow.borrow_matter'), field: 'borrow_matter', align: 'left' },
        { name: 'status', label: this.$t('labborrow.status'), field: 'status', align: 'center' },
        { name: 'deposit_amount', label: this.$t('labborrow.deposit_amount'), field: 'deposit_amount', align: 'right' },
        { name: 'due_date', label: this.$t('labborrow.use_period'), field: 'due_date', align: 'center' },
        { name: 'action', label: this.$t('action'), field: 'action', align: 'center' }
      ],
      resaleColumns: [
        { name: 'material_id', label: this.$t('labborrow.material_id'), field: 'material_id', align: 'left' },
        { name: 'customer_name', label: this.$t('labborrow.customer_name'), field: 'customer_name', align: 'left' },
        { name: 'applicant_name', label: this.$t('labborrow.borrower'), field: 'applicant_name', align: 'left' },
        { name: 'source', label: this.$t('labborrow.resale_source'), field: 'source', align: 'center' },
        { name: 'attachments', label: this.$t('attachment'), field: 'attachments', align: 'center' },
        { name: 'action', label: this.$t('action'), field: 'action', align: 'center' }
      ],
      damageColumns: [
        { name: 'product_name', label: this.$t('labborrow.product_name'), field: 'product_name', align: 'left' },
        { name: 'applicant_name', label: this.$t('labborrow.borrower'), field: 'applicant_name', align: 'left' },
        { name: 'reason', label: this.$t('labborrow.damage_reason'), field: 'reason', align: 'left' },
        { name: 'create_time', label: this.$t('createtime'), field: 'create_time', align: 'center' },
        { name: 'action', label: this.$t('action'), field: 'action', align: 'center' }
      ]
    }
  },
  computed: {
    displayRows () {
      const groups = {}
      const singles = []
      ;(this.table_list || []).forEach(row => {
        const gid = (row.apply_group_id || '').trim()
        if (gid) {
          if (!groups[gid]) groups[gid] = []
          groups[gid].push(row)
        } else {
          singles.push(this.wrapRow([row]))
        }
      })
      return Object.keys(groups).map(gid => this.wrapRow(groups[gid], gid))
        .concat(singles)
        .sort((a, b) => (b.primary.id || 0) - (a.primary.id || 0))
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
      const depositSum = list.reduce((s, i) => s + Number(i.deposit_amount || 0), 0)
      return {
        row_key: groupId || ('a-' + primary.id),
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
        status: primary.status,
        deposit_amount: Math.round(depositSum * 100) / 100,
        deposit_screenshot: primary.deposit_screenshot,
        deposit_payer: primary.deposit_payer,
        deposit_pay_account: primary.deposit_pay_account,
        deposit_pay_time: primary.deposit_pay_time,
        extend_request_status: list.some(item => item.extend_request_status === 'pending') ? 'pending' : ''
      }
    },
    statusLabel (s) {
      return this.$t('labborrow.borrow_status_' + s) || s
    },
    formatPeriod (row) {
      if (!row) return '-'
      const a = row.start_date || ''
      const b = row.due_date || ''
      if (a && b) return a + ' ~ ' + b
      return b || a || '-'
    },
    openDetail (row) {
      this.detail = row || {}
      this.detailDlg = true
    },
    setFilter (s) {
      this.filterStatus = s
      this.getList()
    },
    openMedia (url) {
      if (!url) return
      const full = this.mediaUrl(url)
      openURL(full)
    },
    mediaUrl (url) {
      if (!url) return ''
      return url.startsWith('http') ? url : (baseurl.replace(/\/$/, '') + '/' + url.replace(/^\//, ''))
    },
    getList () {
      this.loading = true
      if (this.filterStatus === 'resale_pending') {
        getauth('labborrow/resale/').then(res => {
          this.resaleRows = (res.results || []).filter(r => r.status === 'pending')
          this.loading = false
        }).catch(() => { this.loading = false })
        return
      }
      if (this.filterStatus === 'damage_pending') {
        getauth('labborrow/damage/?status=pending').then(res => {
          this.damageRows = (res.results || []).filter(r => r.status === 'pending')
          this.loading = false
        }).catch(() => { this.loading = false })
        return
      }
      getauth('labborrow/borrow/?status=' + this.filterStatus + '&max_page=500').then(res => {
        this.table_list = res.results || res || []
        this.loading = false
      }).catch(() => { this.loading = false })
    },
    reviewResale (row, action) {
      postauth('labborrow/resale/' + row.id + '/action/', { action }).then(() => {
        Notify.create({ message: this.$t('labborrow.resale_reviewed'), color: 'positive' })
        this.getList()
        Bus.$emit('refreshNotifyCounts')
      })
    },
    reviewDamage (row, action) {
      postauth('labborrow/damage/' + row.id + '/action/', { action }).then(() => {
        Notify.create({ message: this.$t('labborrow.damage_reviewed'), color: 'positive' })
        this.getList()
        Bus.$emit('refreshNotifyCounts')
      })
    },
    approve (row, action) {
      const primary = row.primary || row
      this.$q.dialog({
        title: action === 'pass' ? this.$t('labborrow.pass') : this.$t('labborrow.reject'),
        prompt: { model: '', type: 'text', label: this.$t('labborrow.approve_remark') },
        cancel: true
      }).onOk(remark => {
        postauth('labborrow/borrow/' + primary.id + '/approve/', {
          action,
          approve_remark: remark
        }).then(res => {
          Notify.create({ message: (res && res.detail) || this.$t('success'), color: 'positive' })
          this.detailDlg = false
          this.getList()
          Bus.$emit('refreshNotifyCounts')
        })
      })
    },
    confirmReturn (row) {
      const items = (row.items || [row.primary]).filter(i => i && i.status === 'pending_return')
      if (!items.length) return
      const totalDeposit = Math.round(items.reduce((s, i) => s + Number(i.deposit_amount || 0), 0) * 100) / 100
      this.$q.dialog({
        title: this.$t('labborrow.confirm_return'),
        message: this.$t('labborrow.confirm_return_tip') + `\n${this.$t('labborrow.refund_amount')}合计：${totalDeposit}（${items.length} 件）`,
        prompt: { model: String(totalDeposit), type: 'number', label: this.$t('labborrow.refund_amount') },
        cancel: true
      }).onOk(refund => {
        const entered = Number(refund)
        const total = totalDeposit > 0 ? totalDeposit : 0
        // 默认按各件押金退还；若管理员改了总额，则按比例分摊到各件
        const useScale = Number.isFinite(entered) && total > 0 && Math.abs(entered - total) > 0.009
        const scale = useScale ? (entered / total) : 1
        Promise.all(items.map(i => {
          const base = Number(i.deposit_amount || 0)
          const amount = Math.round(base * scale * 100) / 100
          return postauth('labborrow/borrow/' + i.id + '/confirm_return/', {
            refund_amount: amount,
            return_remark: this.$t('labborrow.return_pass_remark')
          })
        })).then(() => {
          Notify.create({ message: this.$t('success'), color: 'positive' })
          this.getList()
          Bus.$emit('refreshNotifyCounts')
        })
      })
    },
    extendAction (row, action) {
      const targets = (row.items || [row.primary || row]).filter(item => item && item.extend_request_status === 'pending')
      if (!targets.length) return
      this.$q.dialog({
        title: action === 'approve' ? this.$t('labborrow.extend_agree') : this.$t('labborrow.extend_reject'),
        prompt: { model: '', type: 'text', label: this.$t('labborrow.approve_note') },
        cancel: true
      }).onOk(remark => {
        Promise.all(targets.map(item => postauth('labborrow/borrow/' + item.id + '/extend/action/', { action, remark }))).then(() => {
          Notify.create({ message: this.$t('labborrow.extend_processed'), color: 'positive' })
          this.getList()
          Bus.$emit('refreshNotifyCounts')
        })
      })
    }
  },
  mounted () {
    this.getList()
  }
}
</script>
