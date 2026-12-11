<template>
  <div class="q-pa-md" style="max-width: 640px">
    <q-card flat bordered class="shadow-24">
      <q-card-section>
        <div class="text-h6">{{ $t('index.user_center') }}</div>
        <div class="text-caption text-grey">账号信息</div>
      </q-card-section>
      <q-card-section>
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
              <q-item-label overline>账号</q-item-label>
              <q-item-label>{{ hiklink || '-' }}</q-item-label>
            </q-item-section>
          </q-item>
          <q-item>
            <q-item-section>
              <q-item-label overline>邮箱</q-item-label>
              <q-item-label>{{ emailDisplay }}</q-item-label>
            </q-item-section>
            <q-item-section side>
              <q-btn dense flat color="primary" label="修改" @click="openEmailDlg" />
            </q-item-section>
          </q-item>
          <q-item>
            <q-item-section>
              <q-item-label overline>密码</q-item-label>
              <q-item-label>••••••••</q-item-label>
            </q-item-section>
            <q-item-section side>
              <q-btn dense flat color="primary" label="修改" @click="openPasswordDlg" />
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
              <q-item-label overline>OPENID</q-item-label>
              <q-item-label style="word-break: break-all">{{ openid || '-' }}</q-item-label>
            </q-item-section>
          </q-item>
        </q-list>
      </q-card-section>
      <q-card-actions>
        <q-btn flat icon="refresh" :label="$t('refresh')" @click="load" />
      </q-card-actions>
    </q-card>

    <q-dialog v-model="emailDlg">
      <q-card style="min-width: 360px">
        <q-card-section class="text-h6">修改邮箱</q-card-section>
        <q-card-section>
          <q-input dense outlined type="email" label="邮箱" hint="请填写HikLink外部邮箱" v-model="editEmail" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('submit')" :loading="saving" @click="saveEmail" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="passwordDlg">
      <q-card style="min-width: 360px">
        <q-card-section class="text-h6">修改密码</q-card-section>
        <q-card-section class="q-gutter-sm">
          <q-input dense outlined type="password" label="新密码" v-model="newPassword" />
          <q-input dense outlined type="password" label="确认新密码" v-model="confirmPassword" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('submit')" :loading="saving" @click="savePassword" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </div>
</template>

<script>
import { getauth, postauth } from 'boot/axios_request'
import { LocalStorage, Notify } from 'quasar'

export default {
  name: 'UserCenter',
  data () {
    return {
      role: null,
      emailDlg: false,
      passwordDlg: false,
      editEmail: '',
      newPassword: '',
      confirmPassword: '',
      saving: false
    }
  },
  computed: {
    openid () {
      return LocalStorage.getItem('openid') || ''
    },
    hiklink () {
      return (this.role && this.role.staff_name) || LocalStorage.getItem('login_name') || ''
    },
    displayName () {
      return (this.role && this.role.real_name) || this.hiklink || '-'
    },
    roleLabel () {
      return (this.role && this.role.staff_type_label) || LocalStorage.getItem('staff_type_label') || ''
    },
    staffId () {
      return (this.role && this.role.id) || LocalStorage.getItem('login_id') || ''
    },
    emailDisplay () {
      return (this.role && this.role.email) || '-'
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
          if (res.real_name) LocalStorage.set('real_name', res.real_name)
          if (res.staff_name) LocalStorage.set('login_name', res.staff_name)
        }
      }).catch(() => { this.role = null })
    },
    openEmailDlg () {
      this.editEmail = this.emailDisplay === '-' ? '' : this.emailDisplay
      this.emailDlg = true
    },
    openPasswordDlg () {
      this.newPassword = ''
      this.confirmPassword = ''
      this.passwordDlg = true
    },
    saveEmail () {
      if (!this.editEmail) {
        Notify.create({ message: '请输入邮箱', color: 'warning' })
        return
      }
      this.saving = true
      postauth('staff/me/update/', { email: this.editEmail }).then(res => {
        Notify.create({ message: res.detail || '已保存', color: 'positive' })
        this.emailDlg = false
        this.load()
      }).finally(() => { this.saving = false })
    },
    savePassword () {
      if (!this.newPassword) {
        Notify.create({ message: '请输入新密码', color: 'warning' })
        return
      }
      if (this.newPassword !== this.confirmPassword) {
        Notify.create({ message: '两次密码不一致', color: 'warning' })
        return
      }
      this.saving = true
      postauth('staff/me/update/', {
        password: this.newPassword,
        password2: this.confirmPassword
      }).then(res => {
        Notify.create({ message: res.detail || '已保存', color: 'positive' })
        this.passwordDlg = false
        this.newPassword = ''
        this.confirmPassword = ''
      }).finally(() => { this.saving = false })
    }
  },
  mounted () {
    this.load()
  }
}
</script>
