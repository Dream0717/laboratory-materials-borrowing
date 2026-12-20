<template>
  <div class="q-pa-md user-guide-page">
    <q-card flat bordered class="user-guide-card">
      <q-card-section>
        <div class="text-h5">{{ guide.title }}</div>
        <div class="text-subtitle2 text-grey-7 q-mt-sm">{{ guide.role }}</div>
        <div class="q-mt-sm">{{ guide.intro }}</div>
      </q-card-section>

      <q-separator />

      <q-card-section class="user-guide-image-wrap">
        <img class="user-guide-image" :src="guide.image" :alt="guide.imageAlt">
      </q-card-section>

      <q-separator />

      <q-card-section v-for="(section, index) in guide.sections" :key="index">
        <div class="text-h6 q-mb-sm">{{ index + 1 }}. {{ section.title }}</div>
        <q-list dense bordered separator>
          <q-item v-for="(step, stepIndex) in section.steps" :key="stepIndex">
            <q-item-section avatar class="user-guide-step-number">{{ stepIndex + 1 }}</q-item-section>
            <q-item-section>{{ step }}</q-item-section>
          </q-item>
        </q-list>
      </q-card-section>
    </q-card>
  </div>
</template>

<script>
import { LocalStorage } from 'quasar'

const guides = {
  'zh-hans': {
    system: {
      title: 'system 使用教程',
      role: '适用角色：system',
      intro: 'system 负责管理账号和系统审批，并处理管理员提交的产品需求。',
      imageAlt: 'system 产品需求页面示意图',
      image: '/statics/user-guide/system-overview.svg',
      sections: [
        { title: '登录与确认角色', steps: ['打开系统并使用 system 账号登录。', '确认侧栏出现员工管理、注册审批、操作日志和邮箱系统。', '菜单不完整时退出并重新登录。'] },
        { title: '库存与序列号导出', steps: ['进入库存管理，搜索产品名称、物料号或序列号。', '展开分组检查单件状态和位置。', '点击批量导出产品序列号，选择产品并导出 Excel。'] },
        { title: '处理管理员的产品需求', steps: ['进入产品需求，查看标记为待我处理的记录。', '核对名称、作用、价格和产品链接。', '每一行独立选择已购买或驳回，可补充处理备注。'] },
        { title: '管理账号和审批', steps: ['在员工管理中创建或管理管理员、销售和技术账号。', '在注册审批核对申请人和职位后逐项处理。', '在物料借用审批中心按借用、归还、延期、转销或报损分类审核。'] },
        { title: '日志和邮件', steps: ['在操作日志按人员、时间或操作内容排查。', '在邮箱系统查看发送记录和提醒设置。', '对会影响真实用户的操作先核对账号和目标记录。'] }
      ]
    },
    admin: {
      title: '管理员使用教程',
      role: '适用角色：管理员',
      intro: '管理员处理销售和技术员工的申请，并可将产品需求提交给 system。',
      imageAlt: '管理员产品需求页面示意图',
      image: '/statics/user-guide/admin-overview.svg',
      sections: [
        { title: '登录和库存查询', steps: ['使用管理员账号登录并确认角色。', '进入库存管理，按产品名称、物料号或序列号搜索。', '查看状态、存放位置、押金和面价后再操作。'] },
        { title: '审核物料申请', steps: ['进入物料借用审批中心并选择对应申请类别。', '打开详情检查用途、期限、设备序列号和付款截图。', '逐项通过或驳回并填写必要说明。归还时按设备逐个扫码验收。'] },
        { title: '处理员工产品需求', steps: ['进入产品需求，查看待处理记录。', '核对每项产品的名称、作用和可选价格及链接。', '每一行分别选择已购买或驳回，其他行状态不受影响。'] },
        { title: '提交给 system', steps: ['点击提交产品需求，填写产品名称和产品作用。', '价格与链接可选，点击新增一项可批量填写。', '提交后在列表查看每一项的处理状态。'] },
        { title: '管理员工账号', steps: ['进入员工管理并搜索员工。', '管理员只能管理销售和技术账号，核对后再修改或锁定。', '在注册审批处理销售和技术的注册申请。'] }
      ]
    },
    staff: {
      title: '技术 / 销售使用教程',
      role: '适用角色：技术或销售',
      intro: '员工可查询库存、发起借用和申请，并提交产品需求。审批类菜单仅管理员可见。',
      imageAlt: '员工产品需求页面示意图',
      image: '/statics/user-guide/staff-overview.svg',
      sections: [
        { title: '登录和查库存', steps: ['使用自己的账号登录。', '进入库存查询，搜索名称、物料号或序列号。', '借用前确认物料显示在库，并核对序列号、位置和押金。'] },
        { title: '提交借用', steps: ['在物料行点借用，或将多件物料加入借用车。', '填写借用人、部门、用途和期限。', '按页面要求上传付款截图，也可在截图框粘贴图片，然后提交。'] },
        { title: '归还和申请', steps: ['在我的借用找到对应记录并按提示扫描二维码。', '借用多件时逐件扫描，每次登记扫描的设备。', '延期需管理员同意。转销申请按要求上传附件，报损时选择对应设备并说明情况。'] },
        { title: '提交多个产品需求', steps: ['进入产品需求并点击提交产品需求。', '每项填写产品名称和产品作用，价格和链接可选。', '点新增一项添加更多产品，再检查后一次提交。', '回到列表查看自己每项需求的处理状态。'] },
        { title: '建议与个人中心', steps: ['在建议页提交意见，可按需添加附件。', '在个人中心查看资料并按页面提供的选项更新邮箱或密码。'] }
      ]
    }
  },
  'zh-hant': {
    system: {
      title: 'system 使用教程',
      role: '適用角色：system',
      intro: 'system 負責管理帳號與系統審批，並處理管理員提交的產品需求。',
      imageAlt: 'system 產品需求頁面示意圖',
      image: '/statics/user-guide/system-overview.svg',
      sections: [
        { title: '登入與確認角色', steps: ['開啟系統並使用 system 帳號登入。', '確認側欄出現員工管理、註冊審批、操作日誌和郵箱系統。', '選單不完整時請登出後重新登入。'] },
        { title: '庫存與序列號匯出', steps: ['進入庫存管理，搜尋產品名稱、物料號或序列號。', '展開分組查看單件狀態和位置。', '點擊批量匯出產品序列號，選擇產品並匯出 Excel。'] },
        { title: '處理管理員的產品需求', steps: ['進入產品需求，查看標記為待我處理的記錄。', '核對名稱、作用、價格和產品連結。', '每一列獨立選擇已購買或駁回，可填寫處理備註。'] },
        { title: '管理帳號和審批', steps: ['在員工管理中建立或管理管理員、銷售和技術帳號。', '在註冊審批核對申請人和職位後逐項處理。', '在物料借用審批中心按借用、歸還、延期、轉銷或報損分類審核。'] },
        { title: '日誌和郵件', steps: ['在操作日誌按人員、時間或操作內容排查。', '在郵箱系統查看發送記錄和提醒設定。', '操作真實資料前先核對帳號和目標記錄。'] }
      ]
    },
    admin: {
      title: '管理員使用教程',
      role: '適用角色：管理員',
      intro: '管理員處理銷售和技術員工的申請，也可將產品需求提交給 system。',
      imageAlt: '管理員產品需求頁面示意圖',
      image: '/statics/user-guide/admin-overview.svg',
      sections: [
        { title: '登入和查詢庫存', steps: ['使用管理員帳號登入並確認角色。', '進入庫存管理，按產品名稱、物料號或序列號搜尋。', '檢查狀態、存放位置、押金和面價後再操作。'] },
        { title: '審核物料申請', steps: ['進入物料借用審批中心並選擇申請類別。', '開啟詳情檢查用途、期限、設備序列號和付款截圖。', '逐項通過或駁回並填寫必要說明。歸還時按設備逐個掃碼驗收。'] },
        { title: '處理員工產品需求', steps: ['進入產品需求查看待處理記錄。', '核對每項產品名稱、作用以及可選價格和連結。', '每一列分別選擇已購買或駁回，不影響其他項目。'] },
        { title: '提交給 system', steps: ['點擊提交產品需求，填寫產品名稱和產品作用。', '價格和連結可選，點擊新增一項可批量填寫。', '提交後在列表查看每項處理狀態。'] },
        { title: '管理員工帳號', steps: ['進入員工管理並搜尋員工。', '管理員只能管理銷售和技術帳號，核對後再修改或鎖定。', '在註冊審批處理銷售和技術的註冊申請。'] }
      ]
    },
    staff: {
      title: '技術 / 銷售使用教程',
      role: '適用角色：技術或銷售',
      intro: '員工可查詢庫存、發起借用和申請，並提交產品需求。審批選單僅管理員可見。',
      imageAlt: '員工產品需求頁面示意圖',
      image: '/statics/user-guide/staff-overview.svg',
      sections: [
        { title: '登入和查詢庫存', steps: ['使用自己的帳號登入。', '進入庫存查詢，搜尋名稱、物料號或序列號。', '借用前確認物料在庫，並核對序列號、位置和押金。'] },
        { title: '提交借用', steps: ['在物料列點擊借用，或先將多件物料加入借用車。', '填寫借用人、部門、用途和期限。', '按頁面要求上傳付款截圖，也可在截圖框貼上圖片，然後提交。'] },
        { title: '歸還和申請', steps: ['在我的借用找到記錄並按提示掃描 QR Code。', '借用多件時逐件掃描，每次登記所掃描的設備。', '延期需管理員同意。轉銷申請按要求上傳附件，報損時選擇設備並說明情況。'] },
        { title: '提交多項產品需求', steps: ['進入產品需求並點擊提交產品需求。', '每項填寫產品名稱和產品作用，價格和連結可選。', '點擊新增一項加入更多產品，檢查後一次提交。', '回到列表查看每項需求的處理狀態。'] },
        { title: '建議與個人中心', steps: ['在建議頁提交意見，可按需要加入附件。', '在個人中心查看資料並按頁面提供的選項更新郵箱或密碼。'] }
      ]
    }
  },
  'en-US': {
    system: {
      title: 'System User Guide',
      role: 'Role: System',
      intro: 'System manages accounts and system-level approvals, including product requests submitted by administrators.',
      imageAlt: 'Illustration of the system product requests page',
      image: '/statics/user-guide/system-overview.svg',
      sections: [
        { title: 'Sign in and check your role', steps: ['Open the site and sign in with the system account.', 'Confirm Staff Management, Registration Approvals, Operation Logs and Email System appear in the sidebar.', 'If menus are missing, sign out and sign in again.'] },
        { title: 'Inventory and serial export', steps: ['Open Inventory and search by product name, material number or serial number.', 'Expand a group to check item status and location.', 'Choose Batch Export Product Serial Numbers, select products and export the Excel file.'] },
        { title: 'Review administrator product requests', steps: ['Open Product Requests and find items marked For My Review.', 'Check product name, purpose, price and link.', 'Mark each row Purchased or Reject separately and add an optional remark.'] },
        { title: 'Manage accounts and approvals', steps: ['Use Staff Management to create or manage administrator, sales and technical accounts.', 'Check applicant identity and role in Registration Approvals before acting on each request.', 'Review borrow, return, extension, resale and damage requests in the Lab Borrow approval center.'] },
        { title: 'Logs and email', steps: ['Search Operation Logs by person, time or action.', 'Review delivery records and reminder settings in Email System.', 'Verify the account and target record before actions affecting users.'] }
      ]
    },
    admin: {
      title: 'Administrator User Guide',
      role: 'Role: Administrator',
      intro: 'Administrators handle requests from sales and technical staff and can submit product requests to System.',
      imageAlt: 'Illustration of the administrator product requests page',
      image: '/statics/user-guide/admin-overview.svg',
      sections: [
        { title: 'Sign in and check inventory', steps: ['Sign in with your administrator account and confirm the role.', 'Open Inventory and search by product name, material number or serial number.', 'Check status, location, deposit and listed value before acting.'] },
        { title: 'Review material requests', steps: ['Open Lab Borrow and choose the relevant approval category.', 'Open request details and check purpose, dates, serial numbers and payment image.', 'Approve or reject each request with a necessary remark. Scan each returned item separately.'] },
        { title: 'Review staff product requests', steps: ['Open Product Requests and find pending items.', 'Check each product name, purpose and optional price and link.', 'Mark each row Purchased or Reject independently.'] },
        { title: 'Submit a request to System', steps: ['Choose Submit Product Requests and enter a product name and purpose.', 'Price and link are optional. Add an item to submit multiple products together.', 'Check each item after submission to see its status.'] },
        { title: 'Manage staff accounts', steps: ['Open Staff Management and search for an employee.', 'Administrators can manage sales and technical accounts. Verify details before editing or locking.', 'Process sales and technical registration requests in Registration Approvals.'] }
      ]
    },
    staff: {
      title: 'Technical / Sales User Guide',
      role: 'Role: Technical or Sales',
      intro: 'Staff can search inventory, borrow items, submit related requests and request products. Approval menus are for administrators.',
      imageAlt: 'Illustration of the staff product requests page',
      image: '/statics/user-guide/staff-overview.svg',
      sections: [
        { title: 'Sign in and search inventory', steps: ['Sign in with your own account.', 'Open Stock Query and search by name, material number or serial number.', 'Before borrowing, confirm the item is in stock and verify its serial number, location and deposit.'] },
        { title: 'Submit a borrow request', steps: ['Choose Borrow on an item or add several items to the cart first.', 'Enter the borrower, department, purpose and dates.', 'Upload the payment image as prompted, or paste an image into the upload area, then submit.'] },
        { title: 'Return items and submit applications', steps: ['Find the record in My Borrow and scan the item QR code as prompted.', 'Scan each item separately when returning multiple items.', 'Extensions require administrator approval. Attach required files to resale requests. Select the correct item when reporting damage.'] },
        { title: 'Submit multiple product requests', steps: ['Open Product Requests and choose Submit Product Requests.', 'Enter a product name and purpose for each item. Price and link are optional.', 'Add more items, review them, then submit once.', 'Return to the list to check each item status.'] },
        { title: 'Suggestions and profile', steps: ['Submit feedback on Suggestions and attach a file if needed.', 'Review your profile and update email or password using the available controls.'] }
      ]
    }
  }
}

export default {
  name: 'PageUserGuide',
  computed: {
    roleKey () {
      const role = LocalStorage.getItem('staff_type') || ''
      if (['Master', '总管', 'system'].includes(role)) return 'system'
      if (['Admin', '管理员'].includes(role)) return 'admin'
      if (['Sales', 'Technical', '销售', '技术'].includes(role)) return 'staff'
      return ''
    },
    guide () {
      const language = guides[this.$i18n.locale] ? this.$i18n.locale : 'zh-hans'
      return guides[language][this.roleKey] || {
        title: this.$t('userGuide.sign_in_required'),
        role: '',
        intro: this.$t('userGuide.sign_in_tip'),
        imageAlt: '',
        image: '',
        sections: []
      }
    }
  }
}
</script>

<style scoped>
.user-guide-page {
  height: 100%;
  overflow: auto;
}

.user-guide-card {
  max-width: 1100px;
  margin: 0 auto;
}

.user-guide-image-wrap {
  overflow-x: auto;
  text-align: center;
}

.user-guide-image {
  display: block;
  width: 100%;
  max-width: 960px;
  height: auto;
  margin: 0 auto;
}

.user-guide-step-number {
  min-width: 40px;
  max-width: 40px;
  color: #1976d2;
  font-weight: 600;
}
</style>
