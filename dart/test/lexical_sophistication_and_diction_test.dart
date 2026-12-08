import 'dart:convert';
import 'dart:io';
import 'package:lipimala/lipimala.dart';
import 'package:test/test.dart';

void _expectCloseOrEq(Object? actual, Object? expected, String label) {
  if (expected is Map<String, dynamic>) {
    expect(actual, isA<Map<String, Object?>>(), reason: label);
    final actMap = actual! as Map<String, Object?>;
    expect(actMap.keys.toSet(), expected.keys.toSet(), reason: label);
    for (final k in expected.keys) {
      _expectCloseOrEq(actMap[k], expected[k], '$label.$k');
    }
  } else if (expected is List<dynamic>) {
    expect(actual, isA<List<Object?>>(), reason: label);
    final actList = actual! as List<Object?>;
    expect(actList.length, expected.length, reason: label);
    for (var i = 0; i < expected.length; i++) {
      _expectCloseOrEq(actList[i], expected[i], '$label[$i]');
    }
  } else if (expected is double) {
    expect(actual, isA<num>(), reason: label);
    expect((actual! as num).toDouble(), closeTo(expected, 1e-14),
        reason: label);
  } else {
    expect(actual, expected, reason: label);
  }
}

void main() {
  test('lexicalSophistication matches shared vectors and validates inputs', () {
    final data = jsonDecode(
      File('test/lexical-sophistication-and-diction.json').readAsStringSync(),
    ) as Map<String, dynamic>;

    for (final item in data['sophisticationCases'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final refRaw = c['referenceFrequencies'] as Map<String, dynamic>;
      final refMap = <String, num>{
        for (final e in refRaw.entries) e.key: e.value as num,
      };
      final aoaRaw = c['ageOfAcquisition'] as Map<String, dynamic>?;
      final aoaMap = aoaRaw == null
          ? null
          : <String, num>{
              for (final e in aoaRaw.entries) e.key: e.value as num,
            };
      final res = lexicalSophistication(
        (c['tokens'] as List<dynamic>).cast<String>(),
        refMap,
        referenceTotal: c['referenceTotal'] as num?,
        thresholdPercentile: (c['thresholdPercentile'] as num?)?.toDouble(),
        frequencyThreshold: c['frequencyThreshold'] as num?,
        ageOfAcquisition: aoaMap,
        provenance: c['provenance'] as String?,
      );
      _expectCloseOrEq(res, c['expected'], c['name'] as String);
    }

    final ev = toAnalysisEvidence(
      lexicalSophistication(
        ['अग्नि', 'unknown'],
        {'अग्नि': 100},
        provenance: 'matched-corpus',
      ),
    );
    expect(ev['kind'], 'observed');
    expect(ev['coverage'], closeTo(0.5, 1e-14));

    expect(() => lexicalSophistication(['a'], {}), throwsArgumentError);
    expect(() => lexicalSophistication(['a'], {'a': 0}), throwsArgumentError);
    expect(
      () => lexicalSophistication(
        ['a'],
        {'a': 10},
        thresholdPercentile: 0.5,
        frequencyThreshold: 5,
      ),
      throwsArgumentError,
    );
    expect(
      () => lexicalSophistication(['a'], {'a': 10}, provenance: '   '),
      throwsArgumentError,
    );
  });

  test('dictionProfile matches shared vectors and validates inputs', () {
    final data = jsonDecode(
      File('test/lexical-sophistication-and-diction.json').readAsStringSync(),
    ) as Map<String, dynamic>;

    for (final item in data['dictionCases'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final rawTokens = (c['tokens'] as List<dynamic>)
          .map((e) => Map<String, Object?>.from(e as Map<String, dynamic>))
          .toList();
      final res = dictionProfile(
        rawTokens,
        provenance: c['provenance'] as String?,
      );
      _expectCloseOrEq(res, c['expected'], c['name'] as String);
    }

    final ev = toAnalysisEvidence(
      dictionProfile(
        [
          {'token': 'अग्नि', 'stratum': 'tatsama'},
          {'token': 'x'},
        ],
        provenance: 'lexicon-v1',
      ),
    );
    expect(ev['kind'], 'observed');
    expect(ev['coverage'], closeTo(0.5, 1e-14));

    expect(
        () => dictionProfile([
              {'token': ''}
            ]),
        throwsArgumentError);
    expect(
      () => dictionProfile([
        {'token': 'a', 'ambiguous': 'yes'}
      ]),
      throwsArgumentError,
    );
    expect(
      () => dictionProfile([
        {'token': 'a', 'stratum': '   '}
      ]),
      throwsArgumentError,
    );
    expect(
      () => dictionProfile([], provenance: '  '),
      throwsArgumentError,
    );
  });
}
