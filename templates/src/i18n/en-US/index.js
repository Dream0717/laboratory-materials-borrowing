// This is just an example,
// so you can safely delete all default props below

export default {
  failed: 'Action failed',
  success: 'Action was successful',
  index: {
    operation: 'Operation Docs',
    app_store: 'Commercial License',
    signin: 'Access address:',
    app_title: 'APP Title',
    slogan: 'Slogan',
    server: 'Request Baseurl',
    index_title: 'Laboratory Materials Borrowing System',
    webtitle: 'HIKROBOT--Laboratory Materials Borrowing System',
    home: 'Home',
    title: 'HIKROBOT',
    title_zh: 'HikRobot',
    title_tip: 'HIKROBOT Home',
    hide_menu: 'Hide Menu',
    api: 'API DOCS',
    translate: 'Choose Language',
    unread: 'Unread Message',
    login: 'Login',
    register: 'Register',
    login_tip: 'Sign in with HikLink account; role is detected automatically',
    register_tip: 'Registration Request',
    register_admin: 'Register as Admin',
    register_user: 'Register as User',
    register_apply_tip: 'Login is available after supervisor approval',
    submit_apply: 'Submit Application',
    user_role: 'Role',
    user_role_required: 'Please select a role (Sales/Technical)',
    role_sales: 'Sales',
    role_technical: 'Technical',
    role_admin: 'Admin',
    role_master: 'system',
    logout: 'Logout',
    user_login: 'User Login',
    admin_login: 'Admin Login',
    return_to_login: 'Return To Login Page',
    user_center: 'User Center',
    change_user: 'Change User',
    view_my_openid: 'View My OPENID',
    your_openid: 'Your OPENID',
    contact_list: 'Recent Contact',
    chat_more: 'Load More',
    chat_no_more: 'No More Message',
    chat_send: 'Send',
    previous: 'Previous',
    next: 'Next',
    admin_name: 'Admin HikLink Account',
    password: 'Password',
    confirm_password: 'Confirm password',
    staff_name: 'HikLink Account',
    staff_name_hint: 'Please use HikLink account as username',
    real_name: 'Real Name',
    real_name_hint: 'Please enter real name',
    cancel: 'Cancel',
    close: 'Close',
    submit: 'Submit',
    download: 'Download',
    updatetitle: 'Update Ready',
    updatedesc: 'Version Can Update Now',
    update: 'Update Now',
    chart: ' Chart',
    current_user: 'Current User'
  },
  Settings: {
    index: 'Settings',
    server: 'Server',
    equipment: 'Equipment Support'
  },
  menuItem: {
    dashboard: 'Dashboard',
    inbound: 'Inbound',
    outbound: 'Outbound',
    stock: 'Inventory',
    stock_query: 'Stock Query',
    labborrow: 'Lab Borrow',
    register_approve: 'Registration Approve',
    oplog: 'Operation Logs',
    todo: 'To-Do',
    suggestion: 'Suggestions',
    product_demands: 'Product Requests',
    finance: 'Finance',
    goods: 'GoodsList',
    baseinfo: 'Base Info',
    warehouse: 'Warehouse',
    staff: 'Staff',
    email_system: 'Email System',
    user_guide: 'User Guide',
    about: 'About',
    driver: 'Driver',
    customerdn: 'Customer DN',
    supplierasn: 'Supplieer ASN',
    uploadcenter: 'Upload Center',
    downloadcenter: 'Download Center',
    cloudwarehouse: 'Warehouse Interconnection'
  },
  labborrow: {
    catalog: 'Material Ledger',
    inbound: 'Batch Inbound',
    scan: 'Scan Lookup',
    myborrow: 'My Borrows',
    approve: 'Approvals',
    profile: 'Profile',
    new_material: 'New Material',
    product_type: 'Product Type',
    product_name: 'Product Name',
    material_no: 'Material No.',
    material_no_tip: 'Material number is tied to product name and auto-fills for the same name',
    serial_no: 'Serial No',
    barcode: 'QR Code',
    barcode_tip: 'The QR code keeps the existing payload: product name and serial joined together with symbols removed. Product type is excluded.',
    barcode_print_tip: 'The QR code contains the existing product identification text and can be read by a scanner.',
    barcode_required: 'Scan or enter the QR code contents',
    show_barcode: 'View QR Code',
    stock_search: 'Search name / serial / QR code contents',
    batch_export_serials: 'Batch Export Serials',
    export_one_serial: 'Export This Serial',
    export_selected_serials: 'Export Selected Serials',
    select_all_serials: 'Select All',
    selected_serials_count: '{count} selected',
    no_serials_to_export: 'No serial numbers to export',
    popup_blocked: 'The print window was blocked. Allow pop-ups and try again.',
    valuation: 'Valuation',
    deposit_amount: 'Deposit',
    location: 'Location',
    remark: 'Remark',
    status: 'Status',
    status_in_stock: 'In Stock',
    status_pending_borrow: 'Pending',
    status_borrowed: 'Borrowed',
    status_maintenance: 'Maintenance',
    status_pending_damage: 'Damage Pending',
    status_converted_to_damage: 'Written Off',
    borrow: 'Borrow',
    borrow_created: 'Borrow created, please submit deposit',
    borrow_batch_created: 'Created {count} borrow requests, please submit deposit',
    batch_items: '{count} devices',
    batch_deposit_tip: 'Batch request has {count} items; upload payment screenshot once',
    batch_return_tip: '{count} borrowed device(s). After scan, focus moves to the next box; leave blank to keep on account.',
    batch_return_scan_hint: 'Scan then Enter to jump to the next empty box',
    batch_return_partial_tip: 'Scanned {filled}/{total}; blank rows stay borrowed',
    batch_return_need_one: 'Scan at least one serial to return',
    batch_return_dup: 'Duplicate serial: {code}',
    batch_return_partial_ok: 'Submitted {done} return(s); {left} still on account',
    due_date: 'Return Date',
    start_date: 'Start Date',
    use_period: 'Use Period',
    borrow_matter: 'Matter',
    use_org: 'Use Organization',
    usage_purpose: 'Purpose',
    equipment_demand: 'Equipment Demand',
    responsible_person: 'Responsible Person',
    borrower: 'Borrower',
    borrower_changed_tip: 'Borrower differs from current account; admin will be reminded',
    borrower_changed_badge: 'Borrower changed',
    add_to_cart: 'Add to Cart',
    cart: 'Borrow Cart',
    cart_empty: 'Cart is empty',
    cart_added: 'Added to cart',
    cart_exists: 'Already in cart',
    cart_submit: 'Submit Borrow Request',
    cart_clear: 'Clear',
    cart_count: 'Cart({count})',
    apply_group: 'Apply Group',
    view_detail: 'Detail',
    batch_inbound: 'Batch Inbound',
    batch_inbound_tip: 'Fill product once, then add serials; empty serial auto-generates',
    batch_no: 'Batch No',
    batch_no_hint: 'Optional, auto generated if empty',
    add_row: 'Add Row',
    batch_need_row: 'Please fill at least one complete row',
    batch_ok: 'Inbound {count} items',
    scan_tip: 'Use a scanner or paste the QR code contents',
    lookup: 'Lookup',
    go_catalog: 'Open Ledger',
    mine: 'Mine',
    all: 'All',
    submit_deposit: 'Submit Deposit',
    deposit_screenshot: 'Payment Screenshot',
    deposit_choose_file: 'Choose payment screenshot',
    deposit_paste_hint: 'Click here and press Ctrl+V to paste an image, or use the folder button',
    deposit_payer: 'Payer',
    deposit_pay_time: 'Pay Time',
    deposit_pay_account: 'Pay Account / Ref',
    deposit_confirm: 'I confirm payment info is correct',
    uploaded: 'Uploaded',
    ocr_hint: 'Review payment info then submit',
    ocr_no_data_hint: 'The payment screenshot was uploaded, but OCR found no usable details. Review and enter the payment information manually. The screenshot can still be submitted for approval.',
    deposit_upload_failed: 'Screenshot upload failed. Check your connection and try again.',
    request_return: 'Request Return',
    request_return_tip: 'Enter serial number to confirm return',
    extend: 'Extend',
    extend_ok: 'Extended',
    cancel: 'Cancel',
    pending_approve: 'Pending Approve',
    pending_return: 'Pending Return',
    pass: 'Approve',
    reject: 'Reject',
    approve_remark: 'Remark',
    confirm_return: 'Confirm Return',
    confirm_return_tip: 'Enter refund amount after inspection',
    refund_amount: 'Refund Amount',
    confirm_refund_received: 'Confirm deposit received',
    confirm_refund_received_tip: 'Admin has refunded the deposit. Review details below and confirm receipt.',
    confirm_refund_received_ok: 'Deposit receipt confirmed',
    current_user: 'Current User',
    stat_material: 'Materials',
    stat_in_stock: 'In Stock',
    stat_borrowed: 'Borrowed',
    stat_my_borrowed: 'My Borrowed',
    stat_pending: 'Pending',
    stat_overdue: 'Overdue',
    borrow_status_pending_deposit: 'Pending Deposit',
    admin_pending_deposit: 'Deposit Not Submitted',
    login_to_borrow: 'Login to borrow',
    borrow_status_pending_approve: 'Pending Approve',
    borrow_status_borrowed: 'Borrowed',
    borrow_status_pending_return: 'Pending Return',
    borrow_status_returned: 'Returned',
    borrow_status_rejected: 'Rejected',
    borrow_status_cancelled: 'Cancelled',
    suggestion_submit: 'Submit Suggestion',
    suggestion_content: 'Suggestion Content',
    suggestion_submitter: 'Submitter',
    suggestion_required: 'Please enter suggestion content',
    suggestion_failed: 'Failed to submit suggestion',
    demand_add: 'Submit Product Requests',
    demand_add_row: 'Add an item',
    demand_item: 'Request',
    demand_product_name: 'Product Name',
    demand_purpose: 'Product Purpose',
    demand_price: 'Price (optional)',
    demand_link: 'Product Link (optional)',
    demand_direction: 'Route',
    demand_received: 'For My Review',
    demand_submitted: 'Submitted by Me',
    demand_all: 'All',
    demand_pending: 'Pending',
    demand_purchased: 'Purchased',
    demand_rejected: 'Rejected',
    demand_mark_purchased: 'Purchased',
    demand_reject: 'Reject',
    demand_open_link: 'Open link',
    demand_review_remark: 'Review remark (optional)',
    demand_review_confirm: 'Confirm processing "{name}"?',
    demand_reviewed: 'Request processed',
    demand_submitted_success: 'Product requests submitted',
    demand_required: 'Enter the product name and purpose for item {row}',
    demand_failed: 'Product request action failed',
    todo_pending: 'Pending',
    todo_done: 'Completed',
    todo_complete: 'Feedback',
    todo_complete_tip: 'Optional remark',
    todo_handler: 'Handler',
    todo_handled_time: 'Handled At'
    ,damage: 'Damage Report'
    ,damage_admin: 'Damage Approvals'
    ,damage_from_borrow: 'Report Damage from Borrow'
    ,damage_pick_item: 'Select item to write off'
    ,damage_reason: 'Damage reason'
    ,damage_reason_required: 'Please enter damage reason'
    ,damage_no_attachment_tip: 'No attachment required for damage report'
    ,damage_submitted: 'Damage request submitted'
    ,damage_reviewed: 'Damage approval processed'
    ,damage_approve: 'Approve'
    ,damage_reject: 'Reject'
    ,resale: 'Resale Requests'
    ,resale_admin: 'Resale Approvals'
    ,resale_submit: 'Submit Resale Request'
    ,resale_material: 'Select In-stock Material'
    ,resale_borrow: 'Apply from My Borrowed Items'
    ,resale_borrow_hint: 'Select a borrow record for borrowed-item resale'
    ,resale_reason: 'Reason'
    ,resale_attachment: 'Attachments (PDF, images, Excel, TXT, DOCX)'
    ,resale_approve: 'Approve'
    ,resale_reject: 'Reject'
    ,resale_processed: 'Processed'
    ,resale_submitted: 'Resale request submitted'
    ,resale_reviewed: 'Resale approval processed'
    ,payment_code_tip: 'Use the payment code to pay the deposit'
    ,extend_pending: 'Extension Pending'
    ,extend_apply: 'Extension Request'
    ,extend_apply_message: 'Enter extension days. An administrator must approve the request.'
    ,extend_days: 'Extension Days'
    ,extend_invalid: 'Extension days must be between 1 and 365'
    ,extend_submitted: 'Extension request submitted for approval'
    ,serial_invalid: 'The serial number is not in the current borrow request'
    ,attachment_reading: 'Reading attachment…'
    ,attachment_unsupported: 'This format cannot be previewed online. Download it to view.'
    ,attachment_failed: 'Unable to read the attachment. Download it to view.'
    ,edit_deposit: 'Edit deposit'
    ,material_id: 'Material ID'
    ,reason: 'Reason'
    ,fill_type_name: 'Please fill product type and name'
    ,choose_due_date: 'Please choose due date'
    ,fill_borrow_required: 'Please fill matter, org, purpose and responsible person'
    ,due_return_date: 'Due date'
    ,product_type_short: 'Type'
    ,profile_updated: 'Profile updated'
    ,password_mismatch: 'Passwords do not match'
    ,material_info: 'Materials'
    ,save_profile: 'Save profile'
    ,new_password: 'New password (leave blank to keep)'
    ,account_settings: 'Account'
    ,email_hint: 'Enter HikLink external email'
    ,email: 'Email'
    ,no: 'No'
    ,yes: 'Yes'
    ,email_test: 'Send test email'
    ,email_missing: 'Still missing'
    ,email_command: 'Schedule command'
    ,email_rule: 'Reminder rule'
    ,email_sender: 'Sender account'
    ,email_configured: 'SMTP configured'
    ,email_system_tip: 'SMTP is send-only for due reminders/tests. Use mailbox address + SMTP auth code, not the system login account. Sent mail is archived here for system role only.'
    ,email_system: 'Email Reminder System'
    ,staff_id: 'Staff ID'
    ,openid: 'Tenant ID'
    ,payment_code_alt: 'Payment QR'
    ,extend_processed: 'Extend request processed'
    ,extend_reject: 'Reject Extend'
    ,extend_agree: 'Approve Extend'
    ,extend_approve_tab: 'Extend Approval'
    ,confirm_password: 'Confirm password'
    ,print_barcode: 'Print QR Code'
    ,add_serial: 'Add serial'
    ,serial_n: 'Serial {n}'
    ,location_lab: 'Lab'
    ,location_virtual: 'Virtual warehouse'
    ,no_materials: 'No materials available'
    ,load_stock_failed: 'Failed to load stock, please refresh'
    ,load_borrow_failed: 'Failed to load borrows, please refresh'
    ,return_pass_remark: 'Return accepted'
    ,approve_note: 'Approval note'
    ,deposit_ratio: 'Deposit ratio'
    ,deposit_ratio_pct: 'Deposit ratio (%)'
    ,deposit_auto: 'Deposit (auto)'
    ,edit_deposit_ratio: 'Adjust deposit by ratio'
    ,face_price: 'List price'
    ,sync_deposit_by_ratio: 'Sync deposits of this product by current ratio'
    ,save: 'Save'
    ,apply_reason: 'Reason'
    ,submit_apply: 'Submit request'
    ,serial_colon: 'Serial'
    ,mine_only: 'Mine only'
    ,resale_status_pending: 'Pending'
    ,resale_status_approved: 'Approved'
    ,resale_status_rejected: 'Rejected'
    ,resale_status_processed: 'Processed'
    ,email_test_tip: 'Enter a recipient address to verify outbound sending.'
    ,email_test_to: 'Test recipient email'
    ,email_test_to_required: 'Please enter a test recipient email'
    ,borrow_detail: 'Borrow Details'
    ,resale_direct: 'Direct Resale'
    ,resale_from_borrow: 'Resale from Borrow'
    ,resale_source: 'Resale Source'
    ,resale_pick_item: 'Select item to resell'
    ,customer_name: 'Customer Name'
    ,customer_name_required: 'Please enter customer name'
    ,resale_attachment_required: 'Please upload at least one attachment'
    ,rename_apply: 'Change Username'
    ,rename_tip: 'Username changes require superior approval. Email and password can be updated directly.'
    ,new_username: 'New username'
    ,new_username_required: 'Please enter a new username'
    ,submit_rename: 'Submit rename request'
    ,rename_submitted: 'Rename request submitted'

  },
  contact: 'Contact',
  sendmessage: 'Send A Message',
  send: 'Send',
  nomoremessage: 'No More Message',
  loadmore: 'Load More',
  new: 'new',
  newtip: 'New A Data',
  refresh: 'Refresh',
  refreshtip: 'Refresh All Data',
  edit: 'Edit This Data',
  confirmedit: 'Confirm Edit Data',
  canceledit: 'Cancel Edit Data',
  delete: 'Delete This Data',
  deletetip: 'This is an irreversible process.',
  confirmdelete: 'Confirm Delete Data',
  canceldelete: 'Cancel Delete Data',
  download: 'Download',
  downloadtip: 'Download All Data',
  frombin: 'From Bin',
  movetobin: 'Move to Bin',
  putaway: 'PutAway',
  cyclecount: 'Cycle Count',
  cyclecountrecorder: 'Count Recorder',
  search: 'Search Word',
  creater: 'Creater',
  createtime: 'Cteate Time',
  updatetime: 'Update Time',
  action: 'Action',
  previous: 'Previous',
  next: 'Next',
  no_data: 'No More Data',
  submit: 'Submit',
  attachment: 'Attachment',
  no_data: 'No data',
  no_match: 'No matching data',
  download_blocked: 'The browser blocked the download',
  created: 'Created successfully',
  updated: 'Updated successfully',
  cancel: 'Cancel',
  close: 'Close',
  estimate: 'Estimate Freight',
  downloadasnlist: 'Download List',
  downloadasndetail: 'Download Detail',
  downloadasnlisttip: 'Download All ASN List',
  downloadasndetailtip: 'Download All ASN Detail',
  printthisasn: 'Print this ASN',
  confirmdelivery: 'Confirm Delivery',
  finishloading: 'Finish Loading',
  confirmsorted: 'Confirm Sorted',
  downloaddnlist: 'Download List',
  downloaddndetail: 'Download Detail',
  downloaddnlisttip: 'Download All DN List',
  downloaddndetailtip: 'Download All DN Detail',
  release: 'Order Release',
  releaseallorder: 'Release All Order',
  releaseorder: 'Release Order',
  print: 'Print Picking List',
  printthisdn: 'Print this DN',
  confirmorder: 'Confirm Order',
  confirmpicked: 'Confirm Picked',
  dispatch: 'Dispatch & Shipping',
  deletebackorder: 'Delete Back Order',
  confirminventoryresults: 'Confirm Inventory Results',
  baseinfo: {
    company_info: 'Company Info',
    supplier: 'Supplier',
    customer: 'Customer',
    view_company: {
      company_name: 'Company Name',
      company_city: 'Company City',
      company_address: 'Company Address',
      company_contact: 'Company Contact',
      company_manager: 'Company Manager',
      error1: 'Please Enter The Company Name',
      error2: 'Please Enter The Company City',
      error3: 'Please Enter The Company Address',
      error4: 'Please Enter The Company Contact',
      error5: 'Please Enter The Company Manager'
    },
    view_supplier: {
      supplier_name: 'Supplier Name',
      supplier_city: 'Supplier City',
      supplier_address: 'Supplier Address',
      supplier_contact: 'Supplier Contact',
      supplier_manager: 'Supplier Manager',
      supplier_level: 'Supplier Level',
      error1: 'Please Enter the Supplier Name',
      error2: 'Please Enter the Supplier City',
      error3: 'Please Enter the Supplier Address',
      error4: 'Please Enter the Supplier Contact',
      error5: 'Please Enter the Supplier Manager',
      error6: 'Please Enter the Supplier Level'
    },
    view_customer: {
      customer_name: 'Customer Name',
      customer_city: 'Customer City',
      customer_address: 'Customer Address',
      customer_contact: 'Customer Contact',
      customer_manager: 'Customer Manager',
      customer_level: 'Customer Level',
      error1: 'Please Enter the Customer Name',
      error2: 'Please Enter the Customer City',
      error3: 'Please Enter the Customer Address',
      error4: 'Please Enter the Customer Contact',
      error5: 'Please Enter the Customer Manager',
      error6: 'Please Enter the Customer Level'
    }
  },
  dashboards: {
    outbound_statements: 'Outbound',
    inbound_statements: 'Inbound',
    inbound_and_outbound_statements: 'Inbound And Outbound',
    total_sales: 'Total Sales',
    category_sales_ranking: 'Category Sales Ranking',
    sales_volume_ranking: 'Sales Volume Ranking',
    sales_volumes_ranking: 'Sales Volumes Ranking',
    total_receipts: 'Total Receipts',
    category_receipt_ranking: 'Category Receipt Ranking',
    receiving_quantity_ranking: 'Receiving Quantity Ranking',
    Receiving_amount_ranking: 'Receiving Amount Ranking',
    view_tradelist: {
      mode_code: 'Mode Of Doing Business',
      bin_name: 'Location Name',
      goods_code: 'Goods Code',
      goods_qty: 'Quantity On Hand',
      creater: 'Creater',
      update_time: 'Update Time',
      create_time: 'Create Time',
      inbound: 'Inbound',
      outbound: 'Outbound'
    }
  },
  finance: {
    capital: 'Capital',
    freight: 'Freight',
    view_capital: {
      capital_name: 'Cpaital Name',
      capital_qty: 'Capital Qty',
      capital_cost: 'Capital Cost',
      error1: 'Please Enter the Capital Name',
      error2: 'Capital Qty width must greater than 0',
      error3: 'Capital Cost depth must greater than 0'
    },
    view_freight: {
      transportation_supplier: 'Transportation Supplier',
      send_city: 'Send City',
      receiver_city: 'Receiver City',
      weight_fee: 'Weight Fee',
      volume_fee: 'Volume Fee',
      min_payment: 'Min Payment',
      error1: 'Please Enter the Transportation Supplier',
      error2: 'Please Enter the Send City',
      error3: 'Please Enter the Receiver City',
      error4: 'Weight Fee must greater than 0',
      error5: 'Volume Fee must greater than 0',
      error6: 'Min Payment must greater than 0'
    }
  },
  driver: {
    driver: 'Driver',
    dispatchlist: 'Dispatch List',
    error1: 'Please Enter the Driver Name',
    error2: 'Please Enter the License Plate',
    error3: 'Please Enter The Contact',
    view_driver: {
      driver_name: 'Driver Name',
      license_plate: 'License Plate',
      contact: 'Contact'
    },
    view_dispatch: {
      driver_name: 'Driver Name',
      dn_code: 'DN Code',
      contact: 'Contact'
    }
  },
  upload_center: {
    initializeupload: 'Initialize upload',
    uploadfiles: 'Upload',
    upload: 'Upload',
    uploadcustomerfile: 'Upload Customerfile',
    uploadgoodslistfile: 'Upload GoodslistFile',
    uploadsupplierfile: 'Upload SupplierFile',
    downloadgoodstemplate: 'Goods Example',
    downloadcustomertemplate: 'Customer Example',
    downloadsuppliertemplate: 'Supplier Example',
    addupload: 'Add Upload'
  },
  download_center: {
    createTime: 'Create Time',
    reset: 'Reset',
    start: 'Start',
    end: 'End'
  },
  community_mall: {
    communitymall: 'Community Mall'
  },
  goods: {
    goods_list: 'Goods List',
    unit: 'Unit',
    class: 'Class',
    color: 'Color',
    brand: 'Brand',
    shape: 'Shape',
    specs: 'Specs',
    origin: 'Origin',
    view_goodslist: {
      goods_code: 'Goods Code',
      goods_desc: 'Goods Desc',
      goods_name: 'Goods Name',
      goods_supplier: 'Goods Supplier',
      goods_weight: 'Goods Weight(Unit:g)',
      goods_w: 'Goods Width(Unit:mm)',
      goods_d: 'Goods Depth(Unit:mm)',
      goods_h: 'Goods Height(Unit:mm)',
      unit_volume: 'Unit Volume',
      goods_unit: 'Goods Unit',
      goods_class: 'Goods Class',
      goods_brand: 'Goods Brand',
      goods_color: 'Goods Color',
      goods_shape: 'Goods Shape',
      goods_specs: 'Goods Specs',
      goods_origin: 'Goods Origin',
      goods_cost: 'Goods Cost',
      goods_price: 'Goods Price',
      print_goods_label: 'Print Goods Label',
      error1: 'Please Enter the Goods Code',
      error2: 'Please Enter the Goods Description',
      error3: 'Please Enter the Supplier',
      error4: 'Goods Weight Must Greater Than 0',
      error5: 'Goods Width Must Greater Than 0',
      error6: 'Goods Depth Must Greater Than 0',
      error7: 'Goods Height Must Greater Than 0',
      error8: 'Please Enter the Goods Cost',
      error9: 'Please Enter the Goods Price'
    },
    view_unit: {
      goods_unit: 'Goods Unit',
      error1: 'Please Enter Goods Unit'
    },
    view_class: {
      goods_class: 'Goods Class',
      error1: 'Please Enter Goods Class'
    },
    view_color: {
      goods_color: 'Goods Color',
      error1: 'Please Enter Goods Color'
    },
    view_brand: {
      goods_brand: 'Goods Brand',
      error1: 'Please Enter Goods Brand'
    },
    view_shape: {
      goods_shape: 'Goods Shape',
      error1: 'Please Enter Goods Shape'
    },
    view_specs: {
      goods_specs: 'Goods Specs',
      error1: 'Please Enter Goods Specs'
    },
    view_origin: {
      goods_origin: 'Goods Origin',
      error1: 'Please Enter Goods Origin'
    }
  },
  inbound: {
    asn: 'ASN',
    predeliverystock: 'Pre Delivery',
    preloadstock: 'Pre Load',
    presortstock: 'Sorting',
    sortstock: 'Sorted',
    shortage: 'Shortage',
    more: 'More QTY',
    asnfinish: 'Receiving List',
    asndone: 'Finish Receiving',
    view_sortstock: {
      error1: 'Please Enter The Quantity Must Be Greater Than 0'
    },
    view_asn: {
      asn_code: 'ASN Code',
      asn_status: 'ASN Status',
      goods_qty: 'ASN QTY',
      goods_actual_qty: 'Actual Arrive Qty',
      goods_shortage_qty: 'Arrive Shortage Qty',
      goods_more_qty: 'Arrive More Qty',
      goods_damage_qty: 'Arrive Damage Qty',
      presortstock: 'Pre Sort Qty',
      sorted_qty: 'Sorted Qty',
      total_weight: 'Total Weight(Unit:KG)',
      total_volume: 'Total Volume(Unit:Cubic Metres)'
    }
  },
  outbound: {
    dn: 'DN',
    freshorder: 'Pre Order',
    neworder: 'New Order',
    backorder: 'Back Order',
    pickstock: 'Pre Pick',
    pickedstock: 'Picked',
    pickinglist: 'Picking List',
    shippedstock: 'Shipping List',
    received: 'Received',
    pod: 'Proof Of Delivery',
    view_dn: {
      dn_code: 'DN Code',
      dn_status: 'DN Status',
      goods_qty: 'Order QTY',
      intransit_qty: 'Shipping QTY',
      delivery_actual_qty: 'Delivery Actual QTY',
      delivery_shortage_qty: 'Delivery Shortage QTY',
      delivery_more_qty: 'Delivery More QTY',
      delivery_damage_qty: 'Delivery Damage QTY',
      total_weight: 'Total Weight(Unit:KG)',
      total_volume: 'Total Volume(Unit:Cubic Metres)',
      customer: 'Customer'
    }
  },
  staff: {
    staff: 'Staff',
    check_code: 'Check Code',
    view_staff: {
      staff_name: 'HikLink Account',
      staff_name_hint: 'Please use HikLink account as username',
      real_name: 'Real Name',
      staff_type: 'Role',
      error1: 'Please Enter HikLink Account',
      error2: 'Please Select Role',
      error3: 'Please Enter Real Name',
      lock: 'lock',
      unlock: 'unlock',
      role_master: 'system',
      role_admin: 'Admin',
      role_sales: 'Sales',
      role_technical: 'Technical'
    }
  },
  stock: {
    stocklist: 'Stock List',
    stockbinlist: 'Bin List',
    emptybin: 'Empty Bin',
    occupiedbin: 'Occupied Bin',
    view_stocklist: {
      goods_code: 'Goods Code',
      goods_desc: 'Goods Desc',
      goods_name: 'Goods Name',
      goods_qty: 'Total Qty',
      onhand_stock: 'On hand',
      can_order_stock: 'Can Order',
      ordered_stock: 'Ordered Stock',
      inspect_stock: 'Inspect',
      hold_stock: 'Holding',
      damage_stock: 'Damage',
      asn_stock: 'ASN Stock',
      dn_stock: 'DN Stock',
      pre_load_stock: 'Pre Load',
      pre_sort_stock: 'Pre Sort',
      sorted_stock: 'Sorted Stock',
      pick_stock: 'Pick Stock',
      picked_stock: 'Picked Stock',
      back_order_stock: 'Back Order',
      on_hand_inventory: 'On-Hand Inventory',
      history_inventory: 'History Inventory',
      physical_inventory: 'Physical Inventory',
      difference: ' Difference',
      cyclecount: 'Cycle Count',
      recyclecount: 'Recycle',
      downloadcyclecount: 'Counting table',
      cyclecountresult: 'Confirm result',
      cyclecounttip: 'Generate A Dynamic Cycle Count Table',
      recyclecounttip: 'Generate A Recycle Count Table',
      downloadcyclecounttip: 'Download Cycle Count Table',
      cyclecountresulttip: 'Confirm The Cycle Count Result',
      daychoice: 'Date Selection',
      daychoicetip: 'Select The Cycle Count Table Corresponding To The Date',
      error1: 'Count Quantity Must Be Greater Than 0',
      dateerror: 'Incorrect Date Selected'
    }
  },
  warehouse: {
    warehouse: 'Warehouse',
    binset: 'Bin Set',
    binsize: 'Bin Size',
    property: 'Bin Property',
    printbin: 'Print Bin Label',
    view_warehouseset: {
      error1: 'Please Enter the Warehouse Name',
      error2: 'Please Enter The Warehouse City',
      error3: 'Please Enter The Warehouse Address',
      error4: 'Please Enter the Warehouse Contact',
      error5: 'Please Enter The Warehouse Manager'
    },
    view_warehouse: {
      warehouse_name: 'Warehouse Name',
      warehouse_city: 'Warehouse City',
      warehouse_address: 'Warehouse Address',
      warehouse_contact: 'Warehouse Contact',
      warehouse_manager: 'Warehouse Manager',
      square_measure: 'Usable Area',
      city_search: 'City Search',
      publish_warehouse: 'Publish Warehouse',
      Nopublish_warehouse: 'Recall Warehouse'
    },
    view_binset: {
      bin_name: 'Bin Name',
      bin_size: 'Bin Size',
      bin_property: 'Bin Property',
      empty_label: 'Empty Label',
      error1: 'Please Enter the Bin Name',
      error2: 'Please Enter the Bin Size',
      error3: 'Please Enter the Bin Property'
    },
    view_binsize: {
      bin_size: 'Bin Size',
      bin_size_w: 'Bin Size Wide(Unit:mm)',
      bin_size_d: 'Bin Size Depth(Unit:mm)',
      bin_size_h: 'Bin Size Height(Unit:mm)',
      error1: 'Please Enter the Bin_size',
      error2: 'Bin Size width must greater than 0',
      error3: 'Bin Size depth must greater than 0',
      error4: 'Bin Size height must greater than 0'
    },
    view_property: {
      bin_property: 'Bin Property'
    }
  },
  scan: {
    scan: 'Scan',
    scan_asn: 'ASN query',
    scan_dn: 'DN query',
    scan_sorting: 'Sorting',
    scan_uptobin: 'Up To Bin',
    scan_picking: 'Picking',
    scan_shipping: 'Shipping',
    scan_movetobin: 'Move To Bin',
    scan_inventory: 'Inventory',
    scan_goodsquery: 'Goods query',
    scan_locationquery: 'Location query',
    scan_goods_code: 'Goods Code',
    scan_bin_name: 'Bin Name',
    scan_goods_label: 'Goods label',
    scan_goods_label_error: 'The Goods Label Does Not Exist',
    view_binmove: {
      old_bin_name: 'Original Bin name',
      new_bin_name: 'New Bin Name',
      qty: 'Number of Goods Moved',
      qty_error: 'The Quantity To Be Moved Cannot Be Greater Than The Existing quantity'
    },
    view_upToBin: {
      goods_actual_qty: 'Actual Arrival Quantity',
      scan_qty: 'Scanned Qty',
      scan_qty_error: 'The Scan Quantity Cannot Be Greater Than The Arrival Quantity'
    },
    view_picking: {
      order_qty: 'Order Quantity',
      picking_qty: 'Pick quantity',
      picking_qty_error: 'The Picking Quantity Cannot Be Greater Than The Order Quantity'
    },
    view_shipping: {
      shipping_code: 'Shipment Number',
      driver_info: 'Driver Information',
      license_plate_number: 'License Plate Number',
      name: 'Name',
      contact_info: 'Contact Information'
    }
  },
  handcount: {
    handcount: 'Single Count',
    handcountrecorder: 'Single Count Recorder',
    update_time: 'Count Time'
  },
  notice: {
    valerror: 'Please Enter The Correct Value',
    unknow_error: 'Unknown Error',
    network_error: 'Network Exception',
    cyclecounterror: 'No data',
    userererror: 'Username already Exists',
    capitalerror: 'Fixed Asset Name Already Exists',
    valuenullerror: 'Please Fill In The Complete Data',
    loginerror: 'Please Login First',
    detail: 'Detail',
    goodserror: {
      goods_listerror: 'The product code already exists',
      goods_uniterror: 'Goods unit already exists',
      goods_classerror: 'Goods category already exists',
      goods_colorerror: 'Goods color already exists',
      goods_branderror: 'The product brand already exists',
      goods_shapeerror: 'Goods shape already exists',
      goods_specserror: 'Goods specification already exists',
      goods_originerror: 'The origin of goods already exists'
    },
    baseinfoerror: {
      companyerror: 'Company name already exists',
      customererror: 'Customer name already exists',
      suppliererror: 'Supplier name already exists'
    },
    warehouseerror: {
      binseterror: 'The bin name already exists',
      binsizeerror: 'bin size already exists'
    },
    mobile_userlogin: {
      notice1: 'Please enter your administrator name',
      notice2: 'Please enter your administrator password',
      notice3: 'Please enter your staff name',
      notice4: 'Please enter your staff verification code',
      notice5: 'Please enter your Openid in the settings server',
      notice6: 'Successful login',
      notice7: 'User or password mismatch',
      notice8: 'Employee or inspection code mismatch',
      notice9: 'Please login first'
    },
    mobile_scan: {
      notice1: 'QR code does not exist',
      notice2: 'Code does not exist',
      notice3: 'Server Error',
      notice4: 'Only mobile can scan'
    },
    mobile_asn: {
      notice1: 'ASN List',
      notice2: 'You can scan the QR code of the arrival notice, or click the arrival notice to view the details of the arrival notice and operate',
      notice3: 'Supplier:',
      notice4: 'Total amount:',
      notice5: 'Status:',
      notice6: 'Details of the arrival notice',
      notice7: 'You need to scan the arrival notice to get the details of the arrival notice. You can scan the cargo code or click on the goods you want to put on the shelves to complete the operation of the goods on the shelves',
      notice8: 'Details',
      notice9: 'Total amount:',
      notice10: 'Number to be listed:',
      notice11: 'The number of listings must be greater than 0',
      notice12: 'Successful listing',
      notice13: 'Please enter the location code'
    },
    mobile_dn: {
      notice1: 'DN List',
      notice2: 'You can scan the QR code of the DN Order, or click on the DN order to view the details of the DN and perform operations',
      notice3: 'Customer:',
      notice4: 'Total amount:',
      notice5: 'Status:',
      notice6: 'DN details',
      notice7: 'The details of the DN are all invoices. Scan the DN Number to view the details of the specific DN',
      notice8: 'Details',
      notice9: 'Total amount:',
      notice10: 'Invoice quantity:',
      notice11: 'All the details of the picking list are here, you can also scan the specific goods, or the DN to get the picking list to be operated',
      notice12: 'Please enter the specific picking quantity',
      notice13: 'Successful Picking',
      notice14: 'Bin name:',
      notice15: 'Quantity to be picked:'
    },
    mobile_goodsstock: {
      notice1: 'Stock List',
      notice2: 'Here you can see all the inventory information, click to view the inventory information directly',
      notice3: 'On-Hand Stock:',
      notice4: 'Can Ordered Stock:'
    },
    mobile_binstock: {
      notice1: 'Bin Stock List',
      notice2: 'Here you can see the inventory information of all the warehouse locations, click to directly access the inventory of the warehouse location, carry out the warehouse transfer operation, or scan the goods to check the storage status of all the goods',
      notice3: 'Bin Name:',
      notice4: 'Storage quantity:',
      notice5: 'Please enter the Bin Name',
      notice6: 'Repository moved successfully'
    },
    mobile_emptybin: {
      notice1: 'Empty Bin list',
      notice2: 'Here you can see all the empty location',
      notice3: 'Stock Bin Property:'
    },
    equipment: {
      notice1: 'Equipment Support List',
      notice2: 'All device brands and systems supported by the APP are listed here'
    },
    handcount: {
      notice1: 'Details',
      notice2: 'Manual Count',
      notice3: 'On-Hand Stock',
      notice4: 'Count Quantity',
      notice5: 'Confirm Result',
      notice6: 'Confirm The Count Result',
      notice7: 'Successful Confirmed Count Result',
      notice8: 'Here shows the details of the goods that need to be counted'
    },
    400: 'Bad request (400)',
    401: 'Authorization not obtained (401)',
    403: 'Access denied (403)',
    404: 'Resource does not exist (404)',
    405: 'The function is disabled (405)',
    408: 'Request timed out (408)',
    409: 'Data conflict (409)',
    410: 'Data has been deleted (410)',
    500: 'Server error (500)',
    501: 'Service not implemented (501)',
    502: 'Network error (502)',
    503: 'Service unavailable (503)',
    504: 'Network timeout (504)',
    505: 'HTTP version is not supported (505)'
  },
  userGuide: {
    sign_in_required: 'Sign in to view the user guide',
    sign_in_tip: 'After signing in, the system shows step-by-step instructions for your current role.'
  },
  about: {
    title: 'About',
    subtitle: 'Version and basic information',
    product: 'Product',
    version: 'Version',
    vendor: 'Organization',
    vendor_line: 'HIKROBOT',
    github_desc: 'Internal material ledger with borrow / resale workflows',
    github_title: 'Project description',
    github_body: 'This project serves internal laboratory scenarios with material ledger, borrow/return, deposit approval, and resale workflows. Guests can browse stock; signed-in approved users can borrow, return, extend, resell, and process approvals.',
    intro_title: 'Overview',
    intro: 'This system manages laboratory material inventory and borrowing workflows, including deposit approval, due reminders, and resale requests. Guests can browse stock; signed-in approved users can borrow and process related tasks.',
    features_title: 'Main features',
    feature_1: 'Material ledger',
    feature_1_desc: 'One item one code, query and manage stock by type, name, and serial number.',
    feature_2: 'Borrow & return',
    feature_2_desc: 'Locate materials by QR code scan or manual input for signed borrowing and return acceptance.',
    feature_3: 'Deposit approval',
    feature_3_desc: 'Show payment QR, upload screenshots, confirm and admin approve before release.',
    feature_4: 'Due reminders',
    feature_4_desc: 'Email reminders before due and during overdue days, with extension requests.',
    feature_5: 'Resale flow',
    feature_5_desc: 'Start resale before or after borrowing with proof uploads and status updates after approval.',
    feature_6: 'Access & audit',
    feature_6_desc: 'Registration approval, roles, operation logs, and outbound email archive for tracing.',
    footer: 'HIKROBOT · Laboratory Materials Borrowing System V1.0',
    update_title: 'System update notice',
    update_today: 'Dismiss today',
    update_never: 'Never remind'
  }
}
