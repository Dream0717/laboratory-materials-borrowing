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
                  <q-item-label overline>{{ $t('labborrow.email') }}</q-item-label>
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
        <div class="text-subtitle1 q-mb-sm">{{ $t('labborrow.account_settings') }}</div>
        <div class="row q-col-gutter-md">
          <div class="col-12 col-md-4">
            <q-input dense outlined type="email" v-model="email" :label="$t('labborrow.email')" :hint="$t('labborrow.email_hint')" />
          </div>
          <div class="col-12 col-md-4">
            <q-input dense outlined type="password" v-model="password" :label="$t('labborrow.new_password')" />
          </div>
          <div class="col-12 col-md-4" v-if="password">
            <q-input dense outlined type="password" v-model="password2" :label="$t('labborrow.confirm_password')" />
          </div>
        </div>
        <q-btn class="q-mt-md" color="primary" :label="$t('labborrow.save_profile')" :loading="saving" @click="saveProfile" />
      </q-card-section>
      <q-separator />
      <q-card-section>
        <div class="text-subtitle1 q-mb-sm">{{ $t('labborrow.material_info') }}</div>
        <q-table flat bordered row-key="id" :data="materials" :columns="materialColumns" :loading="loading" :pagination="{ rowsPerPage: 10 }" />
      </q-card-section>
      <q-card-section>
        <div class="text-subtitle1 q-mb-sm">{{ $t('labborrow.myborrow') }}</div>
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
        { name: 'product_type', label: this.$t('labborrow.product_type_short'), field: 'product_type', align: 'left' },
        { name: 'product_name', label: this.$t('labborrow.product_name'), field: 'product_name', align: 'left' },
        { name: 'serial_no', label: this.$t('labborrow.serial_no'), field: 'serial_no', align: 'left' },
        { name: 'status_label', label: this.$t('labborrow.status'), field: 'status_label', align: 'center' },
        { name: 'location', label: this.$t('labborrow.location'), field: 'location', align: 'left' }
      ],
      borrowColumns: [
        { name: 'product_name', label: this.$t('labborrow.product_name'), field: 'product_name', align: 'left' },
        { name: 'serial_no', label: this.$t('labborrow.serial_no'), field: 'serial_no', align: 'left' },
        { name: 'status_label', label: this.$t('labborrow.status'), field: 'status_label', align: 'center' },
        { name: 'due_date', label: this.$t('labborrow.due_return_date'), field: 'due_date', align: 'center' }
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
      if (status === 'in_stock') return this.$t('labborrow.status_in_stock')
      if (status === 'maintenance') return this.$t('labborrow.status_maintenance')
      if (status === 'pending_borrow') return this.$t('labborrow.status_pending_borrow')
      const key = 'labborrow.borrow_status_' + status
      const label = this.$t(key)
      return label === key ? (status || '-') : label
    },
    saveProfile () {
      if (this.password && this.password !== this.password2) {
        Notify.create({ message: this.$t('labborrow.password_mismatch'), color: 'negative' })
        return
      }
      this.saving = true
      postauth('staff/me/update/', {
        email: this.email,
        password: this.password,
        password2: this.password2
      }).then(res => {
        Notify.create({ message: res.detail || this.$t('labborrow.profile_updated'), color: 'positive' })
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

