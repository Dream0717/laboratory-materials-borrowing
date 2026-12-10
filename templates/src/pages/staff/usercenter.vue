<template>
  <div class="q-pa-md" style="max-width: 960px">
    <q-card flat bordered class="shadow-24">
      <q-card-section>
        <div class="text-h6">{{ $t('index.user_center') }}</div>
        <div class="text-caption text-grey">账号信息与借用统计</div>
      </q-card-section>
      <q-card-section v-if="profile || role">
        <div class="row q-col-gutter-md">
          <div class="col-12 col-md-5">
            <q-list bordered class="rounded-borders">
              <q-item>
                <q-item-section>
                  <q-item-label overline>{{ $t('labborrow.current_user') }}</q-item-label>
                  <q-item-label>{{ displayName }}</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section>
                  <q-item-label overline>职位</q-item-label>
                  <q-item-label>{{ roleLabel || '-' }}</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section>
                  <q-item-label overline>HikLink</q-item-label>
                  <q-item-label>{{ hiklink || '-' }}</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section>
                  <q-item-label overline>Staff ID</q-item-label>
                  <q-item-label>{{ staffId || '-' }}</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section>
                  <q-item-label overline>邮箱</q-item-label>
                  <q-item-label>{{ role && role.email ? role.email : '-' }}</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section>
                  <q-item-label overline>OPENID</q-item-label>
                  <q-item-label style="word-break: break-all">{{ openid || '-' }}</q-item-label>
                </q-item-section>
              </q-item>
            </q-list>
          </div>
          <div class="col-12 col-md-7">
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
      <q-card-section>
        <div class="text-subtitle1 q-mb-sm">账户设置</div>
        <div class="row q-col-gutter-md">
          <div class="col-12 col-md-4"><q-input dense outlined type="email" label="邮箱" hint="请填写HikLink外部邮箱" v-model="editEmail" /></div>
          <div class="col-12 col-md-4"><q-input dense outlined type="password" label="新密码（留空表示不修改）" v-model="newPassword" /></div>
          <div class="col-12 col-md-4"><q-input dense outlined type="password" label="确认新密码" v-model="confirmPassword" /></div>
        </div>
        <q-btn class="q-mt-md" color="primary" label="保存账户设置" :loading="saving" @click="saveAccount" />
      </q-card-section>
      <q-card-actions>
        <q-btn flat icon="refresh" :label="$t('refresh')" @click="load" />
      </q-card-actions>
    </q-card>
  </div>
</template>

<script>
import { getauth, postauth } from 'boot/axios_request'
import { LocalStorage } from 'quasar'
import { Notify } from 'quasar'

export default {
  name: 'UserCenter',
  data () {
    return {
      profile: null,
      role: null,
      editEmail: '',
      newPassword: '',
      confirmPassword: '',
      saving: false
    }
  },
  computed: {
    openid () {
      return (this.profile && this.profile.openid) || LocalStorage.getItem('openid') || ''
    },
    hiklink () {
      return (this.role && this.role.staff_name) || LocalStorage.getItem('login_name') || ''
    },
    displayName () {
      return (this.role && this.role.real_name) || (this.profile && this.profile.name) || this.hiklink || '-'
    },
    roleLabel () {
      return (this.role && this.role.staff_type_label) || LocalStorage.getItem('staff_type_label') || ''
    },
    staffId () {
      return (this.role && this.role.id) || (this.profile && this.profile.staff_id) || LocalStorage.getItem('login_id') || ''
    },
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
      getauth('staff/me/').then(res => {
        this.role = res || null
        this.editEmail = (res && res.email) || ''
        if (res && res.staff_type) {
          LocalStorage.set('staff_type', res.staff_type)
          LocalStorage.set('staff_type_label', res.staff_type_label || '')
          if (res.id) LocalStorage.set('login_id', res.id)
        }
      }).catch(() => { this.role = null })
      getauth('labborrow/profile/').then(res => {
        this.profile = res
      }).catch(() => { this.profile = null })
    },
    saveAccount () {
      if (!this.editEmail) {
        Notify.create({ message: '请输入邮箱', color: 'warning' })
        return
      }
      if (this.newPassword && this.newPassword !== this.confirmPassword) {
        Notify.create({ message: '两次密码不一致', color: 'warning' })
        return
      }
      this.saving = true
      postauth('staff/me/update/', { email: this.editEmail, password: this.newPassword, password2: this.confirmPassword }).then(res => {
        Notify.create({ message: res.detail || '已保存', color: 'positive' })
        this.newPassword = ''
        this.confirmPassword = ''
        this.load()
      }).finally(() => { this.saving = false })
    }
  },
  mounted () {
    this.load()
  }
}
</script>

