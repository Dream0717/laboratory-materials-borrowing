import json
import re


def _load_body(request):
    # 优先用 DRF 已解析的 request.data（middleware 场景下 body 也可能仍可读）
    try:
        data = getattr(request, 'data', None)
        if isinstance(data, dict):
            return dict(data)
        if data is not None and hasattr(data, 'items'):
            return {k: data.get(k) for k in data.keys()}
    except Exception:
        pass
    try:
        raw = getattr(request, 'body', None) or b''
        if not raw:
            return {}
        data = json.loads(raw.decode('utf-8'))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _load_response_data(response):
    """优先读 DRF Response.data（入库成功后的真实数量在这里）。"""
    try:
        if response is None:
            return {}
        data = getattr(response, 'data', None)
        if isinstance(data, dict):
            return data
        content = getattr(response, 'content', None)
        if content:
            parsed = json.loads(content.decode('utf-8'))
            return parsed if isinstance(parsed, dict) else {}
    except Exception:
        pass
    return {}


def describe_operation(request, status_code=0, response=None):
    """把请求翻译成可读的「做了什么」。"""
    method = (request.method or '').upper()
    path = request.path or ''
    body = _load_body(request)
    resp = _load_response_data(response)
    ok = 200 <= int(status_code or 0) < 300
    suffix = '' if ok else f'（失败，状态码 {status_code}）'

    # 登录
    if path.startswith('/login/'):
        name = str(body.get('name') or '').strip()
        return '登录系统', (f'账号：{name}' if name else '尝试登录') + suffix

    # 物料
    if path.rstrip('/').endswith('/material') and method == 'POST' and '/batch_inbound' not in path:
        pname = resp.get('product_name') or body.get('product_name') or ''
        serial = resp.get('serial_no') or body.get('serial_no') or ''
        return '新增物料', f'产品：{pname}；序列号：{serial}' + suffix

    if '/material/batch_inbound' in path and method == 'POST':
        results = resp.get('results') if isinstance(resp.get('results'), list) else []
        count = resp.get('count')
        if count is None:
            items = body.get('items') or []
            count = len(items) if isinstance(items, list) else 0
        else:
            try:
                count = int(count)
            except Exception:
                count = 0

        names = []
        serials = []
        source = results if results else (body.get('items') if isinstance(body.get('items'), list) else [])
        for it in source:
            if not isinstance(it, dict):
                continue
            n = str(it.get('product_name') or '').strip()
            s = str(it.get('serial_no') or '').strip() or '（自动生成）'
            if n and n not in names:
                names.append(n)
            serials.append(s)
        name_txt = '、'.join(names) if names else '-'
        serial_txt = '、'.join(serials[:8]) if serials else '-'
        if len(serials) > 8:
            serial_txt += f' 等{count}件'
        return f'批量入库 {count} 件物料', f'产品：{name_txt}；序列号：{serial_txt}' + suffix

    m = re.search(r'/material/(\d+)/?$', path)
    if m and method == 'DELETE':
        serial = resp.get('serial_no') or body.get('serial_no') or ''
        pname = resp.get('product_name') or body.get('product_name') or ''
        ptype = resp.get('product_type') or body.get('product_type') or ''
        detail = f'物料ID：{m.group(1)}'
        if pname or ptype:
            detail += f'；产品：{ptype}/{pname}'.rstrip('/')
        if serial:
            detail += f'；序列号：{serial}'
        return '删除物料', detail + suffix
    if m and method in ('PUT', 'PATCH'):
        return '修改物料', f'物料ID：{m.group(1)}；产品：{body.get("product_name") or resp.get("product_name") or "-"}' + suffix

    if '/update_group_valuation' in path and method == 'POST':
        return '修改产品面价', f'{body.get("product_type") or ""} / {body.get("product_name") or ""} → {body.get("valuation")}' + suffix

    # 借用
    if path.rstrip('/').endswith('/borrow') and method == 'POST':
        results = resp.get('results') if isinstance(resp.get('results'), list) else []
        count = resp.get('count')
        if count is None:
            ids = body.get('material_ids') or []
            if isinstance(ids, str):
                ids = [x for x in ids.split(',') if x.strip()]
            count = len(results) if results else (
                len(ids) if isinstance(ids, list) and ids else (1 if body.get('material_id') or body.get('barcode') else 0)
            )
        matter = body.get('borrow_matter') or (results[0].get('borrow_matter') if results else '') or ''
        org = body.get('use_org') or (results[0].get('use_org') if results else '') or ''
        borrower = body.get('borrower_name') or (results[0].get('borrower_name') if results else '') or ''
        demand = body.get('equipment_demand') or (results[0].get('equipment_demand') if results else '') or ''
        purpose = body.get('usage_purpose') or (results[0].get('usage_purpose') if results else '') or ''
        responsible = body.get('responsible_person') or (results[0].get('responsible_person') if results else '') or ''
        period = ''
        start = body.get('start_date') or (results[0].get('start_date') if results else '') or ''
        due = body.get('due_date') or (results[0].get('due_date') if results else '') or ''
        if start or due:
            period = f'{start or "?"} ~ {due or "?"}'
        serials = []
        names = []
        source = results if results else []
        for it in source:
            if not isinstance(it, dict):
                continue
            n = str(it.get('product_name') or '').strip()
            s = str(it.get('serial_no') or '').strip()
            if n and n not in names:
                names.append(n)
            if s:
                serials.append(s)
        if not names and body.get('material_ids'):
            names = ['批量物料']
        detail = (
            f'事宜：{matter or "-"}；单位：{org or "-"}；用途：{purpose or "-"}；'
            f'责任人：{responsible or "-"}；设备：{demand or ("、".join(names) if names else "-")}；'
            f'借用人：{borrower or "-"}'
        )
        if period:
            detail += f'；时间：{period}'
        if serials:
            serial_txt = '、'.join(serials[:8])
            if len(serials) > 8:
                serial_txt += f' 等{len(serials)}件'
            detail += f'；序列号：{serial_txt}'
        if count:
            detail += f'；数量：{count}'
        if resp.get('apply_group_id'):
            detail += f'；申请组：{resp.get("apply_group_id")}'
        return '申请借用物料', detail + suffix

    # /borrow/{id}/extend/action/
    m = re.search(r'/borrow/(\d+)/extend/action/?$', path)
    if m and method == 'POST':
        bid = m.group(1)
        act = str(body.get('action') or '').lower()
        title = '同意延期申请' if act in ('approve', 'pass', '通过') else '驳回延期申请'
        return title, f'借用单 #{bid}；备注：{body.get("remark") or "-"}' + suffix

    m = re.search(r'/borrow/(\d+)/([^/]+)/?$', path)
    if m and method == 'POST':
        bid, act = m.group(1), m.group(2)
        order = resp if isinstance(resp, dict) else {}
        results = order.get('results') if isinstance(order.get('results'), list) else []
        sample = results[0] if results else order
        matter = sample.get('borrow_matter') if isinstance(sample, dict) else ''
        serial = sample.get('serial_no') if isinstance(sample, dict) else ''
        pname = sample.get('product_name') if isinstance(sample, dict) else ''
        group = order.get('apply_group_id') or (sample.get('apply_group_id') if isinstance(sample, dict) else '') or ''
        base = f'借用单 #{bid}'
        if pname or serial:
            base += f'；产品：{pname or "-"}/{serial or "-"}'
        if matter:
            base += f'；事宜：{matter}'
        if group:
            base += f'；申请组：{group}'
        if act == 'submit_deposit':
            cnt = order.get('count') or (len(results) if results else 1)
            return '提交押金凭证', f'{base}；同组提交 {cnt} 单' + suffix
        mapping = {
            'approve': (
                '通过借用审批' if str(body.get('action') or '') == 'pass' else (
                    '驳回借用审批' if str(body.get('action') or '') == 'reject' else '审批借用申请'
                ),
                f'{base}；意见：{body.get("approve_remark") or "-"}'
            ),
            'request_return': ('申请归还物料', f'{base}；序列号确认：{body.get("serial_no") or body.get("barcode") or serial or "-"}'),
            'confirm_return': ('确认归还验收', f'{base}；退还金额：{body.get("refund_amount")}'),
            'extend': ('提交延期申请', f'{base}；延期天数：{body.get("days") or "-"}'),
            'cancel': ('取消借用申请', f'{base}；同组取消：{order.get("count") or 1}'),
        }
        if act in mapping:
            title, detail = mapping[act]
            return title, detail + suffix

    if path.rstrip('/').endswith('/resale') and method == 'POST':
        return '提交转销申请', f'物料ID：{body.get("material_id") or "-"}；借用单：{body.get("borrow_id") or "-"}' + suffix
    if '/resale/' in path and path.rstrip('/').endswith('/action') and method == 'POST':
        return '审批转销申请', f'结果：{body.get("action") or "-"}' + suffix
    if path.rstrip('/').endswith('/damage') and method == 'POST':
        return '提交报损申请', f'借用单：{body.get("borrow_id") or "-"}；原因：{(str(body.get("reason") or "")[:40] or "-")}' + suffix
    if '/damage/' in path and path.rstrip('/').endswith('/action') and method == 'POST':
        return '审批报损申请', f'结果：{body.get("action") or "-"}' + suffix

    # 押金/设置
    if '/deposit/apply' in path and method == 'POST' and '/action' not in path:
        return '申请修改押金', f'物料ID：{body.get("material_id")}；新押金：{body.get("new_deposit")}' + suffix
    if '/deposit/apply/' in path and path.rstrip('/').endswith('/action') and method == 'POST':
        return '审批押金申请', f'结果：{body.get("action") or "-"}' + suffix
    if path.rstrip('/').endswith('/settings') and method in ('POST', 'PUT'):
        if 'cloud_log_interval_minutes' in body or 'cloud_log_enabled' in body:
            return '修改云日志设置', f'间隔：{body.get("cloud_log_interval_minutes")} 分钟；启用：{body.get("cloud_log_enabled")}' + suffix
        return '修改系统设置', f'押金比例：{body.get("deposit_ratio_percent") or body.get("deposit_ratio")}' + suffix

    # 建议/代办
    if path.rstrip('/').endswith('/suggestion') and method == 'POST':
        content = str(body.get('content') or '').strip()
        brief = (content[:40] + '…') if len(content) > 40 else (content or '-')
        attachment = getattr(request, 'FILES', {}).get('attachment')
        attachment_name = getattr(attachment, 'name', '') if attachment else ''
        return '提交建议', f'内容：{brief}；附件：{attachment_name or "无"}' + suffix
    if '/todo/' in path and path.rstrip('/').endswith('/complete') and method == 'POST':
        return '办理代办', f'代办ID：{path}；备注：{body.get("remark") or "-"}' + suffix

    if path.rstrip('/').endswith('/product-demands') and method == 'POST':
        items = body.get('items') if isinstance(body.get('items'), list) else []
        names = [str(item.get('product_name') or '').strip() for item in items if isinstance(item, dict)]
        brief = '、'.join(name[:40] for name in names[:5]) or '-'
        if len(names) > 5:
            brief += f' 等{len(names)}项'
        return '提交产品需求', f'产品：{brief}' + suffix
    if '/product-demands/' in path and path.rstrip('/').endswith('/review') and method == 'POST':
        return '处理产品需求', f'需求ID：{path}；结果：{body.get("action") or "-"}；备注：{body.get("remark") or "-"}' + suffix

    # 员工
    if '/staff/apply' in path and method == 'POST':
        return '提交注册申请', f'账号：{body.get("name") or "-"}；职位：{body.get("staff_type") or "-"}' + suffix
    if '/staff/' in path and method == 'POST':
        return '新增/操作用户', f'路径：{path}' + suffix
    if '/staff/' in path and method in ('PUT', 'PATCH'):
        return '修改用户信息', f'路径：{path}' + suffix
    if '/staff/' in path and method == 'DELETE':
        return '删除/停用用户', f'路径：{path}' + suffix

    # Older log rows may have been created before action descriptions existed.
    # Keep their original detail while giving common endpoints a readable action.
    fallback_actions = {
        ('POST', '/labborrow/material/'): '新增物料',
        ('POST', '/labborrow/borrow/'): '申请借用物料',
        ('POST', '/labborrow/suggestion/'): '提交建议',
        ('POST', '/labborrow/todo/'): '意见反馈',
        ('POST', '/labborrow/product-demands/'): '提交产品需求',
    }
    normalized_path = path.rstrip('/') + '/'
    action = fallback_actions.get((method, normalized_path))
    if action:
        return action, f'路径：{path}' + suffix
    return f'{method} 操作', f'路径：{path}' + suffix
