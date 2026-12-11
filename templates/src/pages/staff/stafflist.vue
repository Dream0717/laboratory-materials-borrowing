<template>
  <div>
    <transition appear enter-active-class="animated fadeIn">
      <q-table
        id="table"
        class="my-sticky-header-column-table shadow-24"
        :data="table_list"
        row-key="id"
        :separator="separator"
        :loading="loading"
        :columns="columns"
        hide-bottom
        :pagination.sync="pagination"
        :no-data-label="$t('no_data')"
        :no-results-label="$t('no_match')"
        :table-style="{ height: height }"
        flat
        bordered
      >
        <template v-slot:top>
          <q-btn-group push>
            <q-btn
              :label="$t('new')"
              icon="add"
              @click="newForm = true"
            >
              <q-tooltip content-class="bg-amber text-black shadow-4" :offset="[10, 10]" content-style="font-size: 12px">{{ $t('newtip') }}</q-tooltip>
            </q-btn>
            <q-btn :label="$t('refresh')" icon="refresh" @click="reFresh()">
              <q-tooltip content-class="bg-amber text-black shadow-4" :offset="[10, 10]" content-style="font-size: 12px">{{ $t('refreshtip') }}</q-tooltip>
            </q-btn>
            <q-btn :label="$t('download')" icon="cloud_download" @click="downloadData()">
              <q-tooltip content-class="bg-amber text-black shadow-4" :offset="[10, 10]" content-style="font-size: 12px">{{ $t('downloadtip') }}</q-tooltip>
            </q-btn>
          </q-btn-group>
          <q-space />
          <q-input outlined rounded dense debounce="300" color="primary" v-model="filter" :placeholder="$t('search')" @input="getSearchList()" @keyup.enter="getSearchList()">
            <template v-slot:append>
              <q-icon name="search" @click="getSearchList()"/>
            </template>
          </q-input>
        </template>
        <template v-slot:body="props">
          <q-tr :props="props">
            <template v-if="props.row.id === editid">
              <q-td key="staff_name" :props="props">
                <q-input
                  dense
                  outlined
                  square
                  v-model="editFormData.staff_name"
                  :label="$t('staff.view_staff.staff_name')"
                  :hint="$t('staff.view_staff.staff_name_hint')"
                  autofocus
                  :rules="[val => (val && val.length > 0) || error1]"
                />
              </q-td>
            </template>
            <template v-else-if="props.row.id !== editid">
              <q-td key="staff_name" :props="props">{{ props.row.staff_name }}</q-td>
            </template>
            <template v-if="props.row.id === editid">
              <q-td key="real_name" :props="props">
                <q-input
                  dense
                  outlined
                  square
                  v-model="editFormData.real_name"
                  :label="$t('staff.view_staff.real_name')"
                  :rules="[val => (val && val.length > 0) || error3]"
                />
              </q-td>
            </template>
            <template v-else-if="props.row.id !== editid">
              <q-td key="real_name" :props="props">{{ props.row.real_name }}</q-td>
            </template>
            <template v-if="props.row.id === editid">
              <q-td key="staff_type" :props="props">
                <q-select
                  dense
                  outlined
                  square
                  v-model="editFormData.staff_type"
                  :options="staff_type_list"
                  emit-value
                  map-options
                  transition-show="scale"
                  transition-hide="scale"
                  :label="$t('staff.view_staff.staff_type')"
                  :rules="[val => (val && val.length > 0) || error2]"
                />
              </q-td>
            </template>
            <template v-else-if="props.row.id !== editid">
              <q-td key="staff_type" :props="props">{{ props.row.staff_type }}</q-td>
            </template>
            <q-td key="create_time" :props="props">{{ props.row.create_time }}</q-td>
            <q-td key="update_time" :props="props">{{ props.row.update_time }}</q-td>
            <template v-if="!editMode">
              <q-td key="action" :props="props" style="width: 200px">
                <q-btn
                  v-if="canManageRow(props.row)"
                  dense
                  unelevated
                  :color="props.row.is_lock ? 'negative' : 'grey-7'"
                  :text-color="props.row.is_lock ? 'white' : 'white'"
                  :icon="props.row.is_lock ? 'lock' : 'lock_open'"
                  :label="props.row.is_lock ? '解锁' : '锁定'"
                  class="q-ma-xs"
                  @click="toggleLock(props.row)"
                >
                  <q-tooltip>{{ props.row.is_lock ? '点击解锁，恢复登录' : '点击锁定，禁止登录' }}</q-tooltip>
                </q-btn>
                <q-btn
                  v-if="canManageRow(props.row)"
                  round
                  flat
                  push
                  color="primary"
                  icon="edit"
                  @click="editData(props.row)"
                >
                  <q-tooltip>{{ $t('edit') }}</q-tooltip>
                </q-btn>
                <q-btn
                  v-if="canManageRow(props.row)"
                  round
                  flat
                  push
                  color="negative"
                  icon="delete"
                  @click="deleteData(props.row.id)"
                >
                  <q-tooltip>{{ $t('delete') }}</q-tooltip>
                </q-btn>
              </q-td>
            </template>
            <template v-else-if="editMode">
              <template v-if="props.row.id === editid">
                <q-td key="action" :props="props" style="width: 150px">
                  <q-btn round flat push color="secondary" icon="check" @click="editDataSubmit()">
                    <q-tooltip content-class="bg-amber text-black shadow-4" :offset="[10, 10]" content-style="font-size: 12px">{{ $t('confirmedit') }}</q-tooltip>
                  </q-btn>
                  <q-btn round flat push color="red" icon="close" @click="editDataCancel()">
                    <q-tooltip content-class="bg-amber text-black shadow-4" :offset="[10, 10]" content-style="font-size: 12px">{{ $t('canceledit') }}</q-tooltip>
                  </q-btn>
                </q-td>
              </template>
              <template v-else-if="props.row.id !== editid"></template>
            </template>
          </q-tr>
        </template>
      </q-table>
    </transition>
<template>
        <div v-show="max !== 0" class="q-pa-lg flex flex-center">
           <div>{{ total }} </div>
          <q-pagination
            v-model="current"
            color="black"
            :max="max"
            :max-pages="6"
            boundary-links
            @click="getList()"
          />
          <div>
            <input
              v-model="paginationIpt"
              @blur="changePageEnter"
              @keyup.enter="changePageEnter"
              style="width: 60px; text-align: center"
            />
          </div>
        </div>
        <div v-show="max === 0" class="q-pa-lg flex flex-center">
          <q-btn flat push color="dark" :label="$t('no_data')"></q-btn>
        </div>
    </template>
    <q-dialog v-model="newForm">
      <q-card class="shadow-24">
        <q-bar class="bg-light-blue-10 text-white rounded-borders" style="height: 50px">
          <div>{{ $t('newtip') }}</div>
          <q-space />
          <q-btn dense flat icon="close" v-close-popup>
            <q-tooltip content-class="bg-amber text-black shadow-4">{{ $t('index.close') }}</q-tooltip>
          </q-btn>
        </q-bar>
        <q-card-section style="max-height: 325px; width: 400px" class="scroll form-stack">
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            v-model.trim="newFormData.staff_name"
            :label="$t('staff.view_staff.staff_name')"
            :hint="$t('staff.view_staff.staff_name_hint')"
            autofocus
            :rules="[val => (val && val.length > 0) || error1]"
            @keyup.enter="newDataSubmit()"
          />
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            v-model.trim="newFormData.real_name"
            :label="$t('staff.view_staff.real_name')"
            :rules="[val => (val && val.length > 0) || error3]"
            @keyup.enter="newDataSubmit()"
          />
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            type="email"
            v-model.trim="newFormData.email"
            :label="$t('labborrow.email')"
            :hint="$t('labborrow.email_hint')"
            :rules="[val => (val && val.length > 0) || '请输入邮箱']"
            @keyup.enter="newDataSubmit()"
          />
          <q-select
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            v-model="newFormData.staff_type"
            :options="staff_type_list"
            emit-value
            map-options
            transition-show="scale"
            transition-hide="scale"
            :label="$t('staff.view_staff.staff_type')"
            :rules="[val => (val && val.length > 0) || error2]"
            @keyup.enter="newDataSubmit()"
          />
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            v-model="newFormData.password"
            :label="$t('index.password')"
            hint="登录密码（必填）"
            type="password"
            :rules="[val => (val && val.length > 0) || '请输入登录密码']"
            @keyup.enter="newDataSubmit()"
          />
        </q-card-section>
        <div style="float: right; padding: 15px 15px 15px 0">
          <q-btn color="white" text-color="black" style="margin-right: 25px" @click="newDataCancel()">{{ $t('cancel') }}</q-btn>
          <q-btn color="primary" @click="newDataSubmit()">{{ $t('submit') }}</q-btn>
        </div>
      </q-card>
    </q-dialog>
    <q-dialog v-model="deleteForm">
      <q-card class="shadow-24">
        <q-bar class="bg-light-blue-10 text-white rounded-borders" style="height: 50px">
          <div>{{ $t('delete') }}</div>
          <q-space />
          <q-btn dense flat icon="close" v-close-popup>
            <q-tooltip content-class="bg-amber text-black shadow-4">{{ $t('index.close') }}</q-tooltip>
          </q-btn>
        </q-bar>
        <q-card-section style="max-height: 325px; width: 400px" class="scroll">{{ $t('deletetip') }}</q-card-section>
        <div style="float: right; padding: 15px 15px 15px 0">
          <q-btn color="white" text-color="black" style="margin-right: 25px" @click="deleteDataCancel()">{{ $t('cancel') }}</q-btn>
          <q-btn color="primary" @click="deleteDataSubmit()">{{ $t('submit') }}</q-btn>
        </div>
      </q-card>
    </q-dialog>
  </div>
</template>
<router-view />

<script>
import { getauth, postauth, putauth, deleteauth, getfile } from 'boot/axios_request'
import { date, exportFile, LocalStorage } from 'quasar'

const ROLE_LABEL = {
  Master: 'system',
  Admin: '管理员',
  Sales: '销售',
  Technical: '技术',
  system: 'system',
  总管: 'system'
}
const LABEL_ROLE = {
  总管: 'Master',
  system: 'Master',
  管理员: 'Admin',
  销售: 'Sales',
  技术: 'Technical'
}
const ROLE_RANK = {
  Master: 3,
  Admin: 2,
  Sales: 1,
  Technical: 1,
  总管: 3,
  system: 3,
  管理员: 2,
  销售: 1,
  技术: 1
}

export default {
  name: 'Pagestafflist',
  data () {
    return {
      openid: '',
      login_name: '',
      authin: '0',
      pathname: 'staff/',
      pathname_previous: '',
      pathname_next: '',
      separator: 'cell',
      loading: false,
      height: '',
      table_list: [],
      staff_type_list: [],
      columns: [
        { name: 'staff_name', required: true, label: this.$t('staff.view_staff.staff_name'), align: 'left', field: 'staff_name' },
        { name: 'real_name', label: this.$t('staff.view_staff.real_name'), align: 'left', field: 'real_name' },
        { name: 'staff_type', label: this.$t('staff.view_staff.staff_type'), field: 'staff_type', align: 'center' },
        { name: 'create_time', label: this.$t('createtime'), field: 'create_time', align: 'center' },
        { name: 'update_time', label: this.$t('updatetime'), field: 'update_time', align: 'center' },
        { name: 'action', label: this.$t('action'), align: 'right' }
      ],
      pagination: {
        page: 1,
        rowsPerPage: '30'
      },
      newForm: false,
      newFormData: {
        staff_name: '',
        real_name: '',
        email: '',
        staff_type: '',
        password: ''
      },
      editid: 0,
      editFormData: {},
      editMode: false,
      deleteForm: false,
      deleteid: 0,
      filter: '',
      error1: this.$t('staff.view_staff.error1'),
      error2: this.$t('staff.view_staff.error2'),
      error3: this.$t('staff.view_staff.error3'),
      current: 1,
      max: 0,
      total: 0,
      paginationIpt: 1
    }
  },
  methods: {
    localizeRows (rows) {
      ;(rows || []).forEach(item => {
        item._staff_type_code = LABEL_ROLE[item.staff_type] || item.staff_type
        item.staff_type = ROLE_LABEL[item.staff_type] || item.staff_type
      })
    },
    toRoleCode (val) {
      return LABEL_ROLE[val] || val
    },
    myRank () {
      const t = LocalStorage.getItem('staff_type') || ''
      return ROLE_RANK[t] || 0
    },
    myStaffId () {
      return Number(LocalStorage.getItem('login_id') || 0)
    },
    canManageRow (row) {
      if (!row) return false
      if (Number(row.id) === this.myStaffId()) return false
      const code = row._staff_type_code || this.toRoleCode(row.staff_type)
      const target = ROLE_RANK[code] || 0
      return this.myRank() > target
    },
    loadStaffTypes () {
      var _this = this
      getauth('staff/type/').then(res => {
        _this.staff_type_list = (res.results || []).map(i => ({
          label: i.staff_type_label || ROLE_LABEL[i.staff_type] || i.staff_type,
          value: i.staff_type
        }))
      }).catch(() => {
        const t = LocalStorage.getItem('staff_type')
        if (t === 'Master' || t === '总管' || t === 'system') {
          _this.staff_type_list = [
            { label: '管理员', value: 'Admin' },
            { label: '销售', value: 'Sales' },
            { label: '技术', value: 'Technical' }
          ]
        } else {
          _this.staff_type_list = [
            { label: '销售', value: 'Sales' },
            { label: '技术', value: 'Technical' }
          ]
        }
      })
    },
    getList () {
      var _this = this
      getauth(_this.pathname + '?page=' + '' + _this.current, {})
        .then(res => {
          _this.table_list = res.results
          _this.total = res.count
          if (res.count === 0) {
            _this.max = 0
          } else {
            if (Math.ceil(res.count / 30) === 1) {
              _this.max = 0
            } else {
              _this.max = Math.ceil(res.count / 30)
            }
          }
          _this.localizeRows(_this.table_list)
          _this.pathname_previous = res.previous
          _this.pathname_next = res.next
        })
        .catch(err => {
          _this.$q.notify({
            message: err.detail,
            icon: 'close',
            color: 'negative'
          })
        })
    },
    changePageEnter (e) {
      if (Number(this.paginationIpt) < 1) {
        this.current = 1
        this.paginationIpt = 1
      } else if (Number(this.paginationIpt) > this.max) {
        this.current = this.max
        this.paginationIpt = this.max
      } else {
        this.current = Number(this.paginationIpt)
      }
      this.getList()
    },
    getSearchList () {
      var _this = this
      _this.filter = _this.filter.replace(/\s+/g, '')
      _this.current = 1
      _this.paginationIpt = 1
      getauth(_this.pathname + '?staff_name__icontains=' + _this.filter + '&page=' + '' + _this.current, {})
        .then(res => {
          _this.table_list = res.results
          _this.total = res.count
          if (res.count === 0) {
            _this.max = 0
          } else {
            if (Math.ceil(res.count / 30) === 1) {
              _this.max = 0
            } else {
              _this.max = Math.ceil(res.count / 30)
            }
          }
          _this.localizeRows(_this.table_list)
          _this.pathname_previous = res.previous
          _this.pathname_next = res.next
        })
        .catch(err => {
          _this.$q.notify({
            message: err.detail,
            icon: 'close',
            color: 'negative'
          })
        })
    },
    getListPrevious () {
      var _this = this
      getauth(_this.pathname_previous, {})
        .then(res => {
          _this.table_list = res.results
          _this.localizeRows(_this.table_list)
          _this.pathname_previous = res.previous
          _this.pathname_next = res.next
        })
        .catch(err => {
          _this.$q.notify({
            message: err.detail,
            icon: 'close',
            color: 'negative'
          })
        })
    },
    getListNext () {
      var _this = this
      getauth(_this.pathname_next, {})
        .then(res => {
          _this.table_list = res.results
          _this.localizeRows(_this.table_list)
          _this.pathname_previous = res.previous
          _this.pathname_next = res.next
        })
        .catch(err => {
          _this.$q.notify({
            message: err.detail,
            icon: 'close',
            color: 'negative'
          })
        })
    },
    reFresh () {
      var _this = this
      _this.getList()
    },
    toggleLock (val) {
      if (!this.canManageRow(val)) {
        this.$q.notify({ message: '只能锁定/解锁下级账号', color: 'warning' })
        return
      }
      const nextLock = !val.is_lock
      putauth(this.pathname + val.id + '/', {
        is_lock: nextLock,
        staff_name: val.staff_name,
        staff_type: this.toRoleCode(val.staff_type)
      }).then(() => {
        this.getList()
        this.$q.notify({
          message: nextLock ? '已锁定，该账号无法登录' : '已解锁，该账号可重新登录',
          icon: 'check',
          color: 'positive'
        })
      }).catch(err => {
        this.$q.notify({
          message: err.detail,
          icon: 'close',
          color: 'negative'
        })
      })
    },
    newDataSubmit () {
      var _this = this
      var staffs = []
      _this.newFormData.is_lock = false
      _this.table_list.forEach(i => {
        staffs.push(i.staff_name)
      })
      if (!_this.newFormData.password) {
        _this.$q.notify({ message: '请输入登录密码', icon: 'close', color: 'negative' })
        return
      }
      if (!_this.newFormData.email) {
        _this.$q.notify({ message: '请输入邮箱', icon: 'close', color: 'negative' })
        return
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(_this.newFormData.email)) {
        _this.$q.notify({ message: _this.$t('labborrow.email_hint'), icon: 'close', color: 'negative' })
        return
      }
      if (staffs.indexOf(_this.newFormData.staff_name) === -1 && _this.newFormData.staff_name.length !== 0 && _this.newFormData.real_name && _this.newFormData.staff_type) {
        _this.newFormData.staff_type = _this.toRoleCode(_this.newFormData.staff_type)
        postauth(_this.pathname, _this.newFormData)
          .then(res => {
            _this.getList()
            _this.newDataCancel()
            _this.$q.notify({
              message: '创建成功，已写入数据库，可立即用密码登录',
              icon: 'check',
              color: 'green'
            })
          })
          .catch(err => {
            _this.$q.notify({
              message: err.detail,
              icon: 'close',
              color: 'negative'
            })
          })
      } else if (staffs.indexOf(_this.newFormData.staff_name) !== -1) {
        _this.$q.notify({
          message: _this.$t('notice.userererror'),
          icon: 'close',
          color: 'negative'
        })
      } else if (_this.newFormData.staff_name.length === 0) {
        _this.$q.notify({
          message: _this.$t('staff.view_staff.error1'),
          icon: 'close',
          color: 'negative'
        })
      } else if (!_this.newFormData.real_name) {
        _this.$q.notify({
          message: _this.$t('staff.view_staff.error3'),
          icon: 'close',
          color: 'negative'
        })
      } else if (!_this.newFormData.staff_type) {
        _this.$q.notify({
          message: _this.$t('staff.view_staff.error2'),
          icon: 'close',
          color: 'negative'
        })
      }
    },
    newDataCancel () {
      var _this = this
      _this.newForm = false
      _this.newFormData = {
        staff_name: '',
        real_name: '',
        email: '',
        staff_type: '',
        password: ''
      }
    },
    editData (e) {
      var _this = this
      _this.editMode = true
      _this.editid = e.id
      _this.editFormData = {
        staff_name: e.staff_name,
        real_name: e.real_name || '',
        staff_type: _this.toRoleCode(e.staff_type)
      }
    },
    editDataSubmit () {
      var _this = this
      _this.editFormData.staff_type = _this.toRoleCode(_this.editFormData.staff_type)
      putauth(_this.pathname + _this.editid + '/', _this.editFormData)
        .then(res => {
          _this.editDataCancel()
          _this.getList()
          _this.$q.notify({
            message: this.$t('updated'),
            icon: 'check',
            color: 'green'
          })
        })
        .catch(err => {
          _this.$q.notify({
            message: err.detail,
            icon: 'close',
            color: 'negative'
          })
        })
    },
    editDataCancel () {
      var _this = this
      _this.editMode = false
      _this.editid = 0
      _this.editFormData = {
        staff_name: '',
        staff_type: ''
      }
    },
    deleteData (e) {
      var _this = this
      _this.deleteForm = true
      _this.deleteid = e
    },
    deleteDataSubmit () {
      var _this = this
      deleteauth(_this.pathname + _this.deleteid + '/')
        .then(res => {
          _this.deleteDataCancel()
          _this.getList()
          _this.$q.notify({
            message: '已删除并禁用登录（已同步数据库）',
            icon: 'check',
            color: 'green'
          })
        })
        .catch(err => {
          _this.$q.notify({
            message: err.detail,
            icon: 'close',
            color: 'negative'
          })
        })
    },
    deleteDataCancel () {
      var _this = this
      _this.deleteForm = false
      _this.deleteid = 0
    },
    downloadData () {
      var _this = this
      if (LocalStorage.has('auth')) {
        getfile(_this.pathname + 'file/?lang=' + LocalStorage.getItem('lang')).then(res => {
          var timeStamp = Date.now()
          var formattedString = date.formatDate(timeStamp, 'YYYYMMDDHHmmssSSS')
          const status = exportFile(_this.pathname + formattedString + '.csv', '\uFEFF' + res.data, 'text/csv')
          if (status !== true) {
            this.$q.notify({
              message: this.$t('download_blocked'),
              color: 'negative',
              icon: 'warning'
            })
          }
        })
      } else {
        _this.$q.notify({
          message: _this.$t('notice.loginerror'),
          color: 'negative',
          icon: 'warning'
        })
      }
    }
  },
  created () {
    var _this = this
    if (LocalStorage.has('openid')) {
      _this.openid = LocalStorage.getItem('openid')
    } else {
      _this.openid = ''
      LocalStorage.set('openid', '')
    }
    if (LocalStorage.has('login_name')) {
      _this.login_name = LocalStorage.getItem('login_name')
    } else {
      _this.login_name = ''
      LocalStorage.set('login_name', '')
    }
    if (LocalStorage.has('auth')) {
      _this.authin = '1'
      _this.getList()
    } else {
      _this.authin = '0'
    }
  },
  mounted () {
    var _this = this
    if (_this.$q.platform.is.electron) {
      _this.height = String(_this.$q.screen.height - 290) + 'px'
    } else {
      _this.height = _this.$q.screen.height - 290 + '' + 'px'
    }
    _this.loadStaffTypes()
  },
  updated () {
  },
  destroyed () {
  }
}
</script>

