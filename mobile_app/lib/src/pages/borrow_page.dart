import 'dart:io';

import 'package:material_ui/material_ui.dart';
import 'package:image_picker/image_picker.dart';
import 'package:mobile_scanner/mobile_scanner.dart';

import '../api.dart';

class BorrowPage extends StatefulWidget {
  const BorrowPage({super.key, required this.api});
  final LabBorrowApi api;

  @override
  State<BorrowPage> createState() => _BorrowPageState();
}

class _BorrowPageState extends State<BorrowPage> {
  List<Map<String, dynamic>> _rows = [];
  bool _loading = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final response = await widget.api.get(
        'labborrow/borrow/',
        query: const {'mine': '1', 'max_page': '500'},
      );
      if (mounted) setState(() => _rows = rowsOf(response));
    } catch (error) {
      if (mounted) setState(() => _error = error.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _submitDeposit(Map<String, dynamic> row) async {
    final image = await ImagePicker().pickImage(
      source: ImageSource.gallery,
      imageQuality: 90,
    );
    if (image == null || !mounted) return;
    final payer = TextEditingController(
      text: stringOf(row['deposit_payer'], stringOf(row['borrower_name'], '')),
    );
    final time = TextEditingController(
      text: stringOf(row['deposit_pay_time'], ''),
    );
    final account = TextEditingController(
      text: stringOf(row['deposit_pay_account'], ''),
    );
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('提交押金信息'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text('请先核对收款码并完成付款'),
              Image.network(
                '$apiBaseUrl/labborrow/payment-code/',
                height: 160,
                fit: BoxFit.contain,
                errorBuilder: (_, __, ___) => const Text('收款码加载失败'),
              ),
              Image.file(File(image.path), height: 180, fit: BoxFit.contain),
              TextField(
                controller: payer,
                decoration: const InputDecoration(labelText: '付款人'),
              ),
              TextField(
                controller: time,
                decoration: const InputDecoration(labelText: '付款时间'),
              ),
              TextField(
                controller: account,
                decoration: const InputDecoration(labelText: '付款账号/单号'),
              ),
              const Text(
                '请人工核对付款截图。OCR 未识别到信息不影响图片上传和提交。',
                style: TextStyle(fontSize: 12),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('取消'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('确认提交'),
          ),
        ],
      ),
    );
    if (confirmed != true || !mounted) return;
    try {
      final upload = await widget.api.upload(
        'labborrow/deposit/upload/',
        File(image.path),
      );
      await widget.api.post('labborrow/borrow/${row['id']}/submit_deposit/', {
        'deposit_screenshot': upload['path'],
        'deposit_payer': payer.text.trim(),
        'deposit_pay_time': time.text.trim(),
        'deposit_pay_account': account.text.trim(),
        'deposit_confirmed': true,
      });
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('押金信息已提交')));
      }
      await _load();
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(error.toString())));
      }
    } finally {
      payer.dispose();
      time.dispose();
      account.dispose();
    }
  }

  Future<void> _extend(Map<String, dynamic> row) async {
    final days = await showModalBottomSheet<int>(
      context: context,
      builder: (context) => SafeArea(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const ListTile(title: Text('选择延期天数')),
            for (final value in [7, 14, 30, 60, 90])
              ListTile(
                title: Text('延期 $value 天'),
                onTap: () => Navigator.pop(context, value),
              ),
          ],
        ),
      ),
    );
    if (days == null) return;
    try {
      await widget.api.post('labborrow/borrow/${row['id']}/extend/', {
        'days': days,
      });
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('延期申请已提交，等待管理员审批')));
      }
      await _load();
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(error.toString())));
      }
    }
  }

  Future<void> _requestReturn(Map<String, dynamic> row) async {
    final code = await Navigator.push<String>(
      context,
      MaterialPageRoute(builder: (_) => const _ScanPage()),
    );
    if (code == null) return;
    final serial = stringOf(row['serial_no'], '');
    final barcode = stringOf(row['barcode'], '');
    if (code != serial && code != barcode) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('扫码内容与该物料不匹配')));
      }
      return;
    }
    try {
      await widget.api.post(
        'labborrow/borrow/${row['id']}/request_return/',
        code == serial ? {'serial_no': code} : {'barcode': code},
      );
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('已提交归还验收')));
      }
      await _load();
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(error.toString())));
      }
    }
  }

  Future<void> _cancel(Map<String, dynamic> row) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('取消借用'),
        content: const Text('确认取消这项借用申请？'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('返回'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('确认'),
          ),
        ],
      ),
    );
    if (confirmed != true) return;
    try {
      await widget.api.post('labborrow/borrow/${row['id']}/cancel/');
      await _load();
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(error.toString())));
      }
    }
  }

  @override
  Widget build(BuildContext context) => RefreshIndicator(
        onRefresh: _load,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(
                    '我的借用',
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                ),
                IconButton(onPressed: _load, icon: const Icon(Icons.refresh)),
              ],
            ),
            if (_error != null)
              Card(
                child: ListTile(
                  title: Text(_error!),
                  trailing: IconButton(
                    onPressed: _load,
                    icon: const Icon(Icons.refresh),
                  ),
                ),
              ),
            if (_loading)
              const Center(
                child: Padding(
                  padding: EdgeInsets.all(24),
                  child: CircularProgressIndicator(),
                ),
              ),
            if (!_loading && _rows.isEmpty && _error == null)
              const Card(
                child: Padding(
                  padding: EdgeInsets.all(24),
                  child: Center(child: Text('暂无借用记录')),
                ),
              ),
            for (final row in _rows)
              Card(
                margin: const EdgeInsets.only(bottom: 12),
                child: Padding(
                  padding: const EdgeInsets.all(14),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Expanded(
                            child: Text(
                              stringOf(row['product_name']),
                              style:
                                  const TextStyle(fontWeight: FontWeight.w700),
                            ),
                          ),
                          Chip(
                            label: Text(
                              stringOf(
                                row['status_label'],
                                stringOf(row['status']),
                              ),
                            ),
                          ),
                        ],
                      ),
                      Text('序列号 ${stringOf(row['serial_no'])}'),
                      Text(
                        '押金 ${stringOf(row['deposit_amount'])} · 期限 ${stringOf(row['start_date'])} 至 ${stringOf(row['due_date'])}',
                      ),
                      Wrap(
                        spacing: 8,
                        children: [
                          if ([
                            'pending_deposit',
                            'rejected',
                          ].contains(row['status']))
                            OutlinedButton.icon(
                              onPressed: () => _submitDeposit(row),
                              icon: const Icon(Icons.upload_file),
                              label: const Text('提交押金'),
                            ),
                          if (row['status'] == 'borrowed')
                            OutlinedButton.icon(
                              onPressed: () => _extend(row),
                              icon: const Icon(Icons.event_repeat),
                              label: const Text('申请延期'),
                            ),
                          if (row['status'] == 'borrowed')
                            OutlinedButton.icon(
                              onPressed: () => _requestReturn(row),
                              icon: const Icon(Icons.qr_code_scanner),
                              label: const Text('扫码归还'),
                            ),
                          if ([
                            'pending_deposit',
                            'pending_approve',
                            'rejected',
                          ].contains(row['status']))
                            TextButton(
                              onPressed: () => _cancel(row),
                              child: const Text('取消申请'),
                            ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
          ],
        ),
      );
}

class _ScanPage extends StatelessWidget {
  const _ScanPage();
  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('扫描物料二维码')),
        body: MobileScanner(
          onDetect: (capture) {
            final code = capture.barcodes.isEmpty
                ? null
                : capture.barcodes.first.rawValue;
            if (code != null && code.isNotEmpty) Navigator.pop(context, code);
          },
        ),
      );
}
