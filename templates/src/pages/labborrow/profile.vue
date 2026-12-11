<template>
  <div class="q-pa-md" style="max-width: 640px">
    <q-card flat bordered class="shadow-24">
      <q-card-section>
        <div class="text-h6">{{ $t('labborrow.profile') }}</div>
      </q-card-section>
      <q-card-section v-if="profile">
        <q-list bordered class="rounded-borders">
          <q-item>
            <q-item-section>
              <q-item-label overline>{{ $t('labborrow.current_user') }}</q-item-label>
              <q-item-label>{{ profile.name || '-' }}</q-item-label>
            </q-item-section>
          </q-item>
          <q-item>
            <q-item-section>
              <q-item-label overline>账号</q-item-label>
              <q-item-label>{{ accountName || '-' }}</q-item-label>
            </q-item-section>
          </q-item>
          <q-item>
            <q-item-section>
              <q-item-label overline>{{ $t('labborrow.email') }}</q-item-label>
              <q-item-label>{{ email || '-' }}</q-item-label>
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
              <q-item-label overline>{{ $t('labborrow.staff_id') }}</q-item-label>
              <q-item-label>{{ profile.staff_id }}</q-item-label>
            </q-item-section>
          </q-item>
          <q-item>
            <q-item-section>
              <q-item-label overline>{{ $t('labborrow.openid') }}</q-item-label>
              <q-item-label style="word-break: break-all">{{ profile.openid }}</q-item-label>
            </q-item-section>
          </q-item>
        </q-list>
      </q-card-section>
      <template v-if="isSystem">
        <q-separator />
        <q-card-section>
          <div class="text-subtitle1 q-mb-sm">{{ $t('labborrow.email_system') }}</div>
          <div class="text-caption text-grey q-mb-sm">{{ $t('labborrow.email_system_tip') }}</div>
          <q-list bordered dense>
            <q-item><q-item-section>{{ $t('labborrow.email_configured') }}</q-item-section><q-item-section side>{{ emailSettings.configured ? $t('labborrow.yes') : $t('labborrow.no') }}</q-item-section></q-item>
            <q-item><q-item-section>SMTP</q-item-section><q-item-section side>{{ emailSettings.email_host }}:{{ emailSettings.email_port }}</q-item-section></q-item>
            <q-item><q-item-section>{{ $t('labborrow.email_sender') }}</q-item-section><q-item-section side>{{ emailSettings.email_host_user || '-' }}</q-item-section></q-item>
            <q-item><q-item-section>{{ $t('labborrow.email_rule') }}</q-item-section><q-item-section side>{{ emailSettings.reminder_rule || '-' }}</q-item-section></q-item>
            <q-item><q-item-section>{{ $t('labborrow.email_command') }}</q-item-section><q-item-section side>{{ emailSettings.reminder_command || '-' }}</q-item-section></q-item>
          </q-list>
          <q-btn class="q-mt-md" color="secondary" :label="$t('labborrow.email_test')" :loading="testingMail" @click="testEmail" />
        </q-card-section>
      </template>
      <q-separator />
      <q-card-section>
        <div class="text-subtitle1 q-mb-sm">{{ $t('labborrow.myborrow') }}</div>
        <q-table class="align-fix-table" flat bordered row-key="id" :data="myBorrows" :columns="borrowColumns" :loading="loading" :pagination="{ rowsPerPage: 10 }" />
      </q-card-section>
      <q-card-actions>
        <q-btn flat icon="refresh" :label="$t('refresh')" @click="load" />
      </q-card-actions>
    </q-card>

    <q-dialog v-model="emailDlg">
      <q-card style="min-width: 360px">
        <q-card-section class="text-h6">修改邮箱</q-card-section>
        <q-card-section>
          <q-input dense outlined type="email" v-model="editEmail" :label="$t('labborrow.email')" :hint="$t('labborrow.email_hint')" />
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
          <q-input dense outlined type="password" v-model="password" :label="$t('labborrow.new_password')" />
          <q-input dense outlined type="password" v-model="password2" :label="$t('labborrow.confirm_password')" />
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
  name: 'LabProfile',
  data () {
    return {
      profile: null,
      myBorrows: [],
      email: '',
      accountName: '',
      editEmail: '',
      password: '',
      password2: '',
      emailDlg: false,
      passwordDlg: false,
      loading: false,
      saving: false,
      testingMail: false,
      emailSettings: {},
      testTo: '',
      borrowColumns: [
        { name: 'product_name', label: this.$t('labborrow.product_name'), field: 'product_name', align: 'left' },
        { name: 'serial_no', label: this.$t('labborrow.serial_no'), field: 'serial_no', align: 'left' },
        { name: 'status_label', label: this.$t('labborrow.status'), field: 'status_label', align: 'center' },
        { name: 'due_date', label: this.$t('labborrow.due_return_date'), field: 'due_date', align: 'center' }
      ]
    }
  },
  computed: {
    isSystem () {
      const t = LocalStorage.getItem('staff_type') || ''
      return t === 'Master' || t === '总管' || t === 'system'
    }
  },
  methods: {
    load () {
      this.loading = true
      getauth('labborrow/profile/').then(res => {
        this.profile = res
        this.myBorrows = res.my_borrows || []
        this.myBorrows.forEach(item => { item.status_label = this.statusLabel(item.status) })
        this.loading = false
      }).catch(() => {
        this.loading = false
      })
      getauth('staff/me/').then(res => {
        this.email = res.email || ''
        this.accountName = res.staff_name || ''
        if (res.real_name) LocalStorage.set('real_name', res.real_name)
      }).catch(() => {})
      if (this.isSystem) {
        getauth('labborrow/email_settings/').then(res => {
          this.emailSettings = res || {}
        }).catch(() => { this.emailSettings = {} })
      }
    },
    openEmailDlg () {
      this.editEmail = this.email || ''
      this.emailDlg = true
    },
    openPasswordDlg () {
      this.password = ''
      this.password2 = ''
      this.passwordDlg = true
    },
    saveEmail () {
      this.saving = true
      postauth('staff/me/update/', { email: this.editEmail }).then(res => {
        Notify.create({ message: res.detail || this.$t('labborrow.profile_updated'), color: 'positive' })
        this.emailDlg = false
        this.load()
      }).finally(() => { this.saving = false })
    },
    savePassword () {
      if (!this.password) {
        Notify.create({ message: this.$t('labborrow.new_password'), color: 'warning' })
        return
      }
      if (this.password !== this.password2) {
        Notify.create({ message: this.$t('labborrow.password_mismatch'), color: 'negative' })
        return
      }
      this.saving = true
      postauth('staff/me/update/', {
        password: this.password,
        password2: this.password2
      }).then(res => {
        Notify.create({ message: res.detail || this.$t('labborrow.profile_updated'), color: 'positive' })
        this.passwordDlg = false
        this.password = ''
        this.password2 = ''
      }).finally(() => { this.saving = false })
    },
    testEmail () {
      this.$q.dialog({
        title: this.$t('labborrow.email_test'),
        message: this.$t('labborrow.email_test_tip'),
        prompt: {
          model: this.testTo || '',
          type: 'email',
          label: this.$t('labborrow.email_test_to')
        },
        cancel: true
      }).onOk(to => {
        const target = String(to || '').trim()
        if (!target) {
          Notify.create({ message: this.$t('labborrow.email_test_to_required'), color: 'negative' })
          return
        }
        this.testTo = target
        this.testingMail = true
        postauth('labborrow/email_settings/', { to: target }).then(res => {
          Notify.create({ message: (res && res.detail) || this.$t('success'), color: 'positive' })
        }).finally(() => { this.testingMail = false })
      })
    },
    statusLabel (status) {
      if (status === 'in_stock') return this.$t('labborrow.status_in_stock')
      if (status === 'maintenance') return this.$t('labborrow.status_maintenance')
      if (status === 'pending_borrow') return this.$t('labborrow.status_pending_borrow')
      const key = 'labborrow.borrow_status_' + status
      const label = this.$t(key)
      return label === key ? (status || '-') : label
    }
  },
  mounted () {
    this.load()
  }
}
</script>
