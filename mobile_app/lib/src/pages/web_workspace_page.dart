import 'package:material_ui/material_ui.dart';
import 'package:webview_flutter/webview_flutter.dart';

import '../api.dart';

class WebWorkspacePage extends StatefulWidget {
  const WebWorkspacePage({super.key, required this.auth});
  final Map<String, String> auth;

  @override
  State<WebWorkspacePage> createState() => _WebWorkspacePageState();
}

class _WebWorkspacePageState extends State<WebWorkspacePage> {
  late final WebViewController _controller;
  bool _loading = true;
  bool _bridged = false;

  String _quoted(String value) =>
      "'${value.replaceAll('\\', '\\\\').replaceAll("'", "\\'")}'";

  @override
  void initState() {
    super.initState();
    _controller = WebViewController()
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..setBackgroundColor(const Color(0xfff5f7fa))
      ..setNavigationDelegate(
        NavigationDelegate(
          onPageFinished: (_) async {
            if (!_bridged) {
              _bridged = true;
              final values = <String, String>{
                'auth': '1',
                'openid': widget.auth['openid'] ?? '',
                'session': widget.auth['session'] ?? '',
                'login_id': widget.auth['user_id'] ?? '',
                'login_name': widget.auth['name'] ?? '',
                'real_name': widget.auth['real_name'] ?? '',
                'staff_type': widget.auth['staff_type'] ?? '',
                'staff_type_label': widget.auth['staff_type_label'] ?? '',
                'login_mode': widget.auth['login_mode'] ?? 'user',
                'lang': 'zh-hans',
              };
              // Quasar LocalStorage uses a typed value prefix. Keep the session in origin storage,
              // never in a URL or navigation history.
              final writes = values.entries
                  .map(
                    (entry) =>
                        'localStorage.setItem(${_quoted(entry.key)}, ${_quoted('__q_strn|${entry.value}')});',
                  )
                  .join();
              await _controller.runJavaScript('$writes location.reload();');
            } else if (mounted) {
              setState(() => _loading = false);
            }
          },
          onWebResourceError: (error) {
            if (!mounted || error.isForMainFrame != true) return;
            setState(() => _loading = false);
          },
        ),
      )
      ..loadRequest(Uri.parse('$apiBaseUrl/#/stock/stocklist'));
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(
          title: const Text('完整业务功能'),
          actions: [
            IconButton(
              onPressed: () => _controller.reload(),
              icon: const Icon(Icons.refresh),
            ),
          ],
        ),
        body: Stack(
          children: [
            WebViewWidget(controller: _controller),
            if (_loading)
              const Align(
                alignment: Alignment.topCenter,
                child: LinearProgressIndicator(),
              ),
          ],
        ),
      );
}
