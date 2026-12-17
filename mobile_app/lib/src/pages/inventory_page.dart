import 'package:material_ui/material_ui.dart';

import '../api.dart';

class InventoryPage extends StatefulWidget {
  const InventoryPage({
    super.key,
    required this.api,
    required this.isAuthenticated,
  });
  final LabBorrowApi api;
  final bool isAuthenticated;

  @override
  State<InventoryPage> createState() => _InventoryPageState();
}

class _InventoryPageState extends State<InventoryPage> {
  final _search = TextEditingController();
  List<Map<String, dynamic>> _types = [];
  bool _loading = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final response = await widget.api.get(
        'labborrow/material/product_overview/',
        query: _search.text.trim().isEmpty ? null : {'q': _search.text.trim()},
      );
      if (mounted) {
        setState(
          () => _types = (response['type_tree'] as List? ?? [])
              .map((row) => Map<String, dynamic>.from(row as Map))
              .toList(),
        );
      }
    } catch (error) {
      if (mounted) setState(() => _error = error.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _borrow(
    Map<String, dynamic> material,
    String productName,
  ) async {
    final form = await showModalBottomSheet<Map<String, String>>(
      context: context,
      isScrollControlled: true,
      builder: (context) => _BorrowRequestSheet(
        productName: productName,
        serial: stringOf(material['serial_no']),
      ),
    );
    if (form == null) return;
    try {
      await widget.api.post('labborrow/borrow/', {
        'material_ids': [material['id']],
        ...form,
        'equipment_demand': productName,
      });
      if (!mounted) return;
      ScaffoldMessenger.of(context)
          .showSnackBar(const SnackBar(content: Text('借用申请已提交')));
      await _load();
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(error.toString())));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          TextField(
            controller: _search,
            textInputAction: TextInputAction.search,
            onSubmitted: (_) => _load(),
            decoration: InputDecoration(
              hintText: '搜索名称或序列号',
              prefixIcon: const Icon(Icons.search),
              suffixIcon: IconButton(
                onPressed: _load,
                icon: const Icon(Icons.arrow_forward),
              ),
              border: const OutlineInputBorder(),
            ),
          ),
          if (!widget.isAuthenticated)
            const Padding(
              padding: EdgeInsets.only(top: 12),
              child: Text('访客仅可查询库存'),
            ),
          if (_error != null) _ErrorCard(message: _error!, onRetry: _load),
          if (_loading)
            const Padding(
              padding: EdgeInsets.all(28),
              child: Center(child: CircularProgressIndicator()),
            ),
          for (final type in _types) ...[
            const SizedBox(height: 14),
            Card(
              child: ExpansionTile(
                title: Text(
                  stringOf(type['product_type']),
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
                subtitle: Text(
                  '总 ${type['total_qty'] ?? 0} · 现有 ${type['onhand_qty'] ?? 0} · 借用 ${type['borrow_qty'] ?? 0}',
                ),
                children: [
                  for (final productValue in (type['products'] as List? ?? []))
                    _ProductGroup(
                      product: Map<String, dynamic>.from(productValue as Map),
                      canBorrow: widget.isAuthenticated,
                      onBorrow: (material) => _borrow(
                        material,
                        stringOf(productValue['product_name'], '物料'),
                      ),
                    ),
                ],
              ),
            ),
          ],
          if (!_loading && _types.isEmpty && _error == null)
            const Padding(
              padding: EdgeInsets.all(28),
              child: Center(child: Text('没有匹配的库存')),
            ),
        ],
      ),
    );
  }
}

class _ProductGroup extends StatelessWidget {
  const _ProductGroup({
    required this.product,
    required this.canBorrow,
    required this.onBorrow,
  });
  final Map<String, dynamic> product;
  final bool canBorrow;
  final ValueChanged<Map<String, dynamic>> onBorrow;

  @override
  Widget build(BuildContext context) {
    final items = (product['items'] as List? ?? []).map(
      (row) => Map<String, dynamic>.from(row as Map),
    );
    return ExpansionTile(
      tilePadding: const EdgeInsets.symmetric(horizontal: 16),
      title: Text(stringOf(product['product_name'])),
      subtitle: Text(
        '面价 ${product['valuation'] ?? 0} · 可借 ${product['onhand_qty'] ?? 0}',
      ),
      children: [
        for (final material in items)
          ListTile(
            title: Text(stringOf(material['serial_no'])),
            subtitle: Text(
              '${stringOf(material['location'])} · ${stringOf(material['status_label'])}',
            ),
            trailing: canBorrow && material['status'] == 'in_stock'
                ? FilledButton.tonal(
                    onPressed: () => onBorrow(material),
                    child: const Text('借用'),
                  )
                : null,
          ),
      ],
    );
  }
}

class _BorrowRequestSheet extends StatefulWidget {
  const _BorrowRequestSheet({required this.productName, required this.serial});
  final String productName;
  final String serial;

  @override
  State<_BorrowRequestSheet> createState() => _BorrowRequestSheetState();
}

class _BorrowRequestSheetState extends State<_BorrowRequestSheet> {
  final _controllers = <String, TextEditingController>{
    'borrow_matter': TextEditingController(),
    'use_org': TextEditingController(),
    'start_date': TextEditingController(
      text: DateTime.now().toIso8601String().substring(0, 10),
    ),
    'due_date': TextEditingController(
      text: DateTime.now()
          .add(const Duration(days: 10))
          .toIso8601String()
          .substring(0, 10),
    ),
    'usage_purpose': TextEditingController(),
    'responsible_person': TextEditingController(),
    'borrower_name': TextEditingController(),
  };

  @override
  void dispose() {
    for (final item in _controllers.values) {
      item.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final fields = <String, String>{
      'borrow_matter': '借用事宜',
      'use_org': '使用单位',
      'start_date': '开始日期 YYYY-MM-DD',
      'due_date': '归还日期 YYYY-MM-DD',
      'usage_purpose': '用途',
      'responsible_person': '责任人',
      'borrower_name': '借用人员',
    };
    return SafeArea(
      child: Padding(
        padding: EdgeInsets.fromLTRB(
          20,
          20,
          20,
          MediaQuery.viewInsetsOf(context).bottom + 20,
        ),
        child: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            mainAxisSize: MainAxisSize.min,
            children: [
              Text('发起借用', style: Theme.of(context).textTheme.titleLarge),
              Text(
                '${widget.productName} · ${widget.serial}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 12),
              for (final entry in fields.entries) ...[
                TextField(
                  controller: _controllers[entry.key],
                  decoration: InputDecoration(labelText: entry.value),
                ),
                const SizedBox(height: 8),
              ],
              FilledButton(
                onPressed: () {
                  if (_controllers.values.any(
                    (controller) => controller.text.trim().isEmpty,
                  )) {
                    return;
                  }
                  Navigator.pop(
                    context,
                    _controllers.map(
                      (key, value) => MapEntry(key, value.text.trim()),
                    ),
                  );
                },
                child: const Text('提交申请'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ErrorCard extends StatelessWidget {
  const _ErrorCard({required this.message, required this.onRetry});
  final String message;
  final VoidCallback onRetry;
  @override
  Widget build(BuildContext context) => Card(
        child: ListTile(
          leading: const Icon(Icons.error_outline, color: Colors.red),
          title: Text(message),
          trailing:
              IconButton(onPressed: onRetry, icon: const Icon(Icons.refresh)),
        ),
      );
}
