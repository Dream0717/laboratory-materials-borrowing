// This is just an example,
// so you can safely delete all default props below

export default {
  failed: 'Action failed',
  success: 'Action was successful',
  index: {
    operation: '操作手冊',
    app_store: '商用授權',
    app_title: 'APP名稱',
    signin: '訪問地址：',
    slogan: '宣傳語',
    server: '請求地址',
    index_title: '實驗室物料借用系統',
    webtitle: 'HIKROBOT 海康机器人--实验室物料借用系统',
    home: '首頁',
    title: 'HIKROBOT',
    title_zh: '海康机器人',
    title_tip: '海康机器人首页',
    hide_menu: '收起選單',
    api: 'API檔案',
    translate: '更改語言',
    unread: '未讀消息',
    login: '登入',
    register: '注册',
    login_tip: '使用 HikLink 帳號與密碼登入，系統按權限自動識別角色',
    register_tip: '注册申請',
    register_admin: '注册成為管理員',
    register_user: '注册成為用戶',
    register_apply_tip: '提交後需上級審批通過方可登入使用',
    submit_apply: '提交申請',
    user_role: '職位',
    user_role_required: '請選擇職位（銷售/技術）',
    role_sales: '銷售',
    role_technical: '技術',
    role_admin: '管理員',
    role_master: 'system',
    logout: '退出登入',
    user_login: '用戶登入',
    admin_login: '管理員登入',
    return_to_login: '返回登入',
    user_center: '個人中心',
    change_user: '更改用戶',
    view_my_openid: '查看我的OPENID',
    your_openid: '你的OPENID',
    contact_list: '最近聯繫人',
    chat_more: '更多歷史消息',
    chat_no_more: '沒有更多訊息',
    chat_send: '發送',
    previous: '上一頁',
    next: '下一頁',
    admin_name: '管理員 HikLink 帳號',
    password: '密碼',
    confirm_password: '確認新密碼',
    staff_name: 'HikLink 帳號',
    staff_name_hint: '帳戶名請使用 HikLink 帳號',
    real_name: '姓名',
    real_name_hint: '請輸入真實姓名',
    cancel: '取消',
    close: '關閉',
    submit: '提交',
    download: '下載',
    updatetitle: '升級就緒',
    updatedesc: '版本已經升級準備就緒',
    update: '馬上更新',
    chart: '報表',
    current_user: '當前用戶'
  },
  Settings: {
    index: '設定',
    server: '服務器',
    equipment: '設備支持'
  },
  menuItem: {
    dashboard: '報表中心',
    inbound: '收貨管理',
    outbound: '發貨管理',
    stock: '庫存管理',
    stock_query: '庫存查詢',
    labborrow: '物料借用',
    register_approve: '註冊審批',
    oplog: '操作日誌',
    todo: '待辦',
    suggestion: '建議',
    product_demands: '產品需求',
    finance: '財務中心',
    goods: '商品管理',
    baseinfo: '基本設置',
    warehouse: '倉庫設置',
    staff: '用戶管理',
    email_system: '郵箱系統',
    user_guide: '使用教程',
    about: '關於',
    driver: '司機管理',
    customerdn: '客戶訂單',
    supplierasn: '供應商訂單',
    uploadcenter: '上傳中心 ',
    downloadcenter: '下載中心',
    cloudwarehouse: '萬倉互聯'
  },
  labborrow: {
    catalog: '物料台帳',
    inbound: '批量入庫',
    scan: '掃碼查詢',
    myborrow: '我的借用',
    approve: '審批中心',
    profile: '個人中心',
    new_material: '新增物料',
    product_type: '產品類型',
    product_name: '產品名稱',
    material_no: '物料號',
    material_no_tip: '物料號只與產品名稱綁定，選擇同名產品後自動帶出',
    serial_no: '序列號',
    barcode: '業務二維碼',
    barcode_tip: '二維碼保存的內容不變，仍為產品名稱與序列號拼接後去除符號的字串（不含產品類型）',
    barcode_print_tip: '二維碼內容仍為原業務識別字串，可掃碼讀取',
    barcode_required: '請掃描或輸入二維碼內容',
    show_barcode: '查看二維碼',
    stock_search: '搜尋名稱/序列號/二維碼內容',
    batch_export_serials: '批次匯出序列號',
    export_one_serial: '匯出此序列號',
    export_selected_serials: '匯出已選序列號',
    select_all_serials: '全選',
    selected_serials_count: '已選 {count} 項',
    no_serials_to_export: '暫無可匯出的序列號',
    popup_blocked: '列印視窗遭瀏覽器封鎖，請允許彈出視窗後重試',
    valuation: '估值',
    deposit_amount: '應繳押金',
    location: '存放位置',
    remark: '備註',
    status: '狀態',
    status_in_stock: '在實驗室',
    status_pending_borrow: '被借用',
    status_borrowed: '被借用',
    status_maintenance: '報損/維修',
    status_pending_damage: '報損審批中',
    status_converted_to_damage: '已報損',
    borrow: '發起借用',
    borrow_created: '已建立借用單，請提交押金憑證',
    borrow_batch_created: '已建立 {count} 件借用申請，請提交押金憑證',
    batch_items: '共 {count} 件設備',
    batch_deposit_tip: '批量申請共 {count} 件，只需上傳一次付款截圖',
    batch_return_tip: '共 {count} 件借用中設備。掃碼後自動跳到下一框；可留空表示本次不還，未掃的繼續掛帳。',
    batch_return_scan_hint: '掃碼槍掃入後回車，自動跳到下一空框',
    batch_return_partial_tip: '已掃 {filled}/{total} 件，留空的本次不提交歸還',
    batch_return_need_one: '請至少掃入一件要歸還的序列號',
    batch_return_dup: '序列號重複：{code}',
    batch_return_partial_ok: '已提交 {done} 件歸還，另有 {left} 件仍掛帳',
    due_date: '歸還日期',
    start_date: '使用開始日期',
    use_period: '使用時間',
    borrow_matter: '借用事宜',
    use_org: '使用單位',
    usage_purpose: '用途',
    equipment_demand: '設備需求',
    responsible_person: '責任人',
    borrower: '借用人員',
    borrower_changed_tip: '借用人員已改為非當前帳號，提交後將提醒管理員注意',
    borrower_changed_badge: '借用人已改',
    add_to_cart: '加入購物車',
    cart: '借用購物車',
    cart_empty: '購物車為空',
    cart_added: '已加入購物車',
    cart_exists: '該設備已在購物車中',
    cart_submit: '提交借用申請',
    cart_clear: '清空',
    cart_count: '購物車({count})',
    apply_group: '申請組號',
    view_detail: '詳情',
    batch_inbound: '批量入庫建檔',
    batch_inbound_tip: '填寫一次產品資訊後可連續增加序列號；序列號可留空自動生成',
    batch_no: '入庫批次號',
    batch_no_hint: '可留空，系統自動生成',
    add_row: '增加序列號',
    batch_need_row: '請至少添加一條序列號',
    batch_ok: '成功入庫 {count} 件',
    scan_tip: '支援掃碼槍焦點輸入二維碼內容，或手動貼上內容後查詢',
    lookup: '查詢物料',
    go_catalog: '打開台帳',
    mine: '我的',
    all: '全部',
    submit_deposit: '提交押金',
    deposit_screenshot: '付款截圖',
    deposit_choose_file: '選擇付款截圖檔案',
    deposit_paste_hint: '點擊此處後按 Ctrl+V 貼上圖片，或點右側資料夾選擇圖片',
    deposit_payer: '付款人',
    deposit_pay_time: '付款時間',
    deposit_pay_account: '付款帳號/單號',
    deposit_confirm: '我已核對截圖與付款資訊，確認無誤',
    uploaded: '已上傳',
    ocr_hint: '請核對付款資訊後提交',
    ocr_no_data_hint: '付款截圖已上傳，但 OCR 未識別到可用資訊。請人工核對並填寫付款資訊，截圖仍可提交審核。',
    deposit_upload_failed: '截圖上傳失敗，請檢查網路後重試',
    request_return: '掃碼歸還',
    request_return_tip: '請輸入序列號確認後提交歸還申請',
    extend: '延期',
    extend_ok: '延期成功',
    cancel: '取消',
    pending_approve: '待審批',
    pending_return: '待驗收',
    pass: '通過',
    reject: '駁回',
    approve_remark: '審批意見',
    confirm_return: '確認歸還',
    confirm_return_tip: '確認驗收後可填寫退還押金金額',
    refund_amount: '退還金額',
    confirm_refund_received: '確認押金已到賬',
    confirm_refund_received_tip: '管理員已退還押金，請核對下方明細後確認到賬。',
    confirm_refund_received_ok: '已確認押金到賬',
    current_user: '當前用戶',
    stat_material: '物料總數',
    stat_in_stock: '在庫',
    stat_borrowed: '借用中',
    stat_my_borrowed: '我借出的',
    stat_pending: '待審批',
    stat_overdue: '已逾期',
    borrow_status_pending_deposit: '待提交押金',
    admin_pending_deposit: '未提交押金',
    login_to_borrow: '登入後可借用',
    borrow_status_pending_approve: '待審批',
    borrow_status_borrowed: '借用中',
    borrow_status_pending_return: '待驗收歸還',
    borrow_status_returned: '已歸還',
    borrow_status_rejected: '已駁回',
    borrow_status_cancelled: '已取消',
    suggestion_submit: '提交建議',
    suggestion_content: '建議內容',
    suggestion_submitter: '提交人',
    suggestion_required: '請填寫建議內容',
    suggestion_failed: '建議提交失敗',
    demand_add: '提交產品需求',
    demand_add_row: '新增一項',
    demand_item: '需求',
    demand_product_name: '產品名稱',
    demand_purpose: '產品作用',
    demand_price: '產品價格（可選）',
    demand_link: '產品連結（可選）',
    demand_direction: '流轉方向',
    demand_received: '待我處理',
    demand_submitted: '我提交的',
    demand_all: '全部',
    demand_pending: '待處理',
    demand_purchased: '已購買',
    demand_rejected: '已駁回',
    demand_mark_purchased: '已購買',
    demand_reject: '駁回',
    demand_open_link: '開啟連結',
    demand_review_remark: '處理備註（可選）',
    demand_review_confirm: '確定處理「{name}」嗎？',
    demand_reviewed: '需求已處理',
    demand_submitted_success: '產品需求已提交',
    demand_required: '請填寫第 {row} 項的產品名稱和產品作用',
    demand_failed: '產品需求操作失敗',
    todo_pending: '待辦',
    todo_done: '已辦理',
    todo_complete: '意見回饋',
    todo_complete_tip: '可填寫辦理備註（可選）',
    todo_handler: '辦理人',
    todo_handled_time: '辦理時間'
    ,damage: '報損'
    ,damage_admin: '報損審批'
    ,damage_from_borrow: '借用報損'
    ,damage_pick_item: '選擇要報損的設備'
    ,damage_reason: '報損原因'
    ,damage_reason_required: '請填寫報損原因'
    ,damage_no_attachment_tip: '報損無需上傳附件'
    ,damage_submitted: '報損申請已提交'
    ,damage_reviewed: '報損審批已處理'
    ,damage_approve: '通過'
    ,damage_reject: '駁回'
    ,resale: '轉銷申請'
    ,resale_admin: '轉銷審批'
    ,resale_submit: '提交轉銷申請'
    ,resale_material: '選擇在庫物料'
    ,resale_borrow: '從本人借用中申請轉銷'
    ,resale_borrow_hint: '借用單轉銷時選擇對應借用單'
    ,resale_reason: '申請原因'
    ,resale_attachment: '附件（PDF、圖片、Excel、TXT、DOCX）'
    ,resale_approve: '通過'
    ,resale_reject: '駁回'
    ,resale_processed: '已處理'
    ,resale_submitted: '轉銷申請已提交'
    ,resale_reviewed: '轉銷審批已處理'
    ,payment_code_tip: '請使用收款碼繳納押金'
    ,extend_pending: '延期審批中'
    ,extend_apply: '延期申請'
    ,extend_apply_message: '請輸入延期天數，提交後由管理員審批。'
    ,extend_days: '延期天數'
    ,extend_invalid: '延期天數應為1至365天'
    ,extend_submitted: '延期申請已提交，等待管理員審批'
    ,serial_invalid: '序列號不屬於當前借用中的物料'
    ,attachment_reading: '正在讀取附件…'
    ,attachment_unsupported: '此格式暫不支援線上預覽，請下載附件查看。'
    ,attachment_failed: '附件讀取失敗，請下載後查看。'
    ,edit_deposit: '改押金'
    ,material_id: '物料ID'
    ,reason: '原因'
    ,fill_type_name: '請填寫產品類型與產品名稱'
    ,choose_due_date: '請選擇歸還日期'
    ,fill_borrow_required: '請完整填寫借用事宜、使用單位、用途、責任人'
    ,due_return_date: '應還日期'
    ,product_type_short: '類型'
    ,profile_updated: '個人資料已更新'
    ,password_mismatch: '兩次密碼不一致'
    ,material_info: '物料資訊'
    ,save_profile: '儲存個人資料'
    ,new_password: '新密碼（留空不改）'
    ,account_settings: '帳號設定'
    ,email_hint: '請填寫HikLink外部郵箱'
    ,email: '郵箱'
    ,no: '否'
    ,yes: '是'
    ,email_test: '發送測試郵件'
    ,email_missing: '仍缺項'
    ,email_command: '定時命令'
    ,email_rule: '提醒規則'
    ,email_sender: '發件帳號'
    ,email_configured: 'SMTP 已配置'
    ,email_system_tip: 'SMTP 僅用於系統發信（到期提醒/測試郵件）。發件帳號是郵箱地址，密碼是郵箱授權碼，不是本系統登入帳號。發出的郵件會在本頁留檔，僅 system 可查看。'
    ,email_system: '郵箱提醒系統'
    ,staff_id: '員工編號'
    ,openid: '租戶標識'
    ,payment_code_alt: '收款碼'
    ,extend_processed: '延期審批已處理'
    ,extend_reject: '駁回延期'
    ,extend_agree: '同意延期'
    ,extend_approve_tab: '延期審批'
    ,confirm_password: '確認密碼'
    ,print_barcode: '列印二維碼'
    ,add_serial: '增加序列號'
    ,serial_n: '序列號 {n}'
    ,location_lab: '實驗室'
    ,location_virtual: '虛擬庫'
    ,no_materials: '暫無可借物料'
    ,load_stock_failed: '庫存載入失敗，請重新整理重試'
    ,load_borrow_failed: '借用記錄載入失敗，請重新整理重試'
    ,return_pass_remark: '驗收通過'
    ,approve_note: '審批備註'
    ,deposit_ratio: '押金比例'
    ,deposit_ratio_pct: '押金比例(%)'
    ,deposit_auto: '押金金額(自動計算)'
    ,edit_deposit_ratio: '按比例修改押金'
    ,face_price: '面價'
    ,sync_deposit_by_ratio: '按當前押金比例同步該類全部押金'
    ,save: '儲存'
    ,apply_reason: '申請原因'
    ,submit_apply: '提交申請'
    ,serial_colon: '序列號'
    ,mine_only: '僅看我的'
    ,resale_status_pending: '待審批'
    ,resale_status_approved: '已通過'
    ,resale_status_rejected: '已駁回'
    ,resale_status_processed: '已處理'
    ,email_test_tip: '請輸入測試收件人郵箱，用於驗證系統能否正常發信。'
    ,email_test_to: '測試收件人郵箱'
    ,email_test_to_required: '請填寫測試收件人郵箱'
    ,borrow_detail: '借用詳情'
    ,resale_direct: '直接轉銷'
    ,resale_from_borrow: '借用轉銷'
    ,resale_source: '轉銷來源'
    ,resale_pick_item: '選擇要轉銷的設備'
    ,customer_name: '客戶名稱'
    ,customer_name_required: '請填寫客戶名稱'
    ,resale_attachment_required: '請上傳至少一個附件'
    ,rename_apply: '更改用戶名'
    ,rename_tip: '更改用戶名需提交申請，由上級審批通過後生效。郵箱與密碼可直接修改。'
    ,new_username: '新用戶名'
    ,new_username_required: '請填寫新用戶名'
    ,submit_rename: '提交改名申請'
    ,rename_submitted: '改名申請已提交'

  },
  contact: '立即溝通',
  sendmessage: '給他發一則訊息',
  send: '發送',
  nomoremessage: '沒有更多訊息',
  loadmore: '載入更多',
  new: '新增',
  newtip: '新增一筆資料',
  refresh: '重新整理',
  refreshtip: '重新整理所有資料',
  edit: '編輯這筆資料',
  confirmedit: '確認編輯資料',
  canceledit: '取消編輯資料',
  delete: '刪除這筆資料',
  deletetip: '此操作不可逆。 ',
  confirmdelete: '確認刪除資料',
  canceldelete: '取消刪除資料',
  download: '下載',
  downloadtip: '下載所有資料',
  frombin: '從庫位',
  movetobin: '移庫',
  putaway: '上架',
  cyclecount: '動態盤點',
  cyclecountrecorder: '盤點記錄',
  search: '關鍵字搜尋',
  creater: '建立人',
  createtime: '建立時間',
  updatetime: '更新時間',
  action: '操作',
  previous: '上一頁',
  next: '下一頁',
  no_data: '沒有更多數據',
  submit: '確認',
  attachment: '附件',
  no_data: '暫無資料',
  no_match: '沒有符合的資料',
  download_blocked: '瀏覽器禁止了檔案下載',
  created: '建立成功',
  updated: '修改成功',
  cancel: '取消',
  close: '關閉',
  estimate: '預估運費',
  downloadasnlist: '下載列表',
  downloadasndetail: '下載明細',
  downloadasnlisttip: '下載到貨通知書列表',
  downloadasndetailtip: '下載到貨通知書明細',
  printthisasn: '查看到貨通知書',
  confirmdelivery: '確認已經到貨 ',
  finishloading: '確認卸貨完成 ',
  confirmsorted: '確認分揀完成 ',
  downloaddnlist: '下載列表',
  downloaddndetail: '下載明細',
  downloaddnlisttip: '下載發貨單列表',
  downloaddndetailtip: '下載發貨單明細',
  release: '匹配訂單',
  releaseallorder: '全部生成揀貨單',
  releaseorder: '生成揀貨單',
  print: '打印揀貨單',
  printthisdn: '查看和打印發貨單',
  confirmorder: '確認訂單',
  confirmpicked: '確認揀貨完成',
  dispatch: '發貨',
  deletebackorder: '刪除欠貨訂單',
  confirminventoryresults: '確認盤點結果',
  baseinfo: {
    company_info: '公司信息',
    supplier: '供應商',
    customer: '客戶',
    view_company: {
      company_name: '公司名稱',
      company_city: '所在城市',
      company_address: '地址',
      company_contact: '聯繫方式',
      company_manager: '負責人',
      error1: '請輸入公司名稱',
      error2: '請輸入公司所在城市',
      error3: '請輸入公司地址',
      error4: '請輸入公司聯係人',
      error5: '請輸入公司負責人'
    },
    view_supplier: {
      supplier_name: '供應商名稱',
      supplier_city: '所在城市',
      supplier_address: '地址',
      supplier_contact: '聯繫方式',
      supplier_manager: '負責人',
      supplier_level: '供應商等級',
      error1: '請輸入供應商名稱',
      error2: '請輸入供應商所在城市',
      error3: '請輸入供應商地址',
      error4: '請輸入供應商聯係人',
      error5: '請輸入供應商負責人',
      error6: '請輸入供應商級別'
    },
    view_customer: {
      customer_name: '客戶名稱',
      customer_city: '所在城市',
      customer_address: '地址',
      customer_contact: '聯繫方式',
      customer_manager: '負責人',
      customer_level: '客戶等級',
      error1: '請輸入客戶名稱',
      error2: '請輸入客戶所在城市',
      error3: '請輸入客戶地址',
      error4: '請輸入客戶聯係人',
      error5: '請輸入客戶負責人',
      error6: '請輸入客戶級別'
    }
  },
  dashboards: {
    outbound_statements: '出庫報表',
    inbound_statements: '收穫報表',
    inbound_and_outbound_statements: '收發貨報表',
    total_sales: '總銷量',
    category_sales_ranking: '品類銷量排名',
    sales_volume_ranking: '銷售額排名',
    sales_volumes_ranking: '銷售數量排名',
    total_receipts: '縂收貨數',
    category_receipt_ranking: '收貨品類排名',
    receiving_quantity_ranking: '收貨數量排名',
    Receiving_amount_ranking: '收貨額排名',
    view_tradelist: {
      mode_code: '交易方式',
      bin_name: '庫比特名稱',
      goods_code: '商品编码',
      goods_qty: '商品編碼',
      creater: '建立人',
      update_time: '更新時間',
      create_time: '建立時間',
      inbound: '收貨',
      outbound: '發貨'
    }
  },
  finance: {
    capital: '固定資產',
    freight: '運輸費用',
    view_capital: {
      capital_name: '固定資產名稱',
      capital_qty: '數量',
      capital_cost: '金額',
      error1: '請輸入資產名稱',
      error2: '資產數量必須大於0',
      error3: '資產金額必須大於0'
    },
    view_freight: {
      transportation_supplier: '承運商',
      send_city: '始發地',
      receiver_city: '目的地',
      weight_fee: '重量運費',
      volume_fee: '體積運費',
      min_payment: '最小費用',
      error1: '請輸入承運商',
      error2: '請輸入始發城市',
      error3: '請輸入收穫城市',
      error4: '單公斤運費必須大於0',
      error5: '但立方米運費必須大於0',
      error6: '最小運費必須大於0'
    }
  },
  driver: {
    driver: '司機管理',
    dispatchlist: '提貨記錄',
    error1: '請輸入司機名稱',
    error2: '請輸入車牌號',
    error3: '請輸入聯係人',
    view_driver: {
      driver_name: '司機姓名',
      license_plate: '車牌號',
      contact: '聯繫方式'
    },
    view_dispatch: {
      driver_name: '司機姓名',
      dn_code: '發貨單號',
      contact: '聯繫方式'
    }
  },
  upload_center: {
    initializeupload: '初始化上傳',
    uploadfiles: '上傳文件',
    upload: '上傳',
    uploadcustomerfile: '上傳客戶清單',
    uploadgoodslistfile: '上傳商品清單',
    uploadsupplierfile: '上傳供應商清單',
    downloadgoodstemplate: '下載商品模板',
    downloadcustomertemplate: '下載客戶模板',
    downloadsuppliertemplate: '下載供應商模板',
    addupload: '新增上傳'
  },
  download_center: {
    createTime: '建立時間',
    reset: '重置',
    start: '開始',
    end: '結束'
  },
  community_mall: {
    communitymall: '社區商城'
  },
  goods: {
    goods_list: '商品列表',
    unit: '商品單位',
    class: '商品類別',
    color: '商品顏色',
    brand: '商品品牌',
    shape: '商品形狀',
    specs: '商品規格',
    origin: '商品產地',
    view_goodslist: {
      goods_code: '商品編碼',
      goods_desc: '商品描述',
      goods_name: '商品名稱',
      goods_supplier: '供應商',
      goods_weight: '商品重量(單位:克)',
      goods_w: '商品長度(單位:毫米)',
      goods_d: '商品寬度(單位:毫米)',
      goods_h: '商品高度(單位:毫米)',
      unit_volume: '最小單位體積',
      goods_unit: '商品單位',
      goods_class: '商品類別',
      goods_brand: '商品品牌',
      goods_color: '商品顏色',
      goods_shape: '商品形狀',
      goods_specs: '商品規格',
      goods_origin: '商品產地',
      goods_cost: '商品成本',
      goods_price: '商品價格',
      print_goods_label: '打印商品標簽',
      error1: '請輸入商品編碼',
      error2: '請輸入商品描述',
      error3: '請輸入商品的供應商',
      error4: '商品重量必須大於0',
      error5: '商品長度必須大於0',
      error6: '商品寬度必須大於0',
      error7: '商品高度必須大於0',
      error8: '請輸入商品成本',
      error9: '請輸入商品價格'
    },
    view_unit: {
      goods_unit: '商品單位',
      error1: '請輸入商品單位'
    },
    view_class: {
      goods_class: '商品類別',
      error1: '請輸入商品類別'
    },
    view_color: {
      goods_color: '商品顏色',
      error1: '請輸入商品顔色'
    },
    view_brand: {
      goods_brand: '商品品牌',
      error1: '請輸入商品品牌'
    },
    view_shape: {
      goods_shape: '商品形狀',
      error1: '請輸入商品形狀'
    },
    view_specs: {
      goods_specs: '商品規格',
      error1: '請輸入商品規格'
    },
    view_origin: {
      goods_origin: '商品產地',
      error1: '請輸入商品產地'
    }
  },
  inbound: {
    asn: '到貨通知書',
    predeliverystock: '待到貨',
    preloadstock: '待卸貨',
    presortstock: '待分揀',
    sortstock: '已分揀',
    shortage: '來貨短少',
    more: '多到貨',
    asnfinish: '收貨明細',
    asndone: '收貨完成',
    view_sortstock: {
      error1: '請輸入數量，數量必須大於0'
    },
    view_asn: {
      asn_code: '到貨通知書單號',
      asn_status: '到貨通知書狀態',
      goods_qty: '到貨通知書數量',
      goods_actual_qty: '實際到貨數量',
      goods_shortage_qty: '到貨短少數量',
      goods_more_qty: '多到貨數量',
      goods_damage_qty: '到貨破損數量',
      presortstock: '帶分揀數量',
      sorted_qty: '已入庫數量',
      total_weight: '總重量(單位:千克)',
      total_volume: '總體積(單位:立方米)'
    }
  },
  outbound: {
    dn: '發貨單',
    freshorder: '預發貨單',
    neworder: '新發貨單',
    backorder: '欠貨訂單',
    pickstock: '待揀貨',
    pickedstock: '已揀貨',
    pickinglist: '揀貨單',
    shippedstock: '已發貨',
    received: '已簽收',
    pod: '簽收回單',
    view_dn: {
      dn_code: '發貨單號',
      dn_status: '發貨單狀態',
      goods_qty: '訂單數量',
      intransit_qty: '已發貨數量',
      delivery_actual_qty: '實際到貨數量',
      delivery_shortage_qty: '到貨短少',
      delivery_more_qty: '多到貨',
      delivery_damage_qty: '到貨破損',
      total_weight: '總重量(單位:千克)',
      total_volume: '總體積(單位:立方米)',
      customer: '客戶'
    }
  },
  staff: {
    staff: '員工列表',
    check_code: '驗證碼',
    view_staff: {
      staff_name: 'HikLink 帳號',
      staff_name_hint: '帳戶名請使用 HikLink 帳號',
      real_name: '姓名',
      staff_type: '職位',
      error1: '請輸入 HikLink 帳號',
      error2: '請選擇職位',
      error3: '請輸入姓名',
      lock: '鎖定',
      unlock: '解鎖',
      role_master: 'system',
      role_admin: '管理員',
      role_sales: '銷售',
      role_technical: '技術'
    }
  },
  stock: {
    stocklist: '庫存列表',
    stockbinlist: '庫位列表',
    emptybin: '空庫位',
    occupiedbin: '有貨庫位',
    view_stocklist: {
      goods_code: '商品編碼',
      goods_desc: '商品描述',
      goods_qty: '總數量',
      onhand_stock: '現有數量',
      can_order_stock: '可被下單數量',
      ordered_stock: '已被下單數量',
      inspect_stock: '質檢數量',
      hold_stock: '鎖貨數量',
      damage_stock: '破損數量',
      asn_stock: '到貨通知書數量',
      dn_stock: '發貨單數量',
      pre_load_stock: '待卸貨數量',
      pre_sort_stock: '待分揀數量',
      sorted_stock: '已分揀數量',
      pick_stock: '待揀貨數量',
      picked_stock: '已揀貨數量',
      back_order_stock: '欠貨數量',
      on_hand_inventory: '現有庫存',
      history_inventory: '當時庫存',
      physical_inventory: '盤點數量',
      difference: '差異',
      cyclecount: '動態盤點',
      recyclecount: '复盤',
      downloadcyclecount: '盤點表',
      cyclecountresult: '確認結果',
      cyclecounttip: '生成動態盤點表',
      recyclecounttip: '生成複盤盤點表',
      downloadcyclecounttip: '下載盤點表',
      cyclecountresulttip: '確認盤點結果',
      daychoice: '日期選擇',
      daychoicetip: '選擇對應日期的盤點表',
      error1: '計數數量必須大於0',
      dateerror: '選擇的日期不正確'
    }
  },
  warehouse: {
    warehouse: '倉庫設置',
    binset: '庫位設置',
    binsize: '庫位尺寸',
    property: '庫位屬性',
    printbin: '打印庫位標簽',
    view_warehouseset: {
      error1: '請輸入倉庫名稱',
      error2: '請輸入倉庫所在城市',
      error3: '請輸入倉庫地址',
      error4: '請輸入倉庫聯係方式給',
      error5: '請輸入倉庫負責人'
    },
    view_warehouse: {
      warehouse_name: '倉庫名稱',
      warehouse_city: '所在城市',
      warehouse_address: '地址',
      warehouse_contact: '聯繫方式',
      warehouse_manager: '負責人',
      square_measure: '可用面積',
      city_search: '都市搜尋',
      publish_warehouse: '發佈倉庫',
      Nopublish_warehouse: '召回倉庫'
    },
    view_binset: {
      bin_name: '庫位名稱',
      bin_size: '庫位尺寸',
      bin_property: '庫位屬性',
      empty_label: '空庫位標識',
      error1: '請輸入庫位名稱',
      error2: '請輸入庫位尺寸',
      error3: '請輸入庫位屬性'
    },
    view_binsize: {
      bin_size: '庫位尺寸',
      bin_size_w: '庫位長度(單位:毫米)',
      bin_size_d: '庫位寬度(單位:毫米)',
      bin_size_h: '庫位高度(單位:毫米)',
      error1: '請輸入庫位尺寸',
      error2: '庫位長度必須大於0',
      error3: '庫位寬度必須大於0',
      error4: '庫位高度必須大於0'
    },
    view_property: {
      bin_property: '庫位屬性'
    }
  },
  scan: {
    scan: '掃描',
    scan_asn: 'ASN查詢',
    scan_dn: 'DN查詢',
    scan_sorting: '分揀',
    scan_uptobin: '上架',
    scan_picking: '揀貨',
    scan_shipping: '裝車發貨',
    scan_movetobin: '移庫',
    scan_inventory: '盤點',
    scan_goodsquery: '貨物查詢',
    scan_locationquery: '庫位查詢',
    scan_goods_code: '商品編碼',
    scan_bin_name: '庫比特名稱',
    scan_goods_label: '商品標籤',
    scan_goods_label_error: '商品標籤不存在',
    view_binmove: {
      old_bin_name: '原庫比特名稱',
      new_bin_name: '新庫比特名稱',
      qty: '移庫數量',
      qty_error: '移庫數量不得大於現有數量'
    },
    view_upToBin: {
      goods_actual_qty: '實際到貨數量',
      scan_qty: '已掃描數量',
      scan_qty_error: '掃描數量不得大於到貨數量  '
    },
    view_packing: {
      order_qty: '訂單數量',
      packing_qty: '揀貨數量',
      packing_qty_error: '揀貨數量不得大於訂單數量'
    },
    view_picking: {
      order_qty: '訂單數量',
      picking_qty: '揀貨數量',
      picking_qty_error: '揀貨數量不得大於訂單數量'
    },
    view_shipping: {
      shipping_code: '發貨單號',
      driver_info: '司機信息',
      license_plate_number: '車牌號',
      name: '姓名',
      contact_info: '聯繫方式'
    }
  },
  handcount: {
    handcount: '單項盤點',
    handcountrecorder: '單項盤點記錄',
    update_time: '盤點時間'
  },
  notice: {
    valerror: '請輸入正確的值',
    unknow_error: '未知錯誤',
    network_error: '網絡異常',
    nullerror: '',
    cyclecounterror: '沒有數據',
    userererror: '用戶名已存在',
    capitalerror: '固定資產名稱已存在',
    valuenullerror: '請填寫完整數據',
    loginerror: '請先登錄',
    detail: '明細',
    goodserror: {
      goods_listerror: '商品編碼已存在',
      goods_uniterror: '商品單位已存在',
      goods_classerror: '商品類別已存在',
      goods_colorerror: '商品顔色已存在',
      goods_branderror: '商品品牌已存在',
      goods_shapeerror: '商品形狀已存在',
      goods_specserror: '商品規格已存在',
      goods_originerror: '商品產地已存在'
    },
    baseinfoerror: {
      companyerror: '公司名稱已存在',
      customererror: '客戶名稱已存在',
      suppliererror: '供應商名稱已存在'
    },
    warehouseerror: {
      binseterror: '庫位名稱已存在',
      binsizeerror: '庫位尺寸已存在'
    },
    mobile_userlogin: {
      notice1: '請輸入您的管理員姓名',
      notice2: '請輸入您的管理員密碼',
      notice3: '請輸入您的員工姓名',
      notice4: '請輸入您的員工校驗碼',
      notice5: '請在設置服務器中輸入您的 Openid',
      notice6: '成功登錄',
      notice7: '用戶或密碼未分配',
      notice8: '員工或檢查代碼未分配',
      notice9: '請先登入'
    },
    mobile_scan: {
      notice1: '二維碼不存在',
      notice2: '編碼不存在',
      notice3: '服務器錯誤',
      notice4: '只有移動端可以掃描'
    },
    mobile_asn: {
      notice1: '到貨通知書列表',
      notice2: '你可以掃描到貨通知書的二維碼，也可以點擊到貨通知書，查看到貨通知書明細，進行操作',
      notice3: '供應商：',
      notice4: '總金額：',
      notice5: '狀態：',
      notice6: '到貨通知書明細',
      notice7: '需要掃描到貨通知書，來獲取到貨通知書明細，你可以掃描貨物碼，或者點擊你想要上架的貨物，來完成貨物上架的操作',
      notice8: '明細',
      notice9: '總金額：',
      notice10: '待上架數量：',
      notice11: '上架數量必須大於0',
      notice12: '上架成功',
      notice13: '請輸入庫位編碼'
    },
    mobile_dn: {
      notice1: '發貨單列表',
      notice2: '你可以掃描到發貨單的二維碼，也可以點擊發貨單，查看發貨單明細，進行操作',
      notice3: '客戶：',
      notice4: '總金額：',
      notice5: '狀態：',
      notice6: '發貨單明細',
      notice7: '發貨單明細，是所有的發貨單，掃描發貨單，可以查看具體發貨單的明細',
      notice8: '明細',
      notice9: '總金額：',
      notice10: '發貨單數量：',
      notice11: '所有的揀貨單明細都在這裡，你也可以掃描具體貨物，或者發貨單，來獲取要操作的揀貨單',
      notice12: '請輸入具體揀貨數量',
      notice13: '揀貨成功',
      notice14: '庫位名稱：',
      notice15: '待揀貨數量：'
    },
    mobile_goodsstock: {
      notice1: '庫存列表',
      notice2: '這裡可以看到所有的庫存信息，點擊可以直接查看庫位的庫存信息',
      notice3: '在手庫存：',
      notice4: '可被下單數量：'
    },
    mobile_binstock: {
      notice1: '庫位庫存',
      notice2: '這裡可以看到所有庫位的庫存信息，點擊可以直接庫位的庫存，進行移庫操作，也可以掃描貨物，查看所有的貨物存儲情況',
      notice3: '庫位編碼：',
      notice4: '存儲數量：',
      notice5: '請輸入庫位編碼',
      notice6: '移庫成功'
    },
    mobile_emptybin: {
      notice1: '空庫位列表',
      notice2: '這裡可以看到所有的空庫位',
      notice3: '庫位屬性：'
    },
    equipment: {
      notice1: '設備支持清單',
      notice2: '這里羅列了所有該APP支持的設備品牌和系統'
    },
    handcount: {
      notice1: '明細',
      notice2: '手動盤點',
      notice3: '現有庫存',
      notice4: '盤點數量',
      notice5: '確認結果',
      notice6: '確認盤點結果',
      notice7: '確認盤點成功',
      notice8: '這裡顯示需要盤點的貨物明細'
    },
    400: '錯誤請求(400)',
    401: '未取得授權(401)',
    403: '拒絕訪問(403)',
    404: '資源不存在(404)',
    405: '該功能被禁用(405)',
    408: '請求超時(408)',
    409: '數據衝突(409)',
    410: '資料已刪除(410)',
    500: '服務器錯誤(500)',
    501: '服務未實現(501)',
    502: '網絡錯誤(502)',
    503: '服務不可用(503)',
    504: '網絡超時(504)',
    505: 'HTTP版本不受支持(505)'
  },
  userGuide: {
    sign_in_required: '請先登入查看使用教程',
    sign_in_tip: '使用帳號登入後，系統會顯示符合目前角色的分步操作說明。'
  },
  about: {
    title: '關於本系統',
    subtitle: '版本與基本資訊',
    product: '系統名稱',
    version: '當前版本',
    vendor: '所屬單位',
    vendor_line: 'HIKROBOT 海康機器人',
    github_desc: '公司內部物料台帳與借用 / 轉銷系統',
    github_title: '專案說明',
    github_body: '本專案面向公司內部實驗室場景，提供物料台帳、借用歸還、押金審批與轉銷流程管理。未登入可查詢庫存；登入並經管理員確認後，可辦理借用、歸還、延期、轉銷及相關審批。',
    intro_title: '系統簡介',
    intro: '本系統用於實驗室物料的台帳管理與借用歸還，支援押金審批、延期提醒、轉銷申請等業務流程。未登入可查詢庫存；登入並經管理員確認後可辦理借用及相關業務。',
    features_title: '主要功能',
    feature_1: '物料台帳',
    feature_1_desc: '一物一碼建檔，依產品類型、名稱、序列號查詢與管理庫存狀態。',
    feature_2: '借用歸還',
    feature_2_desc: '透過掃描二維碼或手動輸入內容定位物料，完成借用、歸還驗收與署名掛帳。',
    feature_3: '押金審批',
    feature_3_desc: '展示收款碼、上傳付款截圖，經借用人確認與管理員審批後放行。',
    feature_4: '到期提醒',
    feature_4_desc: '應還日到期前與逾期期間發送郵件提醒，支援提交延期申請。',
    feature_5: '轉銷流程',
    feature_5_desc: '借用前/後均可發起轉銷，上傳證明材料，審批通過後更新物料狀態。',
    feature_6: '權限與審計',
    feature_6_desc: '用戶註冊審批、角色權限、操作日誌與郵箱發信留檔，便於追溯。',
    footer: 'HIKROBOT 海康機器人 · 實驗室物料借用系統 V1.0',
    update_title: '系統更新說明',
    update_today: '今日關閉',
    update_never: '不再提醒'
  }
}
