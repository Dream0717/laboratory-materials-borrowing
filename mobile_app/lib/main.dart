import 'dart:async';

import 'package:material_ui/material_ui.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import 'src/api.dart';
import 'src/app_shell.dart';
import 'src/login_page.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const LabBorrowApp());
}

class LabBorrowApp extends StatefulWidget {
  const LabBorrowApp({super.key});

  @override
  State<LabBorrowApp> createState() => _LabBorrowAppState();
}

class _LabBorrowAppState extends State<LabBorrowApp> {
  final _storage = const FlutterSecureStorage();
  Map<String, String> _auth = {};
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _restoreSession();
  }

  Future<void> _restoreSession() async {
    final openid = await _storage.read(key: 'openid') ?? '';
    final session = await _storage.read(key: 'session') ?? '';
    if (openid.isNotEmpty && session.isNotEmpty) {
      _auth = {
        'openid': openid,
        'session': session,
        'user_id': await _storage.read(key: 'user_id') ?? '',
        'name': await _storage.read(key: 'name') ?? '',
        'real_name': await _storage.read(key: 'real_name') ?? '',
        'staff_type': await _storage.read(key: 'staff_type') ?? '',
        'staff_type_label': await _storage.read(key: 'staff_type_label') ?? '',
        'login_mode': await _storage.read(key: 'login_mode') ?? 'user',
      };
    }
    if (mounted) setState(() => _loading = false);
  }

  Future<void> _saveSession(Map<String, dynamic> data) async {
    _auth = data.map((key, value) => MapEntry(key, value?.toString() ?? ''));
    for (final entry in _auth.entries) {
      await _storage.write(key: entry.key, value: entry.value);
    }
    if (mounted) setState(() {});
  }

  Future<void> _logout() async {
    await _storage.deleteAll();
    if (mounted) setState(() => _auth = {});
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '实验室物料借用',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xff1556a8)),
        useMaterial3: true,
        scaffoldBackgroundColor: const Color(0xfff5f7fa),
        cardTheme: const CardThemeData(
          elevation: 0,
          margin: EdgeInsets.zero,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.all(Radius.circular(14)),
            side: BorderSide(color: Color(0xffe5eaf0)),
          ),
        ),
      ),
      home: _loading
          ? const Scaffold(body: Center(child: CircularProgressIndicator()))
          : _auth.isEmpty
              ? LoginPage(api: LabBorrowApi(), onLogin: _saveSession)
              : AppShell(
                  api: LabBorrowApi(
                    auth: _auth,
                    onSessionExpired: () => unawaited(_logout()),
                  ),
                  auth: _auth,
                  onLogout: _logout,
                ),
    );
  }
}
