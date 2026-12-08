import 'dart:convert';
import 'dart:io';
import 'package:lipimala/lipimala.dart';
import 'package:test/test.dart';

void main() {
  test('target range utility uses shared vectors and validates inputs', () {
    final data =
        jsonDecode(File('test/target-range-utility.json').readAsStringSync())
            as Map<String, dynamic>;
    for (final item in data['cases'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final res = targetRangeUtility(
        c['input'] as num,
        c['target'] as num,
        c['tolerance'] as num,
        provenance: c['provenance'] as String?,
      );
      expect(res, c['expected'], reason: c['name'] as String);
    }

    final agg = aggregateFeatureUtilities([
      {
        'kind': 'observed',
        'weight': 1,
        'value':
            targetRangeUtility(525, 500, 100, provenance: 'cal-v1')['value'],
      },
      {
        'kind': 'observed',
        'weight': 1,
        'value':
            targetRangeUtility(500, 500, 100, provenance: 'cal-v1')['value'],
      },
    ]);
    expect(agg['kind'], 'observed');
    expect((agg['value']! as num).toDouble(), closeTo(0.875, 1e-14));

    expect(() => targetRangeUtility(double.nan, 0, 1), throwsArgumentError);
    expect(
        () => targetRangeUtility(0, double.infinity, 1), throwsArgumentError);
    expect(() => targetRangeUtility(0, 0, -1), throwsArgumentError);
    expect(
      () => targetRangeUtility(1, 0, 1, provenance: '   '),
      throwsArgumentError,
    );
  });

  test('reconciled Hindi HRS uses shared vectors and handles NFD and errors',
      () {
    final data = jsonDecode(File('test/hindi-hrs.json').readAsStringSync())
        as Map<String, dynamic>;
    for (final item in data['textCases'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final res =
          hindiHrs(c['text'] as String, language: c['language'] as String);
      expect(res, c['expected'], reason: c['name'] as String);
    }
    for (final item in data['countCases'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final inputs = (c['inputs'] as List<dynamic>).cast<int>();
      final res = hindiHrsFromCounts(
        inputs[0],
        inputs[1],
        inputs[2],
        inputs[3],
        inputs[4],
        inputs[5],
      );
      expect(res, c['expected'], reason: c['name'] as String);
    }

    final nfc = hindiHrs('केंद्र।', language: 'hindi');
    final nfd = hindiHrs('क\u0947\u0902द्र।', language: 'hindi');
    expect((nfc['hrs']! as Map<String, Object?>)['value'],
        (nfd['hrs']! as Map<String, Object?>)['value']);
    expect((nfc['hgl']! as Map<String, Object?>)['value'],
        (nfd['hgl']! as Map<String, Object?>)['value']);
    expect((nfc['hci']! as Map<String, Object?>)['value'],
        (nfd['hci']! as Map<String, Object?>)['value']);

    expect(hindiHrs(String.fromCharCode(0xD800))['kind'], 'unavailable');
    expect(() => hindiHrs('यह सरल वाक्य है।', language: 'klingon'),
        throwsRangeError);
    expect(() => hindiHrsFromCounts(1, 1, 1, 0, 1, 2), throwsRangeError);
    expect(() => hindiHrsFromCounts(-1, 1, 1, 0, 0, 0), throwsRangeError);
  });
}
