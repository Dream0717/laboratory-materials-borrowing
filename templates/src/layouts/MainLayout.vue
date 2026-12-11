<template>
  <q-layout
    view="hHh LpR fFf"
    :style="{ height: $q.screen.height, width: $q.screen.width }"
  >
    <q-header reveal elevated class="bg-primary text-white">
      <q-toolbar class="main-headers text-white shadow-18 rounded-borders">
        <transition appear enter-active-class="animated zoomIn">
          <q-btn flat @click="drawerleft = !drawerleft" round dense icon="menu">
            <q-tooltip
              content-class="bg-amber text-black shadow-4"
              :offset="[15, 15]"
              content-style="font-size: 12px"
              >{{ $t("index.hide_menu") }}</q-tooltip
            >
          </q-btn>
        </transition>
        <transition appear enter-active-class="animated zoomIn">
          <div
            class="row items-center no-wrap q-ml-sm cursor-pointer"
            @click="$router.push({ name: 'web_index' })"
          >
            <img
              class="hik-logo-en"
              src="statics/brand/hikrobot-en.png"
              alt="HIKROBOT"
              style="height: 26px; width: auto; max-width: 140px; min-width: 0;"
            />
          </div>
        </transition>
        <q-space />
        <!-- 语言切换暂时隐藏，逻辑保留 -->
        <transition v-if="false" appear enter-active-class="animated zoomIn">
          <q-btn
            round
            dense
            flat
            color="white"
            icon="translate"
            style="margin: 0 10px 0 10px"
          >
            <q-tooltip
              content-class="bg-amber text-black shadow-4"
              :offset="[15, 15]"
              content-style="font-size: 12px"
              >{{ $t("index.translate") }}</q-tooltip
            >
            <q-menu>
              <q-list style="min-width: 100px">
                <q-item
                  clickable
                  v-close-popup
                  v-for="(language, index) in langOptions"
                  :key="index"
                  @click="langChange(language.value)"
                >
                  <q-item-section>{{ language.label }}</q-item-section>
                </q-item>
              </q-list>
            </q-menu>
          </q-btn>
        </transition>
        <q-separator vertical />
        <template v-if="authin === '1'">
          <transition appear enter-active-class="animated zoomIn">
            <q-btn-dropdown
              stretch
              flat
              color="white-8"
              icon="account_circle"
            >
              <div class="row no-wrap q-pa-md">
                <div class="column" style="width: 150px">
                  <div class="text-h6 q-mb-md">
                    {{ $t("index.user_center") }}
                  </div>
                  <q-btn
                    flat
                    rounded
                    class="full-width"
                    align="left"
                    :label="$t('index.user_center')"
                    :to="{ name: 'usercenter' }"
                    @click="linkChange('usercenter')"
                    v-close-popup
                  >
                    <q-tooltip
                      content-class="bg-amber text-black shadow-4"
                      :offset="[10, 10]"
                      content-style="font-size: 12px"
                      >{{ $t("index.user_center") }}</q-tooltip
                    >
                  </q-btn>
                  <q-btn
                    flat
                    rounded
                    class="full-width"
                    align="left"
                    :label="$t('index.view_my_openid')"
                    @click="authid = true"
                  >
                    <q-tooltip
                      content-class="bg-amber text-black shadow-4"
                      :offset="[10, 10]"
                      content-style="font-size: 12px"
                      >{{ $t("index.view_my_openid") }}</q-tooltip
                    >
                  </q-btn>
                </div>
                <q-separator vertical inset class="q-mx-lg" />
                <div class="column items-center">
                  <q-avatar size="72px"
                    ><q-img src="statics/staff/stafftype.png"></q-img
                  ></q-avatar>
                  <div class="text-subtitle1 q-mt-md q-mb-xs">
                    {{ login_name }}
                  </div>
                  <q-btn
                    color="primary"
                    :label="$t('index.logout')"
                    push
                    size="sm"
                    v-close-popup
                    icon="img:statics/icons/logout.png"
                    @click="Logout()"
                  >
                    <q-tooltip
                      content-class="bg-amber text-black shadow-4"
                      :offset="[10, 10]"
                      content-style="font-size: 12px"
                      >{{ $t("index.logout") }}</q-tooltip
                    >
                  </q-btn>
                </div>
              </div>
            </q-btn-dropdown>
          </transition>
        </template>
        <template v-if="authin === '0'">
          <transition appear enter-active-class="animated zoomIn">
            <q-btn
              :label="$t('index.login')"
              color="primary"
              @click="login = true"
              style="margin-left: 10px"
            >
              <q-tooltip
                content-class="bg-amber text-black shadow-4"
                :offset="[15, 15]"
                content-style="font-size: 12px"
                >{{ $t("index.login_tip") }}</q-tooltip
              >
            </q-btn>
          </transition>
          <transition appear enter-active-class="animated zoomIn">
            <q-btn
              :label="$t('index.register')"
              color="primary"
              @click="openRegister('user')"
              style="margin-left: 10px"
            >
              <q-tooltip
                content-class="bg-amber text-black shadow-4"
                :offset="[15, 15]"
                content-style="font-size: 12px"
                >{{ $t("index.register_tip") }}</q-tooltip
              >
            </q-btn>
          </transition>
        </template>
      </q-toolbar>
    </q-header>
    <q-drawer
      v-model="drawerleft"
      show-if-above
      :width="200"
      :breakpoint="500"
      bordered
      content-class="bg-grey-3 shadow-24"
    >
      <q-scroll-area class="fit" style="overflow-y: auto">
        <q-list>
          <q-item
            clickable
            :to="{ name: 'stocklist' }"
            @click="linkChange('stock')"
            v-ripple
            exact
            :active="link === 'stock' && link !== ''"
            :class="{ 'my-menu-link': link === 'stock' && link !== '' }"
          >
            <q-item-section avatar
              ><q-icon name="multiline_chart"
            /></q-item-section>
            <q-item-section>{{ stockMenuLabel }}</q-item-section>
            <q-item-section v-if="authin === '1' && notifyCounts.deposit_apply_pending > 0" side>
              <q-badge color="red">{{ notifyCounts.deposit_apply_pending }}</q-badge>
            </q-item-section>
          </q-item>
          <q-item
            v-if="authin === '1'"
            clickable
            :to="{ name: 'labmyborrow' }"
            @click="linkChange('labborrow')"
            v-ripple
            exact
            :active="link === 'labborrow' && link !== ''"
            :class="{ 'my-menu-link': link === 'labborrow' && link !== '' }"
          >
            <q-item-section avatar><q-icon name="science" /></q-item-section>
            <q-item-section>{{ $t("menuItem.labborrow") }}</q-item-section>
            <q-item-section v-if="labborrowBadge > 0" side>
              <q-badge color="red">{{ labborrowBadge }}</q-badge>
            </q-item-section>
          </q-item>
          <q-item
            v-if="authin === '1' && canSeeTodoMenu"
            clickable
            :to="{ name: 'todo' }"
            @click="linkChange('todo')"
            v-ripple
            exact
            :active="link === 'todo' && link !== ''"
            :class="{ 'my-menu-link': link === 'todo' && link !== '' }"
          >
            <q-item-section avatar><q-icon name="checklist" /></q-item-section>
            <q-item-section>{{ $t("menuItem.todo") }}</q-item-section>
            <q-item-section v-if="notifyCounts.todo_pending > 0" side>
              <q-badge color="red">{{ notifyCounts.todo_pending }}</q-badge>
            </q-item-section>
          </q-item>
          <q-item
            v-if="authin === '1' && canSeeSuggestionMenu"
            clickable
            :to="{ name: 'suggestion' }"
            @click="linkChange('suggestion')"
            v-ripple
            exact
            :active="link === 'suggestion' && link !== ''"
            :class="{ 'my-menu-link': link === 'suggestion' && link !== '' }"
          >
            <q-item-section avatar><q-icon name="lightbulb" /></q-item-section>
            <q-item-section>{{ $t("menuItem.suggestion") }}</q-item-section>
          </q-item>
          <q-separator v-if="authin === '1' && (canSeeStaffMenu || canSeeApplyMenu || canSeeOpLog)" />
          <q-item
            v-if="authin === '1' && canSeeStaffMenu"
            clickable
            :to="{ name: 'stafflist' }"
            @click="linkChange('staff')"
            v-ripple
            exact
            :active="link === 'staff' && link !== ''"
            :class="{ 'my-menu-link': link === 'staff' && link !== '' }"
          >
            <q-item-section avatar
              ><q-icon name="assignment_ind"
            /></q-item-section>
            <q-item-section>{{ $t("menuItem.staff") }}</q-item-section>
          </q-item>
          <q-item
            v-if="authin === '1' && canSeeApplyMenu"
            clickable
            :to="{ name: 'registerapprove' }"
            @click="linkChange('registerapprove')"
            v-ripple
            exact
            :active="link === 'registerapprove' && link !== ''"
            :class="{ 'my-menu-link': link === 'registerapprove' && link !== '' }"
          >
            <q-item-section avatar><q-icon name="how_to_reg" /></q-item-section>
            <q-item-section>{{ $t("menuItem.register_approve") }}</q-item-section>
            <q-item-section v-if="notifyCounts.register_pending > 0" side>
              <q-badge color="red">{{ notifyCounts.register_pending }}</q-badge>
            </q-item-section>
          </q-item>
          <q-item
            v-if="authin === '1' && canSeeOpLog"
            clickable
            :to="{ name: 'oplog' }"
            @click="linkChange('oplog')"
            v-ripple
            exact
            :active="link === 'oplog' && link !== ''"
            :class="{ 'my-menu-link': link === 'oplog' && link !== '' }"
          >
            <q-item-section avatar><q-icon name="history" /></q-item-section>
            <q-item-section>{{ $t("menuItem.oplog") }}</q-item-section>
          </q-item>
          <q-item
            v-if="authin === '1' && canSeeEmailSystem"
            clickable
            :to="{ name: 'emailsystem' }"
            @click="linkChange('emailsystem')"
            v-ripple
            exact
            :active="link === 'emailsystem' && link !== ''"
            :class="{ 'my-menu-link': link === 'emailsystem' && link !== '' }"
          >
            <q-item-section avatar><q-icon name="outgoing_mail" /></q-item-section>
            <q-item-section>{{ $t("menuItem.email_system") }}</q-item-section>
          </q-item>
        </q-list>
      </q-scroll-area>
    </q-drawer>
    <q-page-container
      class="main-page"
      :style="{
        height: container_height,
        width: $q.screen.width,
      }"
    >
      <router-view />
    </q-page-container>
    <q-dialog
      v-model="authid"
      transition-show="jump-down"
      transition-hide="jump-up"
    >
      <q-card style="min-width: 350px">
        <q-bar
          class="bg-light-blue-10 text-white rounded-borders"
          style="height: 50px"
        >
          <div>{{ $t("index.your_openid") }}</div>
          <q-space></q-space>
          <q-btn dense flat icon="close" v-close-popup>
            <q-tooltip
              content-class="bg-amber text-black shadow-4"
              :offset="[20, 20]"
              content-style="font-size: 12px"
              >{{ $t("index.close") }}</q-tooltip
            >
          </q-btn>
        </q-bar>
        <q-card-section class="q-pt-md"
          ><q-input
            dense
            outlined
            square
            label="Openid"
            v-model="openid"
            readonly
            disable
        /></q-card-section>
      </q-card>
    </q-dialog>
    <q-dialog
      v-model="login"
      transition-show="jump-down"
      transition-hide="jump-up"
    >
      <q-card style="min-width: 350px">
        <q-bar
          class="bg-light-blue-10 text-white rounded-borders"
          style="height: 50px"
        >
          <div>{{ $t("index.login") }}</div>
          <q-space />
          <q-btn dense flat icon="close" v-close-popup>
            <q-tooltip
              content-class="bg-amber text-black shadow-4"
              :offset="[20, 20]"
              content-style="font-size: 12px"
              >{{ $t("index.close") }}</q-tooltip
            >
          </q-btn>
        </q-bar>
        <q-card-section class="q-pt-md form-stack">
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            :label="$t('index.staff_name')"
            :hint="$t('index.staff_name_hint')"
            v-model="login_name"
            autofocus
            @keyup.enter="Login()"
          />
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            :label="$t('index.password')"
            :type="isPwd ? 'password' : 'text'"
            v-model="userlogin.password"
            @keyup.enter="Login()"
          >
            <template v-slot:append>
              <q-icon
                :name="isPwd ? 'visibility_off' : 'visibility'"
                class="cursor-pointer"
                @click="isPwd = !isPwd"
              />
            </template>
          </q-input>
        </q-card-section>
        <q-card-actions align="left" class="text-primary">
          <q-space />
          <q-btn
            color="primary"
            :label="$t('index.login')"
            style="font-size: 16px; margin: 0 8px; width: 100%"
            @click="Login()"
          />
          <div class="row q-mx-auto q-gutter-sm">
            <q-btn flat class="text-teal-4 q-mt-sm" @click="openRegister('user')">
              {{ $t("index.register_user") }}
            </q-btn>
            <q-btn flat class="text-teal-4 q-mt-sm" @click="openRegister('admin')">
              {{ $t("index.register_admin") }}
            </q-btn>
          </div>
        </q-card-actions>
      </q-card>
    </q-dialog>
    <q-dialog
      v-model="register"
      transition-show="jump-down"
      transition-hide="jump-up"
    >
      <q-card style="min-width: 350px">
        <q-bar
          class="bg-light-blue-10 text-white rounded-borders"
          style="height: 50px"
        >
          <div>{{ registerMode === 'admin' ? $t('index.register_admin') : $t('index.register_user') }}</div>
          <q-space></q-space>
          <q-btn dense flat icon="close" v-close-popup>
            <q-tooltip
              content-class="bg-amber text-black shadow-4"
              :offset="[20, 20]"
              content-style="font-size: 12px"
              >{{ $t("index.close") }}</q-tooltip
            >
          </q-btn>
        </q-bar>
        <q-card-section class="q-pt-md form-stack">
          <q-banner dense class="bg-grey-2">{{ $t('index.register_apply_tip') }}</q-banner>
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            :label="$t('index.staff_name')"
            :hint="$t('index.staff_name_hint')"
            v-model="registerform.name"
            autofocus
            @keyup.enter="Register()"
          />
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            :label="$t('index.real_name')"
            :hint="$t('index.real_name_hint')"
            v-model="registerform.real_name"
            @keyup.enter="Register()"
          />
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            type="email"
            :label="$t('labborrow.email')"
            :hint="$t('labborrow.email_hint')"
            v-model="registerform.email"
            @keyup.enter="Register()"
          />
          <q-select
            v-if="registerMode === 'user'"
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            v-model="registerform.staff_type"
            :options="userRoleOptions"
            emit-value
            map-options
            :label="$t('index.user_role')"
          />
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            :label="$t('index.password')"
            v-model="registerform.password1"
            :type="isPwd ? 'password' : 'text'"
            @keyup.enter="Register()"
          >
            <template v-slot:append>
              <q-icon
                :name="isPwd ? 'visibility_off' : 'visibility'"
                class="cursor-pointer"
                @click="isPwd = !isPwd"
              />
            </template>
          </q-input>
          <q-input
            dense
            outlined
            square
            stack-label
            hide-bottom-space
            :label="$t('index.confirm_password')"
            v-model="registerform.password2"
            :type="isPwd2 ? 'password' : 'text'"
            @keyup.enter="Register()"
          >
            <template v-slot:append>
              <q-icon
                :name="isPwd2 ? 'visibility_off' : 'visibility'"
                class="cursor-pointer"
                @click="isPwd2 = !isPwd2"
              />
            </template>
          </q-input>
        </q-card-section>
        <q-card-actions align="right" class="text-primary q-mx-sm"
          ><q-btn
            class="full-width"
            color="primary"
            :label="$t('index.submit_apply')"
            @click="Register()"
        /></q-card-actions>
        <q-card-actions align="center" style="margin-top: -8px">
          <q-btn
            class="text-teal-4"
            flat
            :label="$t('index.return_to_login')"
            @click="
              login = true;
              register = false;
            "
          ></q-btn>
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-layout>
</template>
<script>
import { get, getauth, post, baseurl } from 'boot/axios_request'
import { LocalStorage, SessionStorage, openURL } from 'quasar'
import Bus from 'boot/bus.js'

export default {
  data () {
    return {
      device: LocalStorage.getItem('device'),
      device_name: LocalStorage.getItem('device_name'),
      lang: this.$i18n.locale,
      container_height: this.$q.screen.height + '' + 'px',
      warehouse_name: '',
      warehouseOptions: [],
      langOptions: [
        { value: 'zh-hans', label: '中文简体' },
        { value: 'zh-hant', label: '中文繁體' },
        { value: 'en-US', label: 'English' }
      ],
      title: this.$t('index.webtitle'),
      userlogin: {
        password: ''
      },
      openid: '',
      isPwd: true,
      isPwd2: true,
      authin: '0',
      authid: false,
      left: false,
      drawerleft: false,
      tab: '',
      login: false,
      link: '',
      login_name: '',
      login_id: 0,
      check_code: '',
      register: false,
      registerMode: 'admin',
      registerform: {
        name: '',
        real_name: '',
        email: '',
        staff_type: 'Sales',
        password1: '',
        password2: ''
      },
      userRoleOptions: [
        { label: this.$t('index.role_sales'), value: 'Sales' },
        { label: this.$t('index.role_technical'), value: 'Technical' }
      ],
      needLogin: '',
      staffTypeCode: LocalStorage.getItem('staff_type') || '',
      notifyCounts: {
        pending_deposit: 0,
        pending_approve: 0,
        pending_return: 0,
        extend_pending: 0,
        todo_pending: 0,
        register_pending: 0,
        resale_pending: 0,
        deposit_apply_pending: 0
      },
      notifyTimer: null
    }
  },
  computed: {
    isManagerRole () {
      const t = this.staffTypeCode || LocalStorage.getItem('staff_type') || ''
      return this.authin === '1' && LocalStorage.getItem('auth') === '1' &&
        (t === 'Master' || t === 'Admin' || t === '总管' || t === '管理员' || t === 'system')
    },
    labborrowBadge () {
      // 未交押金角标只挂在「借用详情」页签，侧栏只统计审批类待办
      return (this.notifyCounts.pending_approve || 0) +
        (this.notifyCounts.pending_return || 0) +
        (this.notifyCounts.extend_pending || 0) +
        (this.notifyCounts.resale_pending || 0)
    },
    canSeeApplyMenu () {
      return this.isManagerRole
    },
    canSeeStaffMenu () {
      return this.isManagerRole
    },
    canSeeStockManage () {
      // 未登录/已登录均展示同一库存页；管理操作在库存页内按角色限制
      return true
    },
    stockMenuLabel () {
      if (this.authin !== '1') return this.$t('menuItem.stock_query')
      return this.isManagerRole
        ? this.$t('menuItem.stock')
        : this.$t('menuItem.stock_query')
    },
    canSeeTodoMenu () {
      return this.isManagerRole
    },
    canSeeSuggestionMenu () {
      return this.authin === '1' && !this.isManagerRole
    },
    canSeeOpLog () {
      return this.isManagerRole
    },
    canSeeEmailSystem () {
      const t = this.staffTypeCode || LocalStorage.getItem('staff_type') || ''
      return this.authin === '1' && (t === 'Master' || t === '总管' || t === 'system')
    },
    canSeeWmsOps () {
      return false
    }
  },
  methods: {
    openRegister (mode) {
      this.registerMode = mode || 'admin'
      this.registerform = {
        name: '',
        real_name: '',
        email: '',
        staff_type: 'Sales',
        password1: '',
        password2: ''
      }
      this.login = false
      this.register = true
    },
    ensureTenantOpenid () {
      var _this = this
      get('staff/public/tenant/').then(res => {
        if (res && res.openid) {
          _this.openid = res.openid
          LocalStorage.set('openid', res.openid)
        }
      }).catch(() => {})
    },
    linkChange (e) {
      var _this = this
      localStorage.removeItem('menulink')
      localStorage.setItem('menulink', e)
      _this.link = e
    },
    clearAuthenticationStorage () {
      const keys = ['auth', 'session', 'openid', 'login_name', 'login_id', 'login_mode', 'staff_type', 'staff_type_label', 'real_name']
      keys.forEach(key => LocalStorage.remove(key))
      SessionStorage.remove('axios_check')
      this.staffTypeCode = ''
      this.authin = '0'
      this.login_name = ''
      this.login_id = 0
      this.openid = ''
    },
    drawerClick (e) {
      var _this = this
      if (_this.miniState) {
        _this.miniState = false
        e.stopPropagation()
      }
    },
    brownlink (e) {
      openURL(e)
    },
    apiLink () {
      openURL(baseurl + '/api/docs/')
    },
    Login () {
      var _this = this
      if (!_this.login_name) {
        _this.$q.notify({
          message: this.$t('notice.mobile_userlogin.notice3'),
          color: 'negative',
          icon: 'close'
        })
        return
      }
      if (!_this.userlogin.password) {
        _this.$q.notify({
          message: this.$t('notice.mobile_userlogin.notice2'),
          icon: 'close',
          color: 'negative'
        })
        return
      }
      SessionStorage.set('axios_check', 'false')
      post('login/', {
        name: _this.login_name,
        password: _this.userlogin.password
      }).then((res) => {
        if (res.code === '200') {
          _this.authin = '1'
          _this.login = false
          _this.openid = res.data.openid
          _this.login_name = res.data.name
          _this.login_id = res.data.user_id
          _this.staffTypeCode = res.data.staff_type || ''
          const loginMode = res.data.login_mode || (res.data.is_manager ? 'admin' : 'user')
          LocalStorage.set('auth', '1')
          LocalStorage.set('openid', res.data.openid)
          LocalStorage.set('login_name', _this.login_name)
          LocalStorage.set('login_id', _this.login_id)
          LocalStorage.set('login_mode', loginMode)
          LocalStorage.set('staff_type', res.data.staff_type || '')
          if (res.data.staff_type_label) LocalStorage.set('staff_type_label', res.data.staff_type_label)
          if (res.data.real_name) LocalStorage.set('real_name', res.data.real_name)
          else LocalStorage.set('real_name', '')
          if (res.data.session) LocalStorage.set('session', res.data.session)
          _this.userlogin.password = ''
          _this.$q.notify({
            message: '登录成功',
            icon: 'check',
            color: 'green'
          })
          localStorage.removeItem('menulink')
          _this.link = 'stock'
          _this.$router.push({ name: 'stocklist' })
          window.setTimeout(() => {
            location.reload()
          }, 1)
        } else {
          _this.$q.notify({
            message: res.msg || '登录失败',
            icon: 'close',
            color: 'negative'
          })
        }
      }).catch((err) => {
        _this.$q.notify({
          message: (err && (err.detail || err.msg)) || '登录失败',
          icon: 'close',
          color: 'negative'
        })
      })
    },
    Logout () {
      var _this = this
      _this.clearAuthenticationStorage()
      _this.$q.notify({
        message: '退出成功',
        icon: 'check',
        color: 'negative'
      })
      // _this.staffType();
      localStorage.removeItem('menulink')
      _this.link = ''
      _this.link = 'stock'
      _this.$router.push({ name: 'stocklist' })
      window.setTimeout(() => {
        location.reload()
      }, 1)
    },
    Register () {
      var _this = this
      if (!_this.registerform.name) {
        _this.$q.notify({ message: _this.$t('index.staff_name_hint'), color: 'negative', icon: 'close' })
        return
      }
      if (!_this.registerform.real_name) {
        _this.$q.notify({ message: _this.$t('index.real_name_hint'), color: 'negative', icon: 'close' })
        return
      }
      if (!_this.registerform.email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(_this.registerform.email)) {
        _this.$q.notify({ message: _this.$t('labborrow.email_hint'), color: 'negative', icon: 'close' })
        return
      }
      if (_this.registerMode === 'user' && !_this.registerform.staff_type) {
        _this.$q.notify({ message: _this.$t('index.user_role_required'), color: 'negative', icon: 'close' })
        return
      }
      if (!_this.registerform.password1 || _this.registerform.password1 !== _this.registerform.password2) {
        _this.$q.notify({ message: '两次密码不一致或密码为空', color: 'negative', icon: 'close' })
        return
      }
      SessionStorage.set('axios_check', 'false')
      var payload = {
        apply_type: _this.registerMode === 'admin' ? 'admin' : 'user',
        name: _this.registerform.name,
        real_name: _this.registerform.real_name,
        email: _this.registerform.email,
        staff_type: _this.registerMode === 'admin' ? 'Admin' : _this.registerform.staff_type,
        password1: _this.registerform.password1,
        password2: _this.registerform.password2
      }
      post('staff/apply/', payload)
        .then((res) => {
          _this.register = false
          _this.login = true
          _this.registerform = {
            name: '',
            real_name: '',
            email: '',
            staff_type: 'Sales',
            password1: '',
            password2: ''
          }
          _this.$q.notify({
            message: (res && res.msg) || '申请已提交，请等待上级审批',
            icon: 'check',
            color: 'green',
            timeout: 2500
          })
        })
        .catch((err) => {
          _this.$q.notify({
            message: (err && (err.detail || err.msg)) || '提交失败',
            icon: 'close',
            color: 'negative'
          })
        })
    },
    staffType () {
      var _this = this
      getauth('staff/?staff_name=' + encodeURIComponent(_this.login_name)).then((res) => {
        if (res.results && res.results[0]) {
          LocalStorage.set('staff_type', res.results[0].staff_type)
          LocalStorage.set('login_id', res.results[0].id)
          _this.login_id = res.results[0].id
          _this.staffTypeCode = res.results[0].staff_type || _this.staffTypeCode
        }
      }).catch(() => {})
      getauth('staff/me/').then((res) => {
        if (res && res.staff_type) {
          _this.staffTypeCode = res.staff_type
          LocalStorage.set('staff_type', res.staff_type)
          LocalStorage.set('staff_type_label', res.staff_type_label || '')
          if (res.id) {
            _this.login_id = res.id
            LocalStorage.set('login_id', res.id)
          }
        }
      }).catch(() => {})
    },
    warehouseOptionsGet () {
      var _this = this
      get('warehouse/multiple/?max_page=30')
        .then((res) => {
          if (res.count === 1) {
            _this.openid = res.results[0].openid
            _this.warehouse_name = res.results[0].warehouse_name
            LocalStorage.set('openid', _this.openid)
          } else {
            _this.warehouseOptions = res.results
            if (LocalStorage.has('openid')) {
              _this.warehouseOptions.forEach((item, index) => {
                if (item.openid === LocalStorage.getItem('openid')) {
                  _this.warehouse_name = item.warehouse_name
                }
              })
            }
          }
        })
        .catch((err) => {
          console.log(err)
          _this.$q.notify({
            message: err.detail,
            icon: 'close',
            color: 'negative'
          })
        })
    },
    warehouseChange (e) {
      var _this = this
      _this.warehouse_name = _this.warehouseOptions[e].warehouse_name
      _this.openid = _this.warehouseOptions[e].openid
      LocalStorage.set('openid', _this.openid)
      LocalStorage.set('staff_type', 'Admin')
      _this.login_name = ''
      LocalStorage.set('login_name', '')
      _this.authin = '0'
      _this.isLoggedIn()
      LocalStorage.remove('auth')
      SessionStorage.remove('axios_check')
    },
    langChange (e) {
      var _this = this
      _this.lang = e
      window.setTimeout(() => {
        location.reload()
      }, 1)
    },
    isLoggedIn () {
      this.ensureTenantOpenid()
      this.login = true
      this.register = false
    },
    loadNotifyCounts () {
      if (this.authin !== '1' || !this.isManagerRole) {
        this.notifyCounts = {
          pending_deposit: 0,
          pending_approve: 0,
          pending_return: 0,
          extend_pending: 0,
          todo_pending: 0,
          register_pending: 0,
          resale_pending: 0,
          deposit_apply_pending: 0
        }
        return
      }
      getauth('labborrow/notify_counts/').then(res => {
        this.notifyCounts = Object.assign({}, this.notifyCounts, res || {})
      }).catch(() => {})
    },
    startNotifyPolling () {
      this.loadNotifyCounts()
      if (this.notifyTimer) clearInterval(this.notifyTimer)
      this.notifyTimer = setInterval(() => {
        this.loadNotifyCounts()
      }, 30000)
    }
  },
  created () {
    var _this = this
    _this.ensureTenantOpenid()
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
    if (LocalStorage.getItem('auth') === '1' && LocalStorage.has('openid')) {
      _this.authin = '1'
      _this.staffType()
    } else {
      _this.clearAuthenticationStorage()
    }
  },
  mounted () {
    var _this = this
    if (_this.authin === '1') {
      _this.warehouseOptionsGet()
      _this.startNotifyPolling()
    }
    _this.link = localStorage.getItem('menulink')
    Bus.$on('needLogin', (val) => {
      _this.isLoggedIn()
    })
  },
  updated () {
  },
  beforeDestroy () {
    Bus.$off('needLogin')
    if (this.notifyTimer) clearInterval(this.notifyTimer)
  },
  destroyed () {
  },
  watch: {
    lang (lang) {
      var _this = this
      LocalStorage.set('lang', lang)
      _this.$i18n.locale = lang
    }
  }
}
</script>
<style>
.tabs .q-tab__indicator {
  width: 25%;
  height: 1.5px;
  margin: auto;
  color: #d6d7d7;
}
.tabs .absolute-bottom {
  bottom: 8px;
}
.form-stack {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.form-stack .q-field {
  width: 100%;
}
</style>

