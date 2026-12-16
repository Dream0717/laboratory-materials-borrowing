// This is just an example,
// so you can safely delete all default props below

export default {
  failed: '操作失败',
  success: '操作成功',
  index: {
    operation: '操作手册',
    app_store: '商用授权',
    app_title: 'APP 名称',
    signin: '访问地址：',
    slogan: '宣传语',
    server: '请求地址',
    index_title: '实验室物料借用系统',
    webtitle: 'HIKROBOT 海康机器人--实验室物料借用系统',
    home: '首页',
    title: 'HIKROBOT',
    title_zh: '海康机器人',
    title_tip: '海康机器人首页',
    hide_menu: '收起菜单',
    api: 'API文档',
    translate: '更改语言',
    unread: '未读消息',
    login: '登入',
    register: '注册',
    login_tip: '使用 HikLink 账号与密码登录，系统按权限自动识别角色',
    register_tip: '注册申请',
    register_admin: '注册成为管理员',
    register_user: '注册成为用户',
    register_apply_tip: '提交后需上级审批通过方可登录使用',
    submit_apply: '提交申请',
    user_role: '职位',
    user_role_required: '请选择职位（销售/技术）',
    role_sales: '销售',
    role_technical: '技术',
    role_admin: '管理员',
    role_master: 'system',
    logout: '退出登入',
    user_login: '用户登入',
    admin_login: '管理员登入',
    return_to_login: '返回登入',
    user_center: '个人中心',
    change_user: '更改用户',
    view_my_openid: '查看我的OPENID',
    your_openid: '你的OPENID',
    contact_list: '最近联系人',
    chat_more: '更多历史消息',
    chat_no_more: '没有更多消息',
    chat_send: '发送',
    previous: '上一页',
    next: '下一页',
    admin_name: '管理员 HikLink 账号',
    password: '密码',
    confirm_password: '确认新密码',
    staff_name: 'HikLink 账号',
    staff_name_hint: '账户名请使用 HikLink 账号',
    real_name: '姓名',
    real_name_hint: '请输入真实姓名',
    cancel: '取消',
    close: '关闭',
    submit: '提交',
    download: '下载',
    updatetitle: '升级就绪',
    updatedesc: '版本已经升级准备就绪',
    update: '马上更新',
    chart: '报表',
    current_user: '当前用户'
  },
  menuItem: {
    dashboard: '报表中心',
    inbound: '收货管理',
    outbound: '发货管理',
    stock: '库存管理',
    stock_query: '库存查询',
    labborrow: '物料借用',
    register_approve: '注册审批',
    oplog: '操作日志',
    todo: '代办',
    suggestion: '建议',
    finance: '财务中心',
    goods: '产品信息',
    baseinfo: '基本设置',
    warehouse: '仓库设置',
    staff: '用户管理',
    email_system: '邮箱系统',
    about: '关于',
    driver: '司机管理',
    customerdn: '客户订单',
    supplierasn: '供应商订单',
    uploadcenter: '上传中心',
    downloadcenter: '下载中心',
    cloudwarehouse: '万仓互联'
  },
  labborrow: {
    catalog: '物料台账',
    inbound: '批量入库',
    scan: '扫码查询',
    myborrow: '我的借用',
    approve: '审批中心',
    profile: '个人中心',
    new_material: '新增物料',
    product_type: '产品类型',
    product_name: '产品名称',
    material_no: '物料号',
    material_no_tip: '物料号只与产品名称绑定，选择同名产品后自动带出',
    serial_no: '序列号',
    barcode: '业务二维码',
    barcode_tip: '二维码保存的内容不变，仍为产品名称与序列号拼接后去除符号的字符串（不含产品类型）',
    barcode_print_tip: '二维码内容仍为原业务识别字符串，可扫码读取',
    barcode_required: '请扫描或输入二维码内容',
    show_barcode: '查看二维码',
    stock_search: '搜索名称/序列号/二维码内容',
    batch_export_serials: '批量导出序列号',
    export_one_serial: '导出此序列号',
    export_selected_serials: '导出已选序列号',
    select_all_serials: '全选',
    selected_serials_count: '已选 {count} 项',
    no_serials_to_export: '暂无可导出的序列号',
    popup_blocked: '打印窗口被浏览器拦截，请允许弹出窗口后重试',
    valuation: '估值',
    deposit_amount: '应缴押金',
    location: '存放位置',
    remark: '备注',
    status: '状态',
    status_in_stock: '在实验室',
    status_pending_borrow: '被借用',
    status_borrowed: '被借用',
    status_maintenance: '报损/维修',
    status_pending_damage: '报损审批中',
    status_converted_to_damage: '已报损',
    borrow: '发起借用',
    borrow_created: '已创建借用单，请提交押金凭证',
    borrow_batch_created: '已创建 {count} 件借用申请，请提交押金凭证',
    batch_items: '共 {count} 件设备',
    batch_deposit_tip: '批量申请共 {count} 件，只需上传一次付款截图',
    batch_return_tip: '共 {count} 件借用中设备。扫码后自动跳到下一框；可留空表示本次不还，未扫的继续挂账。',
    batch_return_scan_hint: '扫码枪扫入后回车，自动跳到下一空框',
    batch_return_partial_tip: '已扫 {filled}/{total} 件，留空的本次不提交归还',
    batch_return_need_one: '请至少扫入一件要归还的序列号',
    batch_return_dup: '序列号重复：{code}',
    batch_return_partial_ok: '已提交 {done} 件归还，另有 {left} 件仍挂账',
    due_date: '归还日期',
    start_date: '使用开始日期',
    use_period: '使用时间',
    borrow_matter: '借用事宜',
    use_org: '使用单位',
    usage_purpose: '用途',
    equipment_demand: '设备需求',
    responsible_person: '责任人',
    borrower: '借用人员',
    borrower_changed_tip: '借用人员已改为非当前账号，提交后将提醒管理员注意',
    borrower_changed_badge: '借用人已改',
    add_to_cart: '加入购物车',
    cart: '借用购物车',
    cart_empty: '购物车为空',
    cart_added: '已加入购物车',
    cart_exists: '该设备已在购物车中',
    cart_submit: '提交借用申请',
    cart_clear: '清空',
    cart_count: '购物车({count})',
    apply_group: '申请组号',
    view_detail: '详情',
    batch_inbound: '批量入库建档',
    batch_inbound_tip: '填写一次产品信息后可连续增加序列号；序列号可留空自动生成',
    batch_no: '入库批次号',
    batch_no_hint: '可留空，系统自动生成',
    add_row: '增加序列号',
    batch_need_row: '请至少添加一条序列号',
    batch_ok: '成功入库 {count} 件',
    scan_tip: '支持扫码枪焦点输入二维码内容，或手动粘贴内容后查询',
    lookup: '查询物料',
    go_catalog: '打开台账',
    mine: '我的',
    all: '全部',
    submit_deposit: '提交押金',
    deposit_screenshot: '付款截图',
    deposit_choose_file: '选择付款截图文件',
    deposit_paste_hint: '点击此处后按 Ctrl+V 粘贴图片，或点右侧文件夹选择图片',
    deposit_payer: '付款人',
    deposit_pay_time: '付款时间',
    deposit_pay_account: '付款账号/单号',
    deposit_confirm: '我已核对截图与付款信息，确认无误',
    uploaded: '已上传',
    ocr_hint: '请核对付款信息后提交',
    ocr_no_data_hint: '付款截图已上传，但 OCR 未识别到可用信息。请人工核对并填写付款信息，截图仍可提交审核。',
    deposit_upload_failed: '截图上传失败，请检查网络后重试',
    request_return: '扫码归还',
    request_return_tip: '请输入序列号确认后提交归还申请',
    extend: '延期',
    extend_ok: '延期成功',
    cancel: '取消',
    pending_approve: '待审批',
    pending_return: '待验收',
    pass: '通过',
    reject: '驳回',
    approve_remark: '审批意见',
    confirm_return: '确认归还',
    confirm_return_tip: '确认验收后可填写退还押金金额（多件时默认显示合计）',
    refund_amount: '退还金额',
    confirm_refund_received: '确认押金已到账',
    confirm_refund_received_tip: '管理员已退还押金，请核对下方明细后确认到账。',
    confirm_refund_received_ok: '已确认押金到账',
    current_user: '当前用户',
    stat_material: '物料总数',
    stat_in_stock: '在库',
    stat_borrowed: '借用中',
    stat_my_borrowed: '我借出的',
    stat_pending: '待审批',
    stat_overdue: '已逾期',
    borrow_status_pending_deposit: '待提交押金',
    admin_pending_deposit: '未提交押金',
    login_to_borrow: '登录后可借用',
    borrow_status_pending_approve: '待审批',
    borrow_status_borrowed: '借用中',
    borrow_status_pending_return: '待验收归还',
    borrow_status_returned: '已归还',
    borrow_status_rejected: '已驳回',
    borrow_status_cancelled: '已取消',
    suggestion_submit: '提交建议',
    suggestion_content: '建议内容',
    suggestion_submitter: '提交人',
    suggestion_required: '请填写建议内容',
    suggestion_failed: '建议提交失败',
    todo_pending: '待办',
    todo_done: '已办理',
    todo_complete: '意见反馈',
    todo_complete_tip: '可填写办理备注（可选）',
    todo_handler: '办理人',
    todo_handled_time: '办理时间'
    ,damage: '报损'
    ,damage_admin: '报损审批'
    ,damage_from_borrow: '借用报损'
    ,damage_pick_item: '选择要报损的设备'
    ,damage_reason: '报损原因'
    ,damage_reason_required: '请填写报损原因'
    ,damage_no_attachment_tip: '报损无需上传附件'
    ,damage_submitted: '报损申请已提交'
    ,damage_reviewed: '报损审批已处理'
    ,damage_approve: '通过'
    ,damage_reject: '驳回'
    ,resale: '转销申请'
    ,resale_admin: '转销审批'
    ,resale_submit: '提交转销申请'
    ,resale_material: '选择在库物料'
    ,resale_borrow: '从本人借用中申请转销'
    ,resale_borrow_hint: '借用单转销时选择对应借用单'
    ,resale_reason: '申请原因'
    ,resale_attachment: '附件（PDF、图片、Excel、TXT、DOCX）'
    ,resale_approve: '通过'
    ,resale_reject: '驳回'
    ,resale_processed: '已处理'
    ,resale_submitted: '转销申请已提交'
    ,resale_reviewed: '转销审批已处理'
    ,payment_code_tip: '请使用收款码缴纳押金'
    ,extend_pending: '延期审批中'
    ,extend_apply: '延期申请'
    ,extend_apply_message: '请输入延期天数，提交后由管理员审批。'
    ,extend_days: '延期天数'
    ,extend_invalid: '延期天数应为1至365天'
    ,extend_submitted: '延期申请已提交，等待管理员审批'
    ,serial_invalid: '序列号不属于当前借用中的物料'
    ,attachment_reading: '正在读取附件…'
    ,attachment_unsupported: '此格式暂不支持在线预览，请下载附件查看。'
    ,attachment_failed: '附件读取失败，请下载后查看。'
    ,edit_deposit: '改押金'
    ,material_id: '物料ID'
    ,reason: '原因'
    ,fill_type_name: '请填写产品类型与产品名称'
    ,choose_due_date: '请选择归还日期'
    ,fill_borrow_required: '请完整填写借用事宜、使用单位、用途、责任人'
    ,due_return_date: '应还日期'
    ,product_type_short: '类型'
    ,profile_updated: '个人资料已更新'
    ,password_mismatch: '两次密码不一致'
    ,material_info: '物料信息'
    ,save_profile: '保存个人资料'
    ,new_password: '新密码（留空不改）'
    ,account_settings: '账号设置'
    ,email_hint: '请填写HikLink外部邮箱'
    ,email: '邮箱'
    ,no: '否'
    ,yes: '是'
    ,email_test: '发送测试邮件'
    ,email_missing: '仍缺项'
    ,email_command: '定时命令'
    ,email_rule: '提醒规则'
    ,email_sender: '发件账号'
    ,email_configured: 'SMTP 已配置'
    ,email_system_tip: 'SMTP 仅用于系统发信（到期提醒/测试邮件）。发件账号是邮箱地址，密码是邮箱授权码，不是本系统登录账号。发出的邮件会在本页留档，仅 system 可查看。'
    ,email_system: '邮箱提醒系统'
    ,staff_id: '员工编号'
    ,openid: '租户标识'
    ,payment_code_alt: '收款码'
    ,extend_processed: '延期审批已处理'
    ,extend_reject: '驳回延期'
    ,extend_agree: '同意延期'
    ,extend_approve_tab: '延期审批'
    ,confirm_password: '确认密码'
    ,print_barcode: '打印二维码'
    ,add_serial: '增加序列号'
    ,serial_n: '序列号 {n}'
    ,location_lab: '实验室'
    ,location_virtual: '虚拟库'
    ,no_materials: '暂无可借物料'
    ,load_stock_failed: '库存加载失败，请刷新重试'
    ,load_borrow_failed: '借用记录加载失败，请刷新重试'
    ,return_pass_remark: '验收通过'
    ,approve_note: '审批备注'
    ,deposit_ratio: '押金比例'
    ,deposit_ratio_pct: '押金比例(%)'
    ,deposit_auto: '押金金额(自动计算)'
    ,edit_deposit_ratio: '按比例修改押金'
    ,face_price: '面价'
    ,sync_deposit_by_ratio: '按当前押金比例同步该类全部押金'
    ,save: '保存'
    ,apply_reason: '申请原因'
    ,submit_apply: '提交申请'
    ,serial_colon: '序列号'
    ,mine_only: '仅看我的'
    ,resale_status_pending: '待审批'
    ,resale_status_approved: '已通过'
    ,resale_status_rejected: '已驳回'
    ,resale_status_processed: '已处理'
    ,email_test_tip: '请输入测试收件人邮箱，用于验证系统能否正常发信。'
    ,email_test_to: '测试收件人邮箱'
    ,email_test_to_required: '请填写测试收件人邮箱'
    ,borrow_detail: '借用详情'
    ,resale_direct: '直接转销'
    ,resale_from_borrow: '借用转销'
    ,resale_source: '转销来源'
    ,resale_pick_item: '选择要转销的设备'
    ,customer_name: '客户名称'
    ,customer_name_required: '请填写客户名称'
    ,resale_attachment_required: '请上传至少一个附件'
    ,rename_apply: '更改用户名'
    ,rename_tip: '更改用户名需提交申请，由上级审批通过后生效。邮箱与密码可直接修改。'
    ,new_username: '新用户名'
    ,new_username_required: '请填写新用户名'
    ,submit_rename: '提交改名申请'
    ,rename_submitted: '改名申请已提交'

  },
  contact: '立即沟通',
  sendmessage: '给他发一条消息',
  send: '发送',
  nomoremessage: '没有更多消息',
  loadmore: '加载更多',
  new: '新增',
  newtip: '新增一条数据',
  refresh: '刷新',
  refreshtip: '刷新所有数据',
  edit: '编辑这条数据',
  confirmedit: '确认编辑数据',
  canceledit: '取消编辑数据',
  delete: '删除这条数据',
  deletetip: '此操作不可逆。',
  confirmdelete: '确认删除数据',
  canceldelete: '取消删除数据',
  download: '下载',
  downloadtip: '下载所有数据',
  frombin: '从库位',
  movetobin: '移库',
  putaway: '上架',
  cyclecount: '动态盘点',
  cyclecountrecorder: '盘点记录',
  search: '关键字搜索',
  creater: '创建人',
  createtime: '创建时间',
  updatetime: '更新时间',
  action: '操作',
  previous: '上一页',
  next: '下一页',
  no_data: '没有更多数据',
  submit: '确认',
  attachment: '附件',
  no_data: '暂无数据',
  no_match: '没有匹配的数据',
  download_blocked: '浏览器禁止了文件下载',
  created: '创建成功',
  updated: '修改成功',
  cancel: '取消',
  close: '关闭',
  estimate: '预估运费',
  downloadasnlist: '下载列表',
  downloadasndetail: '下载明细',
  downloadasnlisttip: '下载到货通知书列表',
  downloadasndetailtip: '下载到货通知书明细',
  printthisasn: '查看到货通知书',
  confirmdelivery: '确认已经到货',
  finishloading: '确认卸货完成',
  confirmsorted: '确认分拣完成',
  downloaddnlist: '下载列表',
  downloaddndetail: '下载明细',
  downloaddnlisttip: '下载发货单列表',
  downloaddndetailtip: '下载发货单明细',
  release: '匹配订单',
  releaseallorder: '全部生成拣货单',
  releaseorder: '生成拣货单',
  print: '打印拣货单',
  printthisdn: '查看和打印发货单',
  confirmorder: '确认订单',
  confirmpicked: '确认拣货完成',
  dispatch: '装车发货',
  deletebackorder: '删除欠货订单',
  confirminventoryresults: '确认盘点结果',
  baseinfo: {
    company_info: '公司信息',
    supplier: '供应商',
    customer: '客户',
    view_company: {
      company_name: '公司名称',
      company_city: '所在城市',
      company_address: '地址',
      company_contact: '联系方式',
      company_manager: '负责人',
      error1: '请输入公司名称',
      error2: '请输入公司所在城市',
      error3: '请输入公司地址',
      error4: '请输入公司联系人',
      error5: '请输入公司负责人'
    },
    view_supplier: {
      supplier_name: '供应商名称',
      supplier_city: '所在城市',
      supplier_address: '地址',
      supplier_contact: '联系方式',
      supplier_manager: '负责人',
      supplier_level: '供应商等级',
      error1: '请输入供应商名称',
      error2: '请输入供应商所在城市',
      error3: '请输入供应商地址',
      error4: '请输入联系方式',
      error5: '请输入供应商负责人',
      error6: '请输入供应商级别'
    },
    view_customer: {
      customer_name: '客户名称',
      customer_city: '所在城市',
      customer_address: '地址',
      customer_contact: '联系方式',
      customer_manager: '负责人',
      customer_level: '客户等级',
      error1: '请输入客户名称',
      error2: '请输入客户所在城市',
      error3: '请输入客户地址',
      error4: '请输入联系人',
      error5: '请输入客户经理',
      error6: '请输入客户级别'
    }
  },
  dashboards: {
    outbound_statements: '出库报表',
    inbound_statements: '收货报表',
    inbound_and_outbound_statements: '收发货报表',
    total_sales: '总销量',
    category_sales_ranking: '品类销量排名',
    sales_volume_ranking: '销售额排名',
    sales_volumes_ranking: '销售数量排名',
    total_receipts: '总收货量',
    category_receipt_ranking: '品类收货排名',
    receiving_quantity_ranking: '收货数量排名',
    Receiving_amount_ranking: '收货额排名',
    view_tradelist: {
      mode_code: '交易方式',
      bin_name: '库位名称',
      goods_code: '商品编码',
      goods_qty: '现有数量',
      creater: '创建人',
      update_time: '更新时间',
      create_time: '创建时间',
      inbound: '收货',
      outbound: '发货'
    }
  },
  finance: {
    capital: '固定资产',
    freight: '运费管理',
    view_capital: {
      capital_name: '固定资产名称',
      capital_qty: '数量',
      capital_cost: '金额',
      error1: '请输入资产名称',
      error2: '资产数量必须大于0',
      error3: '资产金额必须大于0'
    },
    view_freight: {
      transportation_supplier: '承运商',
      send_city: '始发城市',
      receiver_city: '到货城市',
      weight_fee: '单公斤运费',
      volume_fee: '单立方米运费',
      min_payment: '最小运费',
      error1: '请输入承运商',
      error2: '请输入发送城市',
      error3: '请输入接收城市',
      error4: '单公斤运费用必须大于0',
      error5: '单立方米运费用必须大于0',
      error6: '最小运费必须大于0'
    }
  },
  driver: {
    driver: '司机管理',
    dispatchlist: '提货记录',
    error1: '请输入司机姓名',
    error2: '请输入车牌号',
    error3: '请输入联系人',
    view_driver: {
      driver_name: '司机姓名',
      license_plate: '车牌号',
      contact: '联系方式'
    },
    view_dispatch: {
      driver_name: '司机姓名',
      dn_code: '提货订单号',
      contact: '联系方式'
    }
  },
  upload_center: {
    initializeupload: '初始化上传',
    uploadfiles: '上传文件',
    upload: '上传',
    uploadcustomerfile: '上传客户清单',
    uploadgoodslistfile: '上传商品表格清单',
    uploadsupplierfile: '上传供应商清单',
    downloadgoodstemplate: '下载商品模板',
    downloadcustomertemplate: '下载客户模板',
    downloadsuppliertemplate: '下载供应商模板',
    addupload: '新增上传'
  },
  download_center: {
    createTime: '创建时间',
    reset: '重置',
    start: '开始',
    end: '结束'
  },
  community_mall: {
    communitymall: '社区商城'
  },
  goods: {
    goods_list: '产品信息',
    unit: '商品单位',
    class: '商品类别',
    color: '商品颜色',
    brand: '商品品牌',
    shape: '商品形状',
    specs: '商品规格',
    origin: '商品产地',
    view_goodslist: {
      goods_code: '商品编码',
      goods_desc: '商品描述',
      goods_name: '商品名称',
      goods_supplier: '供应商',
      goods_weight: '商品重量(单位:克)',
      goods_w: '商品长度(单位:毫米)',
      goods_d: '商品宽度(单位:毫米)',
      goods_h: '商品高度(单位:毫米)',
      unit_volume: '最小单位体积',
      goods_unit: '商品单位',
      goods_class: '商品类别',
      goods_brand: '商品品牌',
      goods_color: '商品颜色',
      goods_shape: '商品形状',
      goods_specs: '商品规格',
      goods_origin: '商品产地',
      goods_cost: '商品成本',
      goods_price: '商品价格',
      print_goods_label: '打印商品标签',
      error1: '请输入商品编码',
      error2: '请输入商品描述',
      error3: '请输入商品的供应商',
      error4: '商品重量必须大于0',
      error5: '商品长度必须大于0',
      error6: '商品宽度必须大于0',
      error7: '商品高度必须大于0',
      error8: '请输入商品成本',
      error9: '请输入商品价格'
    },
    view_unit: {
      goods_unit: '商品单位',
      error1: '请输入商品单位'
    },
    view_class: {
      goods_class: '商品类别',
      error1: '请输入商品类别'
    },
    view_color: {
      goods_color: '商品颜色',
      error1: '请输入商品颜色'
    },
    view_brand: {
      goods_brand: '商品品牌',
      error1: '请输入商品品牌'
    },
    view_shape: {
      goods_shape: '商品形状',
      error1: '请输入商品形状'
    },
    view_specs: {
      goods_specs: '商品规格',
      error1: '请输入商品规格'
    },
    view_origin: {
      goods_origin: '商品产地',
      error1: '请输入商品产地'
    }
  },
  inbound: {
    asn: '到货通知书',
    predeliverystock: '待到货',
    preloadstock: '待卸货',
    presortstock: '待分拣',
    sortstock: '已分拣',
    shortage: '来货短少',
    more: '多到货',
    asnfinish: '收货明细',
    asndone: '收货完成',
    view_sortstock: {
      error1: '请输入数量，数量必须大于0'
    },
    view_asn: {
      asn_code: '到货通知书单号',
      asn_status: '到货通知书状态',
      goods_qty: '到货通知书数量',
      goods_actual_qty: '实际到货数量',
      goods_shortage_qty: '到货短少数量',
      goods_more_qty: '多到货数量',
      goods_damage_qty: '到货破损数量',
      presortstock: '待分拣数量',
      sorted_qty: '已入库数量',
      total_weight: '总重量(单位:千克)',
      total_volume: '总体积(单位:立方米)'
    }
  },
  outbound: {
    dn: '发货单',
    freshorder: '预发货单',
    neworder: '新发货单',
    backorder: '欠货订单',
    pickstock: '待拣货',
    pickedstock: '已拣货',
    pickinglist: '拣货单明细',
    shippedstock: '已发货',
    received: '已签收',
    pod: '签收回单',
    view_dn: {
      dn_code: '发货单号',
      dn_status: '发货单状态',
      goods_qty: '订单数量',
      intransit_qty: '已发货数量',
      delivery_actual_qty: '实际到货数量',
      delivery_shortage_qty: '到货短少',
      delivery_more_qty: '多到货',
      delivery_damage_qty: '到货破损',
      total_weight: '总重量(单位:千克)',
      total_volume: '总体积(单位:立方米)',
      customer: '客户'
    }
  },
  staff: {
    staff: '员工列表',
    check_code: '验证码',
    view_staff: {
      staff_name: 'HikLink 账号',
      staff_name_hint: '账户名请使用 HikLink 账号',
      real_name: '姓名',
      staff_type: '职位',
      error1: '请输入 HikLink 账号',
      error2: '请选择职位',
      error3: '请输入姓名',
      lock: '锁定',
      unlock: '解锁',
      role_master: 'system',
      role_admin: '管理员',
      role_sales: '销售',
      role_technical: '技术'
    }
  },
  stock: {
    stocklist: '库存信息',
    stockbinlist: '库位列表',
    emptybin: '空库位',
    occupiedbin: '有货库位',
    view_stocklist: {
      goods_code: '产品编码',
      goods_desc: '产品描述',
      goods_qty: '总数量',
      onhand_stock: '现有数量',
      can_order_stock: '可被下单数量',
      ordered_stock: '已被下单数量',
      inspect_stock: '质检数量',
      hold_stock: '锁货数量',
      damage_stock: '报损数量',
      asn_stock: '到货通知书数量',
      dn_stock: '发货单数量',
      pre_load_stock: '待卸货数量',
      pre_sort_stock: '待分拣数量',
      sorted_stock: '已分拣数量',
      pick_stock: '待拣货数量',
      picked_stock: '已拣货数量',
      back_order_stock: '欠货数量',
      on_hand_inventory: '现有库存',
      history_inventory: '当时库存',
      physical_inventory: '盘点数量',
      difference: '差异',
      cyclecount: '动态盘点',
      recyclecount: '复盘',
      downloadcyclecount: '盘点表',
      cyclecountresult: '确认结果',
      cyclecounttip: '生成动态盘点表',
      recyclecounttip: '生成复盘盘点表',
      downloadcyclecounttip: '下载盘点表',
      cyclecountresulttip: '确认盘点结果',
      daychoice: '日期选择',
      daychoicetip: '选择对应日期的盘点表',
      error1: '计数数量必须大于0',
      dateerror: '选择的日期不正确'
    }
  },
  Settings: {
    index: '设置',
    server: '服务器',
    equipment: '设备支持'
  },
  warehouse: {
    warehouse: '仓库设置',
    binset: '库位设置',
    binsize: '库位尺寸',
    property: '库位属性',
    printbin: '打印库位标签',
    view_warehouseset: {
      error1: '请输入仓库名称',
      error2: '请输入仓库所在城市',
      error3: '请输入仓库地址',
      error4: '请输入仓库联系方式',
      error5: '请输入仓库的负责人'
    },
    view_warehouse: {
      warehouse_name: '仓库名称',
      warehouse_city: '所在城市',
      warehouse_address: '地址',
      warehouse_contact: '联系方式',
      warehouse_manager: '负责人',
      square_measure: '可用面积',
      city_search: '城市搜索',
      publish_warehouse: '发布仓库',
      Nopublish_warehouse: '撤回仓库发布'
    },
    view_binset: {
      bin_name: '库位名称',
      bin_size: '库位尺寸',
      bin_property: '库位属性',
      empty_label: '空库位标识',
      error1: '请输入库位名称',
      error2: '请输入库位尺寸',
      error3: '请输入库位属性'
    },
    view_binsize: {
      bin_size: '库位尺寸',
      bin_size_w: '库位长度(单位:毫米)',
      bin_size_d: '库位宽度(单位:毫米)',
      bin_size_h: '库位高度(单位:毫米)',
      error1: '请输入库位尺寸',
      error2: '库位长度必须大于0',
      error3: '库位宽度必须大于0',
      error4: '库位高度必须大于0'
    },
    view_property: {
      bin_property: '库位属性'
    }
  },
  scan: {
    scan: '扫描',
    scan_asn: 'ASN查询',
    scan_dn: 'DN查询',
    scan_sorting: '分拣',
    scan_uptobin: '上架',
    scan_picking: '拣货',
    scan_shipping: '装车发货',
    scan_movetobin: '移库',
    scan_inventory: '盘点',
    scan_goodsquery: '货物查询',
    scan_locationquery: '库位查询',
    scan_goods_code: '商品编码',
    scan_bin_name: '库位名称',
    scan_goods_label: '商品标签',
    scan_goods_label_error: '商品标签不存在',
    view_binmove: {
      old_bin_name: '原库位名称',
      new_bin_name: '新库位名称',
      qty: '移库数量',
      qty_error: '移库数量不得大于现有数量'
    },
    view_upToBin: {
      goods_actual_qty: '实际到货数量',
      scan_qty: '已扫描数量',
      scan_qty_error: '扫描数量不得大于到货数量'
    },
    view_picking: {
      order_qty: '订单数量',
      picking_qty: '拣货数量',
      picking_qty_error: '拣货数量不得大于订单数量'
    },
    view_shipping: {
      shipping_code: '发货单号',
      driver_info: '司机信息',
      license_plate_number: '车牌号',
      name: '姓名',
      contact_info: '联系方式'
    }
  },
  handcount: {
    handcount: '单项盘点',
    handcountrecorder: '单项盘点记录',
    update_time: '盘点时间'
  },
  notice: {
    valerror: '请输入正确的值',
    unknow_error: '未知错误',
    network_error: '网络异常',
    cyclecounterror: '没有数据',
    userererror: '用户名已存在',
    capitalerror: '固定资产名称已存在',
    valuenullerror: '请填写完整数据',
    loginerror: '请先登录',
    detail: '明细',
    goodserror: {
      goods_listerror: '商品编码已存在',
      goods_uniterror: '商品单位已存在',
      goods_classerror: '商品类别已存在',
      goods_colorerror: '商品颜色已存在',
      goods_branderror: '商品品牌已存在',
      goods_shapeerror: '商品形状已存在',
      goods_specserror: '商品规格已存在',
      goods_originerror: '商品产地已存在'
    },
    baseinfoerror: {
      companyerror: '公司名称已存在',
      customererror: '客户名称已存在',
      suppliererror: '供应商名称已存在'
    },
    warehouseerror: {
      binseterror: '库位名称已存在',
      binsizeerror: '库位尺寸已存在'
    },
    mobile_userlogin: {
      notice1: '请输入管理员 HikLink 账号',
      notice2: '请输入管理员密码',
      notice3: '请输入 HikLink 账号',
      notice4: '请输入员工校验码',
      notice5: '请在设置中填写服务器 Openid',
      notice6: '登录成功',
      notice7: '用户名或密码不匹配',
      notice8: '员工账号或校验码不匹配',
      notice9: '请先登录'
    },
    mobile_scan: {
      notice1: '二维码不存在',
      notice2: '编码不存在',
      notice3: '服务器错误',
      notice4: '只有移动端可以扫描'
    },
    mobile_asn: {
      notice1: '到货通知书列表',
      notice2: '你可以扫描到货通知书的二维码，也可以点击到货通知书，查看到货通知书明细，进行操作',
      notice3: '供应商：',
      notice4: '总金额：',
      notice5: '状态：',
      notice6: '到货通知书明细',
      notice7: '需要扫描到货通知书，来获取到货通知书明细，你可以扫描货物码，或者点击你想要上架的货物，来完成货物上架的操作',
      notice8: '明细',
      notice9: '总金额：',
      notice10: '待上架数量：',
      notice11: '上架数量必须大于0',
      notice12: '上架成功',
      notice13: '请输入库位编码'
    },
    mobile_dn: {
      notice1: '发货单列表',
      notice2: '你可以扫描到发货单的二维码，也可以点击发货单，查看发货单明细，进行操作',
      notice3: '客户：',
      notice4: '总金额：',
      notice5: '状态：',
      notice6: '发货单明细',
      notice7: '发货单明细，是所有的发货单，扫描发货单，可以查看具体发货单的明细',
      notice8: '明细',
      notice9: '总金额：',
      notice10: '发货单数量：',
      notice11: '所有的拣货单明细都在这里，你也可以扫描具体货物，或者发货单，来获取要操作的拣货单',
      notice12: '请输入具体拣货数量',
      notice13: '拣货成功',
      notice14: '库位名称：',
      notice15: '待拣货数量：'
    },
    mobile_goodsstock: {
      notice1: '库存列表',
      notice2: '这里可以看到所有的库存信息，点击可以直接查看库位的库存信息',
      notice3: '在手库存：',
      notice4: '可被下单数量：'
    },
    mobile_binstock: {
      notice1: '库位库存',
      notice2: '这里可以看到所有库位的库存信息，点击可以直接库位的库存，进行移库操作，也可以扫描货物，查看所有的货物存储情况',
      notice3: '库位编码：',
      notice4: '存储数量：',
      notice5: '请输入库位编码',
      notice6: '移库成功'
    },
    mobile_emptybin: {
      notice1: '空库位列表',
      notice2: '这里可以看到所有的空库位',
      notice3: '库位属性：'
    },
    equipment: {
      notice1: '设备支持清单',
      notice2: '这里罗列了所有该APP支持的设备品牌和系统'
    },
    handcount: {
      notice1: '明细',
      notice2: '手动盘点',
      notice3: '现有库存',
      notice4: '盘点数量',
      notice5: '确认结果',
      notice6: '确认盘点结果',
      notice7: '确认盘点成功',
      notice8: '这里显示需要盘点的货物明细'
    },
    400: '错误请求(400)',
    401: '未取得授权(401)',
    403: '拒绝访问(403)',
    404: '资源不存在(404)',
    405: '该功能被禁用(405)',
    408: '请求超时(408)',
    409: '数据冲突(409)',
    410: '数据已删除(410)',
    500: '服务器错误(500)',
    501: '服务未实现(501)',
    502: '网络错误(502)',
    503: '服务不可用(503)',
    504: '网络超时(504)',
    505: 'HTTP版本不受支持(505)'
  },
  about: {
    title: '关于本系统',
    subtitle: '版本与基本信息',
    product: '系统名称',
    version: '当前版本',
    vendor: '所属单位',
    vendor_line: 'HIKROBOT 海康机器人',
    github_desc: '公司内部物料台账与借用 / 转销系统',
    github_title: '项目说明',
    github_body: '本项目面向公司内部实验室场景，提供物料台账、借用归还、押金审批与转销流程管理。未登录可查询库存；登录并经管理员确认后，可办理借用、归还、延期、转销及相关审批。',
    intro_title: '系统简介',
    intro: '本系统用于实验室物料的台账管理与借用归还，支持押金审批、延期提醒、转销申请等业务流程。未登录可查询库存；登录并经管理员确认后可办理借用及相关业务。',
    features_title: '主要功能',
    feature_1: '物料台账',
    feature_1_desc: '一物一码建档，按产品类型、名称、序列号查询与管理库存状态。',
    feature_2: '借用归还',
    feature_2_desc: '通过扫描二维码或手动输入内容定位物料，完成借用、归还验收与署名挂账。',
    feature_3: '押金审批',
    feature_3_desc: '展示收款码、上传付款截图，经借用人确认与管理员审批后放行。',
    feature_4: '到期提醒',
    feature_4_desc: '应还日到期前与逾期期内发送邮件提醒，支持提交延期申请。',
    feature_5: '转销流程',
    feature_5_desc: '借用前/后均可发起转销，上传证明材料，审批通过后更新物料状态。',
    feature_6: '权限与审计',
    feature_6_desc: '用户注册审批、角色权限、操作日志与邮箱发信留档，便于追溯。',
    footer: 'HIKROBOT 海康机器人 · 实验室物料借用系统 V1.0',
    update_title: '系统更新说明',
    update_today: '今日关闭',
    update_never: '不再提醒'
  }
}
