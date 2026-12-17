import 'package:flutter_test/flutter_test.dart';
import 'package:hikrobot_labborrow/src/api.dart';

void main() {
  group('API response helpers', () {
    test('extracts direct lists', () {
      expect(
        rowsOf([
          {'id': 7},
        ]),
        [
          {'id': 7},
        ],
      );
    });

    test('extracts paginated results', () {
      expect(
        rowsOf({
          'count': 1,
          'results': [
            {'serial_no': 'AB123'},
          ],
        }),
        [
          {'serial_no': 'AB123'},
        ],
      );
    });

    test('handles missing rows and display values', () {
      expect(rowsOf({'results': 'invalid'}), isEmpty);
      expect(stringOf(null), '—');
      expect(stringOf('  '), '—');
      expect(stringOf('pending'), 'pending');
    });

    test('recognizes expired sessions without treating permissions as expiry',
        () {
      expect(isExpiredSessionResponse(403, '登录已失效，请重新登录'), isTrue);
      expect(isExpiredSessionResponse(403, '无权处理该申请'), isFalse);
      expect(isExpiredSessionResponse(401, '未授权'), isTrue);
    });
  });
}
