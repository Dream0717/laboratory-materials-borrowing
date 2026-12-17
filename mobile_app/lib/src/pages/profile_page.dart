import 'package:material_ui/material_ui.dart';

import '../api.dart';
import 'web_workspace_page.dart';

class ProfilePage extends StatefulWidget {
  const ProfilePage({
    super.key,
    required this.api,
    required this.auth,
    required this.onLogout,
  });
  final LabBorrowApi api;
  final Map<String, String> auth;
  final Future<void> Function() onLogout;
  @override
  State<ProfilePage> createState() => _ProfilePageState();
}

class _ProfilePageState extends State<ProfilePage> {
  Map<String, dynamic> _profile = {};
  List<Map<String, dynamic>> _materials = [];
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
      final values = await Future.wait([
        widget.api.get('staff/me/'),
        widget.api.get('labborrow/profile/'),
      ]);
      if (mounted) {
        setState(() {
          _profile = Map<String, dynamic>.from(values[0] as Map);
          _materials = rowsOf((values[1] as Map)['my_borrows']);
        });
      }
    } catch (error) {
      if (mounted) setState(() => _error = error.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _editProfile() async {
    final email = TextEditingController(text: stringOf(_profile['email'], ''));
    final password = TextEditingController();
    final confirm = TextEditingController();
    final result = await showDialog<Map<String, String>>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('更新个人资料'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: email,
                keyboardType: TextInputType.emailAddress,
                decoration: const InputDecoration(labelText: '邮箱'),
              ),
              TextField(
                controller: password,
                obscureText: true,
                decoration: const InputDecoration(labelText: '新密码（可留空）'),
              ),
              TextField(
                controller: confirm,
                obscureText: true,
                decoration: const InputDecoration(labelText: '确认新密码'),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('取消'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, {
              'email': email.text.trim(),
              'password': password.text,
              'password2': confirm.text,
            }),
            child: const Text('保存'),
          ),
        ],
      ),
    );
    email.dispose();
    password.dispose();
    confirm.dispose();
    if (result == null) return;
    try {
      await widget.api.post('staff/me/update/', result);
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('资料已更新')));
      }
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
            Card(
              child: Padding(
                padding: const EdgeInsets.all(18),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        const CircleAvatar(child: Icon(Icons.person)),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                stringOf(
                                  _profile['real_name'],
                                  stringOf(
                                    widget.auth['real_name'],
                                    stringOf(
                                      _profile['staff_name'],
                                      stringOf(widget.auth['name']),
                                    ),
                                  ),
                                ),
                                style: Theme.of(context).textTheme.titleLarge,
                              ),
                              Text(
                                stringOf(
                                  _profile['staff_type_label'],
                                  stringOf(widget.auth['staff_type_label']),
                                ),
                                style: Theme.of(context).textTheme.bodySmall,
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                    const Divider(height: 26),
                    Text(
                      '账号：${stringOf(_profile['staff_name'], stringOf(widget.auth['name']))}',
                    ),
                    Text('邮箱：${stringOf(_profile['email'], '未填写')}'),
                    Text('借用物料：${_materials.length} 件'),
                    const SizedBox(height: 12),
                    OutlinedButton.icon(
                      onPressed: _editProfile,
                      icon: const Icon(Icons.manage_accounts_outlined),
                      label: const Text('修改邮箱 / 密码'),
                    ),
                    OutlinedButton.icon(
                      onPressed: () => Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (_) => WebWorkspacePage(auth: widget.auth),
                        ),
                      ),
                      icon: const Icon(Icons.open_in_browser),
                      label: const Text('打开完整业务功能'),
                    ),
                  ],
                ),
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
            if (_loading)
              const Center(
                child: Padding(
                  padding: EdgeInsets.all(20),
                  child: CircularProgressIndicator(),
                ),
              ),
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 12),
              child:
                  Text('我的物料', style: TextStyle(fontWeight: FontWeight.w700)),
            ),
            if (_materials.isEmpty && !_loading)
              const Card(
                child:
                    Padding(padding: EdgeInsets.all(18), child: Text('暂无物料记录')),
              ),
            for (final row in _materials)
              Card(
                margin: const EdgeInsets.only(bottom: 10),
                child: ListTile(
                  leading: const Icon(Icons.qr_code_2),
                  title: Text(stringOf(row['product_name'])),
                  subtitle: Text(
                    '${stringOf(row['serial_no'])} · 到期 ${stringOf(row['due_date'])}',
                  ),
                  trailing: Text(stringOf(row['status'])),
                ),
              ),
            const SizedBox(height: 14),
            OutlinedButton.icon(
              onPressed: widget.onLogout,
              icon: const Icon(Icons.logout),
              label: const Text('退出登录'),
            ),
          ],
        ),
      );
}
