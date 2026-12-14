<template>
  <div class="q-pa-md" style="max-width: 960px">
    <q-card flat bordered class="shadow-24">
      <q-card-section>
        <div class="text-h6">{{ $t('menuItem.email_system') }}</div>
        <div class="text-caption text-grey">{{ $t('labborrow.email_system_tip') }}</div>
      </q-card-section>

      <q-tabs v-model="tab" dense class="text-primary" align="left">
        <q-tab name="smtp" label="SMTP 配置" />
        <q-tab name="archive" label="发件留档" />
      </q-tabs>
      <q-separator />

      <q-tab-panels v-model="tab" animated>
        <q-tab-panel name="smtp" class="q-pa-none">
          <q-card-section>
            <div class="text-subtitle1 q-mb-sm">配置说明</div>
            <q-list bordered dense class="rounded-borders">
              <q-item v-for="(line, idx) in (settings.guide || defaultGuide)" :key="idx">
                <q-item-section avatar><q-icon name="info" color="primary" /></q-item-section>
                <q-item-section>{{ line }}</q-item-section>
              </q-item>
            </q-list>
            <div v-if="(settings.missing || []).length" class="text-negative q-mt-sm">
              待完善：{{ (settings.missing || []).join(' / ') }}
            </div>
          </q-card-section>

          <q-separator />

          <q-card-section>
            <div class="text-subtitle1 q-mb-sm">SMTP 发件配置</div>
            <div class="row q-col-gutter-md">
              <div class="col-12 col-md-6">
                <q-input dense outlined v-model="form.email_host" label="SMTP 主机" hint="QQ邮箱：smtp.qq.com" />
              </div>
              <div class="col-12 col-md-3">
                <q-input dense outlined type="number" v-model.number="form.email_port" label="端口" hint="QQ 推荐 465（SSL）" @input="onPortChange" />
              </div>
              <div class="col-12 col-md-3 flex items-center">
                <q-toggle v-model="form.email_use_ssl" label="使用 SSL" :disable="Number(form.email_port) === 465" />
              </div>
              <div class="col-12 col-md-6">
                <q-input dense outlined v-model="form.email_host_user" label="发件账号（邮箱）" hint="例如 xxx@qq.com，不是系统登录名" />
              </div>
              <div class="col-12 col-md-6">
                <q-input
                  dense
                  outlined
                  :type="showPwd ? 'text' : 'password'"
                  v-model="form.email_host_password"
                  :label="settings.has_password ? '发件授权码（留空表示不修改）' : '发件授权码'"
                  hint="邮箱 SMTP 授权码，不是 QQ/系统登录密码"
                >
                  <template v-slot:append>
                    <q-icon :name="showPwd ? 'visibility_off' : 'visibility'" class="cursor-pointer" @click="showPwd = !showPwd" />
                  </template>
                </q-input>
              </div>
              <div class="col-12">
                <q-input dense outlined v-model="form.email_from" label="发件人显示地址（可同账号）" />
              </div>
            </div>
            <div class="q-mt-md row q-gutter-sm items-center">
              <q-btn color="primary" label="保存 SMTP 配置" :loading="saving" @click="saveConfig" />
              <q-badge :color="settings.configured ? 'positive' : 'negative'">
                {{ settings.configured ? '已配置可发信' : '未配置' }}
              </q-badge>
              <span class="text-caption text-grey">来源：{{ settings.source === 'db' ? '页面保存' : '环境变量/默认' }}</span>
            </div>
          </q-card-section>

          <q-separator />

          <q-card-section>
            <div class="text-subtitle1 q-mb-sm">{{ $t('labborrow.email_test') }}</div>
            <q-select
              dense
              outlined
              use-input
              fill-input
              hide-selected
              input-debounce="0"
              emit-value
              map-options
              clearable
              new-value-mode="add-unique"
              v-model="testTo"
              :options="filteredRecipients"
              :label="$t('labborrow.email_test_to')"
              hint="可选择下属用户，也可直接输入邮箱"
              @filter="filterRecipients"
              @input-value="onRecipientInput"
              class="q-mb-sm"
            />
            <q-btn color="secondary" :label="$t('labborrow.email_test')" :loading="testing" :disable="!settings.configured" @click="sendTest" />
          </q-card-section>
        </q-tab-panel>

        <q-tab-panel name="archive" class="q-pa-none">
          <q-card-section>
            <div class="row q-col-gutter-sm items-center q-mb-md">
              <div class="col-12 col-md-4">
                <q-select
                  dense
                  outlined
                  emit-value
                  map-options
                  v-model="archiveFilter"
                  :options="archiveTypeOptions"
                  label="邮件类型"
                />
              </div>
              <div class="col-12 col-md-5">
                <q-input dense outlined v-model="archiveSearch" label="搜索主题/收件人/正文" clearable @keyup.enter="loadArchive" />
              </div>
              <div class="col-12 col-md-3">
                <q-btn color="primary" outline icon="refresh" label="刷新" :loading="archiveLoading" @click="loadArchive" />
              </div>
            </div>
            <div class="text-caption text-grey q-mb-sm">仅 system 可见；系统发出的到期提醒与测试邮件都会留档。</div>
            <q-table
              flat
              bordered
              dense
              row-key="id"
              :columns="archiveColumns"
              :data="archiveRows"
              :loading="archiveLoading"
              :pagination.sync="archivePagination"
              no-data-label="暂无发件留档"
            >
              <template v-slot:body-cell-status="props">
                <q-td :props="props">
                  <q-badge :color="props.row.status === 'sent' ? 'positive' : 'negative'">
                    {{ props.row.status_label || props.row.status }}
                  </q-badge>
                </q-td>
              </template>
              <template v-slot:body-cell-actions="props">
                <q-td :props="props">
                  <q-btn flat dense color="primary" label="查看" @click="openDetail(props.row)" />
                </q-td>
              </template>
            </q-table>
          </q-card-section>
        </q-tab-panel>
      </q-tab-panels>

      <q-card-actions>
        <q-btn flat icon="refresh" :label="$t('refresh')" @click="onRefresh" />
      </q-card-actions>
    </q-card>

    <q-dialog v-model="detailOpen">
      <q-card style="min-width: 520px; max-width: 720px">
        <q-card-section>
          <div class="text-h6">发件详情</div>
        </q-card-section>
        <q-card-section class="q-pt-none" v-if="detail">
          <div class="q-mb-xs"><b>类型：</b>{{ detail.mail_type_label }}</div>
          <div class="q-mb-xs"><b>状态：</b>{{ detail.status_label }}</div>
          <div class="q-mb-xs"><b>时间：</b>{{ formatTime(detail.create_time) }}</div>
          <div class="q-mb-xs"><b>发件人：</b>{{ detail.from_email || '-' }}</div>
          <div class="q-mb-xs"><b>收件人：</b>{{ detail.recipient_name ? (detail.recipient_name + ' <' + detail.recipients + '>') : detail.recipients }}</div>
          <div class="q-mb-xs"><b>主题：</b>{{ detail.subject }}</div>
          <div class="q-mb-xs" v-if="detail.related_ids"><b>关联借用单：</b>{{ detail.related_ids }}</div>
          <div class="q-mb-xs text-negative" v-if="detail.error_message"><b>失败原因：</b>{{ detail.error_message }}</div>
          <div class="q-mt-md text-subtitle2">正文</div>
          <pre class="email-body">{{ detail.body }}</pre>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat label="关闭" v-close-popup />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </div>
</template>

<script>
import { getauth, postauth } from 'boot/axios_request'
import { Notify } from 'quasar'

export default {
  name: 'EmailSystemPage',
  data () {
    return {
      tab: 'smtp',
      settings: {},
      form: {
        email_host: 'smtp.qq.com',
        email_port: 465,
        email_use_ssl: true,
        email_host_user: '',
        email_host_password: '',
        email_from: ''
      },
      showPwd: false,
      saving: false,
      testing: false,
      testTo: '',
      recipientOptions: [],
      filteredRecipients: [],
      defaultGuide: [
        'SMTP 仅用于系统发信，不是系统登录账号。',
        'QQ邮箱：设置 → 账户 → 开启 SMTP 服务 → 生成授权码。',
        '主机 smtp.qq.com，端口 465，开启 SSL；账号填邮箱，密码填授权码。',
        'QQ 可勾选「SMTP发信后保存到服务器」以进入 QQ 已发送；本系统另有发件留档。'
      ],
      archiveLoading: false,
      archiveRows: [],
      archiveFilter: '',
      archiveSearch: '',
      archivePagination: { rowsPerPage: 10 },
      archiveTypeOptions: [
        { label: '全部类型', value: '' },
        { label: '到期提醒', value: 'due_reminder' },
        { label: '逾期提醒', value: 'overdue_reminder' },
        { label: '测试邮件', value: 'test' },
        { label: '其他', value: 'other' }
      ],
      archiveColumns: [
        { name: 'create_time', label: '发送时间', field: 'create_time', align: 'left', style: 'width: 150px', format: val => this.formatTime(val) },
        { name: 'mail_type_label', label: '类型', field: 'mail_type_label', align: 'left' },
        { name: 'recipient_name', label: '收件人', field: row => row.recipient_name || row.recipients, align: 'left' },
        { name: 'subject', label: '主题', field: 'subject', align: 'left' },
        { name: 'status', label: '状态', field: 'status', align: 'center' },
        { name: 'actions', label: '操作', field: 'actions', align: 'center' }
      ],
      detailOpen: false,
      detail: null
    }
  },
  watch: {
    tab (val) {
      if (val === 'archive') this.loadArchive()
    },
    archiveFilter () {
      if (this.tab === 'archive') this.loadArchive()
    }
  },
  methods: {
    formatTime (val) {
      if (!val) return '-'
      const d = new Date(val)
      if (Number.isNaN(d.getTime())) return String(val)
      const pad = n => String(n).padStart(2, '0')
      return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
    },
    onPortChange () {
      const port = Number(this.form.email_port)
      if (port === 465) this.form.email_use_ssl = true
      if (port === 587) this.form.email_use_ssl = false
    },
    onRefresh () {
      if (this.tab === 'archive') this.loadArchive()
      else this.load()
    },
    load () {
      getauth('labborrow/email_settings/').then(res => {
        this.settings = res || {}
        this.form.email_host = res.email_host || 'smtp.qq.com'
        this.form.email_port = Number(res.email_port || 465)
        this.form.email_use_ssl = res.email_use_ssl !== false
        this.onPortChange()
        this.form.email_host_user = res.email_host_user || ''
        this.form.email_from = res.default_from_email || res.email_host_user || ''
        this.form.email_host_password = ''
        this.recipientOptions = res.recipients || []
        this.filteredRecipients = this.recipientOptions.slice()
      }).catch(err => {
        Notify.create({ message: (err && err.detail) || '加载失败', color: 'negative' })
      })
    },
    loadArchive () {
      this.archiveLoading = true
      const params = []
      if (this.archiveFilter) params.push('mail_type=' + encodeURIComponent(this.archiveFilter))
      if (this.archiveSearch) params.push('search=' + encodeURIComponent(this.archiveSearch))
      params.push('limit=200')
      const qs = params.length ? ('?' + params.join('&')) : ''
      getauth('labborrow/email_sent_logs/' + qs).then(res => {
        this.archiveRows = (res && res.results) || []
      }).catch(err => {
        Notify.create({ message: (err && err.detail) || '加载留档失败', color: 'negative' })
      }).finally(() => { this.archiveLoading = false })
    },
    openDetail (row) {
      this.detail = row
      this.detailOpen = true
    },
    saveConfig () {
      this.onPortChange()
      if (!this.form.email_host_user) {
        Notify.create({ message: '请填写发件账号（邮箱）', color: 'warning' })
        return
      }
      if (!this.settings.has_password && !this.form.email_host_password) {
        Notify.create({ message: '请填写发件授权码', color: 'warning' })
        return
      }
      this.saving = true
      const payload = {
        action: 'save',
        email_host: this.form.email_host,
        email_port: this.form.email_port,
        email_use_ssl: this.form.email_use_ssl,
        email_host_user: this.form.email_host_user,
        email_from: this.form.email_from || this.form.email_host_user
      }
      if (this.form.email_host_password) payload.email_host_password = this.form.email_host_password
      postauth('labborrow/email_settings/', payload).then(res => {
        Notify.create({ message: (res && res.detail) || '已保存', color: 'positive' })
        this.load()
      }).finally(() => { this.saving = false })
    },
    filterRecipients (val, update) {
      update(() => {
        const needle = String(val || '').toLowerCase()
        if (!needle) {
          this.filteredRecipients = this.recipientOptions.slice()
          return
        }
        this.filteredRecipients = this.recipientOptions.filter(opt => {
          const hay = `${opt.label || ''} ${opt.value || ''}`.toLowerCase()
          return hay.indexOf(needle) !== -1
        })
      })
    },
    onRecipientInput (val) {
      if (val && String(val).indexOf('@') !== -1) this.testTo = String(val).trim()
    },
    sendTest () {
      const target = String(this.testTo || '').trim()
      if (!target) {
        Notify.create({ message: this.$t('labborrow.email_test_to_required'), color: 'negative' })
        return
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(target)) {
        Notify.create({ message: this.$t('labborrow.email_hint'), color: 'negative' })
        return
      }
      this.testing = true
      postauth('labborrow/email_settings/', { action: 'test', to: target }).then(res => {
        Notify.create({ message: (res && res.detail) || this.$t('success'), color: 'positive' })
        this.loadArchive()
      }).finally(() => { this.testing = false })
    }
  },
  mounted () {
    this.load()
  }
}
</script>

<style scoped>
.email-body {
  white-space: pre-wrap;
  word-break: break-word;
  background: #f5f5f5;
  border-radius: 4px;
  padding: 12px;
  margin: 0;
  font-family: inherit;
  font-size: 13px;
  line-height: 1.6;
}
</style>
