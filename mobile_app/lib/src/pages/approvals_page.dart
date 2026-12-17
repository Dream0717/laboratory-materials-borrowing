import 'package:material_ui/material_ui.dart';

import '../api.dart';

class ApprovalsPage extends StatefulWidget {
  const ApprovalsPage({super.key, required this.api});
  final LabBorrowApi api;
  @override
  State<ApprovalsPage> createState() => _ApprovalsPageState();
}

class _ApprovalsPageState extends State<ApprovalsPage> {
  static const _filters = [
    ('pending_approve', '借用审批'),
    ('pending_return', '归还验收'),
    ('extend_pending', '延期审批'),
    ('resale_pending', '转销审批'),
    ('damage_pending', '报损审批'),
  ];
  String _filter = _filters.first.$1;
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
      final response = switch (_filter) {
        'resale_pending' => await widget.api.get('labborrow/resale/'),
        'damage_pending' => await widget.api.get('labborrow/damage/'),
        _ => await widget.api.get(
            'labborrow/borrow/',
            query: {'status': _filter, 'max_page': '500'},
          ),
      };
      final rows = rowsOf(response);
      if (mounted) {
        setState(
          () => _rows = rows
              .where(
                (row) =>
                    _filter != 'resale_pending' &&
                        _filter != 'damage_pending' ||
                    row['status'] == 'pending',
              )
              .toList(),
        );
      }
    } catch (error) {
      if (mounted) setState(() => _error = error.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _act(Map<String, dynamic> row, String action) async {
    final remark = TextEditingController();
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(action == 'reject' ? '驳回申请' : '确认办理'),
        content: TextField(
          controller: remark,
          decoration: const InputDecoration(labelText: '审批备注（可选）'),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('取消'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('确认'),
          ),
        ],
      ),
    );
    if (confirmed != true) {
      remark.dispose();
      return;
    }
    try {
      final id = row['id'];
      if (_filter == 'resale_pending') {
        await widget.api.post('labborrow/resale/$id/action/', {
          'action': action,
          'remark': remark.text.trim(),
        });
      } else if (_filter == 'damage_pending') {
        await widget.api.post('labborrow/damage/$id/action/', {
          'action': action,
          'remark': remark.text.trim(),
        });
      } else if (_filter == 'extend_pending') {
        await widget.api.post('labborrow/borrow/$id/extend/action/', {
          'action': action == 'pass' ? 'approve' : 'reject',
          'remark': remark.text.trim(),
        });
      } else if (_filter == 'pending_return') {
        await widget.api.post('labborrow/borrow/$id/confirm_return/', {
          'refund_amount': row['deposit_amount'] ?? 0,
          'return_remark': remark.text.trim(),
        });
      } else {
        await widget.api.post('labborrow/borrow/$id/approve/', {
          'action': action,
          'approve_remark': remark.text.trim(),
        });
      }
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('处理成功')));
      }
      await _load();
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(error.toString())));
      }
    } finally {
      remark.dispose();
    }
  }

  @override
  Widget build(BuildContext context) => Column(
        children: [
          SizedBox(
            height: 58,
            child: ListView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              children: [
                for (final option in _filters)
                  Padding(
                    padding: const EdgeInsets.only(right: 8),
                    child: ChoiceChip(
                      label: Text(option.$2),
                      selected: _filter == option.$1,
                      onSelected: (_) {
                        setState(() => _filter = option.$1);
                        _load();
                      },
                    ),
                  ),
              ],
            ),
          ),
          Expanded(
            child: RefreshIndicator(
              onRefresh: _load,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  if (_loading)
                    const Center(
                      child: Padding(
                        padding: EdgeInsets.all(20),
                        child: CircularProgressIndicator(),
                      ),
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
                  if (!_loading && _rows.isEmpty && _error == null)
                    const Card(
                      child: Padding(
                        padding: EdgeInsets.all(24),
                        child: Center(child: Text('暂无待处理申请')),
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
                            Text(
                              stringOf(
                                row['product_name'],
                                stringOf(row['customer_name'], '物料申请'),
                              ),
                              style:
                                  const TextStyle(fontWeight: FontWeight.w700),
                            ),
                            Text(
                              '序列号 ${stringOf(row['serial_no'], stringOf(row['material_id']))}',
                            ),
                            Text(
                              '申请人 ${stringOf(row['borrower_name'], stringOf(row['applicant_name']))} · ${stringOf(row['use_org'])}',
                            ),
                            Text(
                              '状态 ${stringOf(row['status_label'], stringOf(row['status']))} · 押金 ${stringOf(row['deposit_amount'])}',
                            ),
                            if (_filter == 'extend_pending')
                              Text(
                                '延期申请 ${stringOf(row['extend_requested_days'])} 天',
                              ),
                            Wrap(
                              spacing: 8,
                              children: [
                                OutlinedButton(
                                  onPressed: () => _act(row, 'pass'),
                                  child: Text(
                                    _filter == 'pending_return' ? '确认归还' : '通过',
                                  ),
                                ),
                                if (_filter != 'pending_return')
                                  TextButton(
                                    onPressed: () => _act(row, 'reject'),
                                    child: const Text('驳回'),
                                  ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    ),
                ],
              ),
            ),
          ),
        ],
      );
}
