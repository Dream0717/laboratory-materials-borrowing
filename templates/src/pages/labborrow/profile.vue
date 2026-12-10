<template>
  <div class="q-pa-md">
    <q-card flat bordered class="shadow-24">
      <q-card-section>
        <div class="text-h6">{{ $t('labborrow.profile') }}</div>
      </q-card-section>
      <q-card-section v-if="profile">
        <div class="row q-col-gutter-md">
          <div class="col-12 col-md-4">
            <q-list bordered>
              <q-item>
                <q-item-section>
                  <q-item-label overline>{{ $t('labborrow.current_user') }}</q-item-label>
                  <q-item-label>{{ profile.name || '-' }}</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section>
                  <q-item-label overline>OPENID</q-item-label>
                  <q-item-label style="word-break: break-all">{{ profile.openid }}</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section>
                  <q-item-label overline>Staff ID</q-item-label>
                  <q-item-label>{{ profile.staff_id }}</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section>
                  <q-item-label overline>邮箱</q-item-label>
                  <q-item-label>{{ profile.email || '-' }}</q-item-label>
                </q-item-section>
              </q-item>
            </q-list>
          </div>
          <div class="col-12 col-md-8">
            <div class="row q-col-gutter-md">
              <div class="col-6 col-sm-4" v-for="card in cards" :key="card.key">
                <q-card flat bordered>
                  <q-card-section>
                    <div class="text-caption text-grey">{{ card.label }}</div>
                    <div class="text-h5">{{ card.value }}</div>
                  </q-card-section>
                </q-card>
              </div>
            </div>
          </div>
        </div>
      </q-card-section>
      <q-separator />
      <q-card-section>
        <div class="text-subtitle1 q-mb-sm">账号设置</div>
        <div class="row q-col-gutter-md">
          <div class="col-12 col-md-4">
            <q-input dense outlined type="email" v-model="email" label="邮箱" hint="请填写HikLink外部邮箱" />
          </div>
          <div class="col-12 col-md-4">
            <q-input dense outlined type="password" v-model="password" label="新密码（留空表示不修改）" />
          </div>
          <div class="col-12 col-md-4" v-if="password">
            <q-input dense outlined type="password" v-model="password2" label="确认新密码" />
          </div>
        </div>
        <q-btn class="q-mt-md" color="primary" label="保存个人资料" :loading="saving" @click="saveProfile" />
      </q-card-section>
      <q-separator />
      <q-card-section>
        <div class="text-subtitle1 q-mb-sm">物料信息</div>
        <q-table flat bordered row-key="id" :data="materials" :columns="materialColumns" :loading="loading" :pagination="{ rowsPerPage: 10 }" />
      </q-card-section>
      <q-card-section>
        <div class="text-subtitle1 q-mb-sm">我的借用</div>
        <q-table flat bordered row-key="id" :data="myBorrows" :columns="borrowColumns" :loading="loading" :pagination="{ rowsPerPage: 10 }" />
      </q-card-section>
      <q-card-actions>
        <q-btn flat icon="refresh" :label="$t('refresh')" @click="load" />
      </q-card-actions>
    </q-card>
  </div>
</template>

<script>
import { getauth, postauth } from 'boot/axios_request'
import { Notify } from 'quasar'

export default {
  name: 'LabProfile',
  data () {
    return {
      profile: null,
      materials: [],
      myBorrows: [],
      email: '',
      password: '',
      password2: '',
      loading: false,
      saving: false,
      materialColumns: [
        { name: 'product_type', label: '类型', field: 'product_type', align: 'left' },
        { name: 'product_name', label: '物料名称', field: 'product_name', align: 'left' },
        { name: 'serial_no', label: '序列号', field: 'serial_no', align: 'left' },
        { name: 'status_label', label: '状态', field: 'status_label', align: 'center' },
        { name: 'location', label: '存放位置', field: 'location', align: 'left' }
      ],
      borrowColumns: [
        { name: 'product_name', label: '物料名称', field: 'product_name', align: 'left' },
        { name: 'serial_no', label: '序列号', field: 'serial_no', align: 'left' },
        { name: 'status_label', label: '状态', field: 'status_label', align: 'center' },
        { name: 'due_date', label: '应还日期', field: 'due_date', align: 'center' }
      ]
    }
  },
  computed: {
    cards () {
      if (!this.profile || !this.profile.stats) return []
      const s = this.profile.stats
      return [
        { key: 'material_total', label: this.$t('labborrow.stat_material'), value: s.material_total },
        { key: 'in_stock', label: this.$t('labborrow.stat_in_stock'), value: s.in_stock },
        { key: 'borrowed', label: this.$t('labborrow.stat_borrowed'), value: s.borrowed },
        { key: 'my_borrowed', label: this.$t('labborrow.stat_my_borrowed'), value: s.my_borrowed },
        { key: 'pending_approve', label: this.$t('labborrow.stat_pending'), value: s.pending_approve },
        { key: 'overdue', label: this.$t('labborrow.stat_overdue'), value: s.overdue }
      ]
    }
  },
  methods: {
    load () {
      this.loading = true
      getauth('labborrow/profile/').then(res => {
        this.profile = res
        this.materials = res.materials || []
        this.myBorrows = res.my_borrows || []
        this.materials.forEach(item => { item.status_label = this.statusLabel(item.status) })
        this.myBorrows.forEach(item => { item.status_label = this.statusLabel(item.status) })
        this.loading = false
      }).catch(() => {
        this.loading = false
      })
      getauth('staff/me/').then(res => {
        this.email = res.email || ''
      }).catch(() => {})
    },
    statusLabel (status) {
      const labels = {
        in_stock: '在库',
        pending_borrow: '审批中',
        pending_deposit: '待提交押金',
        pending_approve: '待审批',
        borrowed: '借用中',
        pending_return: '待验收归还',
        returned: '已归还',
        rejected: '已驳回',
        cancelled: '已取消',
        maintenance: '维修中'
      }
      return labels[status] || status || '-'
    },
    saveProfile () {
      if (this.password && this.password !== this.password2) {
        Notify.create({ message: '两次密码不一致', color: 'negative' })
        return
      }
      this.saving = true
      postauth('staff/me/update/', {
        email: this.email,
        password: this.password,
        password2: this.password2
      }).then(res => {
        Notify.create({ message: res.detail || '个人资料已更新', color: 'positive' })
        this.password = ''
        this.password2 = ''
        this.load()
      }).catch(() => {
        this.saving = false
      }).finally(() => {
        this.saving = false
      })
    }
  },
  mounted () {
    this.load()
  }
}
</script>
