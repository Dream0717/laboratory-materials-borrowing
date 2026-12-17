import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hikrobot_labborrow/src/api.dart';
import 'package:hikrobot_labborrow/src/login_page.dart';
import 'package:hikrobot_labborrow/src/pages/inventory_page.dart';

class _InventoryApi extends LabBorrowApi {
  @override
  Future<dynamic> get(String path, {Map<String, String>? query}) async => {
        'type_tree': <dynamic>[],
      };
}

void main() {
  testWidgets('guest inventory explains query-only access', (tester) async {
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: InventoryPage(api: _InventoryApi(), isAuthenticated: false),
        ),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('访客仅可查询库存'), findsOneWidget);
    expect(find.text('没有匹配的库存'), findsOneWidget);
  });

  testWidgets('login page offers guest inventory lookup', (tester) async {
    await tester.pumpWidget(
      MaterialApp(
        home: LoginPage(api: LabBorrowApi(), onLogin: (_) async {}),
      ),
    );

    expect(find.text('访客查询库存'), findsOneWidget);
  });
}
