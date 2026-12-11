<template>
  <q-page class="page-shell">
    <div class="main-table">
      <transition appear enter-active-class="animated fadeIn">
        <q-table
          class="my-sticky-header-column-table shadow-24 align-fix-table"
          :data="table_list"
          row-key="id"
          :loading="loading"
          :columns="columns"
          :pagination.sync="pagination"
          hide-bottom
          flat
          bordered
          :table-style="{ height: height }"
        >
          <template v-slot:top>
            <q-btn-group push>
              <q-btn :label="$t('refresh')" icon="refresh" @click="getList" />
              <q-btn
                v-if="isMaster"
                outline
                color="primary"
                icon="settings"
                label="云日志设置"
                @click="openCloudDlg"
              />
              <q-btn
                v-if="isMaster"
                outline
                color="secondary"
                icon="cloud_upload"
                label="立即上传云日志"
                :loading="uploading"
                @click="uploadNow"
              />
            </q-btn-group>
            <q-space />
            <q-input dense outlined style="min-width: 220px" v-model="filter" placeholder="搜索操作人/内容" clearable @keyup.enter="getList">
              <template v-slot:append>
                <q-icon name="search" class="cursor-pointer" @click="getList" />
              </template>
            </q-input>
          </template>

          <template v-slot:body="props">
            <q-tr :props="props">
              <q-td key="create_time" :props="props" style="white-space: nowrap; width: 170px">
                {{ props.row.create_time }}
              </q-td>
              <q-td key="summary" :props="props" style="min-width: 360px; max-width: 560px">
                <div class="text-body2">
                  <b>{{ props.row.actor_name || '未知用户' }}</b>
                  {{ roleLabel(props.row.actor_role) ? `（${roleLabel(props.row.actor_role)}）` : '' }}
                  {{ props.row.action || '进行了操作' }}
                </div>
                <div class="text-caption text-grey" style="white-space: normal; word-break: break-word">
                  {{ props.row.detail || '-' }}
                </div>
              </q-td>
              <q-td key="synced" :props="props" style="width: 100px" class="text-center">
                <q-badge :color="props.row.synced ? 'positive' : 'grey'">
                  {{ props.row.synced ? '已上传' : '待上传' }}
                </q-badge>
              </q-td>
              <q-td key="ip" :props="props" style="width: 130px; white-space: nowrap">
                {{ props.row.ip || '-' }}
              </q-td>
            </q-tr>
          </template>
        </q-table>
      </transition>
    </div>

    <q-dialog v-model="cloudDlg">
      <q-card style="min-width: 380px">
        <q-card-section class="text-h6">云日志上传设置</q-card-section>
        <q-card-section class="form-stack">
          <q-toggle v-model="cloudForm.enabled" label="启用定时上传到 GitHub cloud-logs/" />
          <q-input
            dense
            outlined
            stack-label
            type="number"
            v-model.number="cloudForm.interval"
            label="上传间隔（分钟）"
            hint="范围 5~1440，仅总管可改"
          />
          <div class="text-caption text-grey">上次上传：{{ cloudForm.lastUpload || '-' }}</div>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat label="取消" v-close-popup />
          <q-btn color="primary" label="保存" @click="saveCloud" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script>
import { getauth, postauth } from 'boot/axios_request'
import { LocalStorage, Notify } from 'quasar'

export default {
  name: 'OpLogPage',
  data () {
    return {
      table_list: [],
      loading: false,
      uploading: false,
      filter: '',
      height: this.$q.screen.height - 220 + 'px',
      pagination: { page: 1, rowsPerPage: 50 },
      cloudDlg: false,
      cloudForm: {
        enabled: true,
        interval: 60,
        lastUpload: ''
      },
      columns: [
        { name: 'create_time', label: '时间', field: 'create_time', align: 'left', style: 'width: 170px' },
        { name: 'summary', label: '操作内容', field: 'action', align: 'left' },
        { name: 'synced', label: '云日志', field: 'synced', align: 'center', style: 'width: 100px' },
        { name: 'ip', label: 'IP', field: 'ip', align: 'left', style: 'width: 130px' }
      ]
    }
  },
  computed: {
    isMaster () {
      const t = LocalStorage.getItem('staff_type') || ''
      return t === 'Master' || t === '总管' || t === 'system'
    }
  },
  methods: {
    roleLabel (r) {
      const map = { Master: 'system', system: 'system', 总管: 'system', Admin: '管理员', Sales: '销售', Technical: '技术' }
      return map[r] || r || ''
    },
    getList () {
      this.loading = true
      let url = 'labborrow/oplog/'
      if (this.filter) url += '?search=' + encodeURIComponent(this.filter)
      getauth(url).then(res => {
        this.table_list = res.results || []
        this.loading = false
      }).catch(() => {
        this.table_list = []
        this.loading = false
      })
    },
    openCloudDlg () {
      getauth('labborrow/settings/').then(res => {
        this.cloudForm.enabled = res.cloud_log_enabled !== false
        this.cloudForm.interval = res.cloud_log_interval_minutes || 60
        this.cloudForm.lastUpload = res.cloud_log_last_upload || ''
        this.cloudDlg = true
      })
    },
    saveCloud () {
      postauth('labborrow/settings/', {
        cloud_log_enabled: this.cloudForm.enabled,
        cloud_log_interval_minutes: this.cloudForm.interval
      }).then(res => {
        Notify.create({ message: '云日志设置已保存', color: 'positive' })
        this.cloudDlg = false
        this.cloudForm.interval = res.cloud_log_interval_minutes || this.cloudForm.interval
      })
    },
    uploadNow () {
      this.uploading = true
      postauth('labborrow/oplog/cloud_upload/', {}).then(res => {
        Notify.create({
          message: `已上传 ${res.count || 0} 条` + (res.path ? ` → ${res.path}` : ''),
          color: 'positive',
          timeout: 3500
        })
        this.uploading = false
        this.getList()
      }).catch(err => {
        this.uploading = false
        const msg = (err && (err.detail || err.msg)) || '云日志上传失败'
        Notify.create({ message: String(msg), color: 'negative', timeout: 5000 })
      })
    }
  },
  mounted () {
    this.getList()
  }
}
</script>

