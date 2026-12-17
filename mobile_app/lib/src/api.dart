import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;

const apiBaseUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue: 'https://dream.bj.cn',
);

class ApiException implements Exception {
  ApiException(this.message, {this.statusCode});
  final String message;
  final int? statusCode;

  @override
  String toString() => message;
}

bool isExpiredSessionResponse(int statusCode, String message) =>
    statusCode == 401 ||
    message.contains('会话') ||
    message.contains('请重新登录') ||
    message.contains('其他设备') ||
    message.contains('操作员不匹配');

class LabBorrowApi {
  LabBorrowApi({
    Map<String, String> auth = const {},
    void Function()? onSessionExpired,
  })  : _auth = auth,
        _onSessionExpired = onSessionExpired;
  final Map<String, String> _auth;
  final void Function()? _onSessionExpired;
  bool _sessionExpiryReported = false;

  Map<String, String> get _headers => {
        'Accept': 'application/json',
        'language': 'zh-hans',
        if (_auth['openid']?.isNotEmpty == true) 'token': _auth['openid']!,
        if (_auth['user_id']?.isNotEmpty == true) 'operator': _auth['user_id']!,
        if (_auth['session']?.isNotEmpty == true) 'session': _auth['session']!,
      };

  Uri _uri(String path, [Map<String, String>? query]) =>
      Uri.parse('$apiBaseUrl/$path').replace(queryParameters: query);

  dynamic _decode(http.Response response) {
    dynamic body;
    try {
      body = jsonDecode(utf8.decode(response.bodyBytes));
    } catch (_) {
      body = null;
    }
    if (response.statusCode >= 400) {
      final detail = body is Map ? body['detail'] ?? body['msg'] : null;
      final message = detail?.toString() ?? '请求失败（${response.statusCode}）';
      if (isExpiredSessionResponse(response.statusCode, message)) {
        if (!_sessionExpiryReported) {
          _sessionExpiryReported = true;
          _onSessionExpired?.call();
        }
        throw ApiException('登录状态已失效，请重新登录', statusCode: response.statusCode);
      }
      throw ApiException(message, statusCode: response.statusCode);
    }
    if (body is Map && body['code']?.toString() != '200') {
      throw ApiException(
        body['detail']?.toString() ?? body['msg']?.toString() ?? '操作失败',
      );
    }
    return body;
  }

  Future<dynamic> get(String path, {Map<String, String>? query}) async {
    try {
      final response = await http.get(_uri(path, query), headers: _headers);
      return _decode(response);
    } on SocketException {
      throw ApiException('无法连接服务器，请检查网络');
    }
  }

  Future<dynamic> post(String path, [Map<String, dynamic>? data]) async {
    try {
      final response = await http.post(
        _uri(path),
        headers: {..._headers, 'Content-Type': 'application/json'},
        body: jsonEncode(data ?? {}),
      );
      return _decode(response);
    } on SocketException {
      throw ApiException('无法连接服务器，请检查网络');
    }
  }

  Future<dynamic> upload(
    String path,
    File file, {
    String field = 'file',
  }) async {
    try {
      final request = http.MultipartRequest('POST', _uri(path))
        ..headers.addAll(_headers);
      request.files.add(await http.MultipartFile.fromPath(field, file.path));
      final streamed = await request.send();
      final response = await http.Response.fromStream(streamed);
      return _decode(response);
    } on SocketException {
      throw ApiException('无法连接服务器，请检查网络');
    }
  }

  Future<Map<String, dynamic>> login(String name, String password) async {
    final response = await http.post(
      _uri('login/'),
      headers: const {
        'Accept': 'application/json',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({'name': name.trim(), 'password': password}),
    );
    final result = _decode(response) as Map<String, dynamic>;
    return Map<String, dynamic>.from(result['data'] as Map);
  }
}

List<Map<String, dynamic>> rowsOf(dynamic value) {
  if (value is List) {
    return value.whereType<Map>().map(Map<String, dynamic>.from).toList();
  }
  if (value is Map) {
    final results = value['results'];
    if (results is List) return rowsOf(results);
  }
  return [];
}

String stringOf(dynamic value, [String fallback = '—']) =>
    value == null || value.toString().trim().isEmpty
        ? fallback
        : value.toString();
