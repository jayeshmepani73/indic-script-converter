import 'dart:convert';
import 'dart:io';
import 'package:lipimala/lipimala.dart';
import 'package:test/test.dart';

void main() {
  test('Krippendorff alpha shared cases', () {
    final cases =
        jsonDecode(File('test/krippendorff-alpha.json').readAsStringSync())
            as List<dynamic>;
    for (final item in cases) {
      final c = item as Map<String, dynamic>;
      final ratings = (c['ratings'] as List<dynamic>)
          .map((row) => List<Object?>.from(row as List<dynamic>))
          .toList();
      final r = krippendorffAlpha(ratings, c['metric'] as String);
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['reason'], e['reason']);
      for (final k in [
        'unitCount',
        'evaluableUnitCount',
        'excludedUnitCount',
        'pairableRatingCount'
      ]) {
        expect(r[k], e[k]);
      }
      for (final k in [
        'value',
        'observedDisagreement',
        'expectedDisagreement',
        'rawAgreement'
      ]) {
        if (e[k] == null) {
          expect(r[k], isNull);
        } else {
          expect((r[k]! as num).toDouble(),
              closeTo((e[k] as num).toDouble(), 1e-12));
        }
      }
    }
    expect(
        () => krippendorffAlpha([
              ['a', 'b']
            ], 'unknown'),
        throwsArgumentError);
    expect(
        () => krippendorffAlpha([
              [1, 2]
            ], 'nominal'),
        throwsArgumentError);
    expect(
        () => krippendorffAlpha([
              ['a', 'b']
            ], 'interval'),
        throwsArgumentError);
    expect(
        () => krippendorffAlpha([
              [-1, 2]
            ], 'ratio'),
        throwsRangeError);
  });
}
