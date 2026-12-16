<template>
  <div>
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
            <q-btn :label="$t('labborrow.pending_approve')" :outline="status !== 'pending'" color="primary" @click="setStatus('pending')" />
            <q-btn label="全部" :outline="status !== 'all'" color="secondary" @click="setStatus('all')" />
            <q-btn :label="$t('refresh')" icon="refresh" @click="getList" />
          </q-btn-group>
          <q-space />
          <div class="text-caption text-grey">{{ roleTip }}</div>
        </template>
        <template v-slot:body="props">
          <q-tr :props="props">
            <q-td key="apply_type_label" :props="props">{{ props.row.apply_type_label }}</q-td>
            <q-td key="staff_type_label" :props="props">{{ props.row.staff_type_label }}</q-td>
            <q-td key="hiklink" :props="props">{{ props.row.hiklink }}</q-td>
            <q-td key="real_name" :props="props">{{ props.row.real_name }}</q-td>
            <q-td key="status" :props="props">{{ statusLabel(props.row.status) }}</q-td>
            <q-td key="create_time" :props="props">{{ props.row.create_time }}</q-td>
            <q-td key="action" :props="props" style="min-width: 180px">
              <template v-if="props.row.status === 'pending'">
                <q-btn dense color="positive" class="q-ma-xs" label="通过" @click="doAction(props.row, 'approve')" />
                <q-btn dense color="negative" class="q-ma-xs" label="驳回" @click="doAction(props.row, 'reject')" />
              </template>
              <span v-else class="text-grey">{{ props.row.approve_by }} {{ props.row.remark }}</span>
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

export default {
  name: 'RegisterApprove',
  data () {
    return {
      table_list: [],
      loading: false,
      status: 'pending',
      height: this.$q.screen.height - 220 + 'px',
      pagination: { page: 1, rowsPerPage: 30 },
      roleTip: '加载中…',
      columns: [
        { name: 'apply_type_label', label: '申请类型', field: 'apply_type_label', align: 'left' },
        { name: 'staff_type_label', label: '职位', field: 'staff_type_label', align: 'center' },
        { name: 'hiklink', label: 'HikLink 账号', field: 'hiklink', align: 'left' },
        { name: 'real_name', label: '姓名', field: 'real_name', align: 'left' },
        { name: 'status', label: '状态', field: 'status', align: 'center' },
        { name: 'create_time', label: '申请时间', field: 'create_time', align: 'center' },
        { name: 'action', label: '操作', field: 'action', align: 'center' }
      ]
    }
  },
  methods: {
    statusLabel (s) {
      return ({ pending: '待审批', approved: '已通过', rejected: '已驳回' })[s] || s
    },
    setStatus (s) {
      this.status = s
      this.getList()
    },
    syncRole () {
      return getauth('staff/me/').then(me => {
        if (me && me.id) {
          LocalStorage.set('login_id', me.id)
          LocalStorage.set('staff_type', me.staff_type || '')
          LocalStorage.set('staff_type_label', me.staff_type_label || '')
          if (me.real_name) LocalStorage.set('real_name', me.real_name)
        }
        if (me && me.can_approve_admin) this.roleTip = 'system：可审批管理员与用户申请'
        else if (me && me.can_approve_user) this.roleTip = '管理员：仅可审批用户（销售/技术）申请'
        else this.roleTip = '当前账号无审批权限'
        return me
      }).catch(() => {
        this.roleTip = '无法获取当前角色，请重新登录'
        return null
      })
    },
    getList () {
      this.loading = true
      this.syncRole().finally(() => {
        getauth('staff/apply/list/?status=' + this.status).then(reg => {
          this.table_list = (reg.results || []).map(r => ({ ...r, _kind: 'register' }))
          this.loading = false
        }).catch(err => {
          this.loading = false
          this.table_list = []
          Notify.create({
            message: (err && err.detail) || '加载审批列表失败，请确认已用 system/管理员账号登录',
            color: 'negative'
          })
        })
      })
    },
    doAction (row, action) {
      this.$q.dialog({
        title: action === 'approve' ? '通过申请' : '驳回申请',
        prompt: { model: '', type: 'text', label: '审批意见' },
        cancel: true
      }).onOk(remark => {
        postauth('staff/apply/' + row.id + '/action/', { action, remark }).then(res => {
          const msg = res.detail || '操作成功'
          Notify.create({ message: msg, color: 'positive', timeout: 3500 })
          this.getList()
        })
      })
    }
  },
  mounted () {
    this.getList()
  }
}
</script>
