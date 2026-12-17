import 'package:material_ui/material_ui.dart';

import 'api.dart';
import 'pages/approvals_page.dart';
import 'pages/borrow_page.dart';
import 'pages/inventory_page.dart';
import 'pages/profile_page.dart';

class AppShell extends StatefulWidget {
  const AppShell({
    super.key,
    required this.api,
    required this.auth,
    required this.onLogout,
  });
  final LabBorrowApi api;
  final Map<String, String> auth;
  final Future<void> Function() onLogout;

  @override
  State<AppShell> createState() => _AppShellState();
}

class _AppShellState extends State<AppShell> {
  int _index = 0;

  bool get _isManager => const [
        'Master',
        'Admin',
        '总管',
        '管理员',
        'system',
      ].contains(widget.auth['staff_type']);

  @override
  Widget build(BuildContext context) {
    final pages = <Widget>[
      InventoryPage(api: widget.api, isAuthenticated: true),
      BorrowPage(api: widget.api),
      if (_isManager) ApprovalsPage(api: widget.api),
      ProfilePage(
        api: widget.api,
        auth: widget.auth,
        onLogout: widget.onLogout,
      ),
    ];
    final destinations = <NavigationDestination>[
      const NavigationDestination(
        icon: Icon(Icons.inventory_2_outlined),
        selectedIcon: Icon(Icons.inventory_2),
        label: '库存',
      ),
      const NavigationDestination(
        icon: Icon(Icons.assignment_outlined),
        selectedIcon: Icon(Icons.assignment),
        label: '我的借用',
      ),
      if (_isManager)
        const NavigationDestination(
          icon: Icon(Icons.fact_check_outlined),
          selectedIcon: Icon(Icons.fact_check),
          label: '审批',
        ),
      const NavigationDestination(
        icon: Icon(Icons.person_outline),
        selectedIcon: Icon(Icons.person),
        label: '我的',
      ),
    ];
    return Scaffold(
      appBar: AppBar(
        title: const Text('实验室物料借用'),
        actions: [
          IconButton(
            tooltip: '刷新',
            onPressed: () => setState(() {}),
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: IndexedStack(index: _index, children: pages),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        destinations: destinations,
        onDestinationSelected: (index) => setState(() => _index = index),
      ),
    );
  }
}
