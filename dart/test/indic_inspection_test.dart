import 'dart:convert';
import 'dart:io';

import 'package:lipimala/lipimala.dart';
import 'package:test/test.dart';

void main() {
  final data = jsonDecode(File('test/indic-inspection.json').readAsStringSync())
      as Map<String, dynamic>;

  test('Indic inspection shared cases', () {
    for (final item in data['aksaras'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final text = c['text'] as String;
      final r = inspectAksaras(text);
      expect(r['status'], 'observed');
      expect(r['count'], c['count']);
      expect(r['unitCount'], c['unitCount']);
      expect(r['boundaries'], c['boundaries']);
      expect(r['aksaras'], c['aksaras']);
      final units = r['units']! as List<Map<String, Object?>>;
      expect(units.map((u) => u['text']! as String).join(), text);
    }

    for (final item in data['conjuncts'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = inspectConjuncts(c['text'] as String);
      expect(r['status'], 'observed');
      for (final k in const [
        'rawViramaCount',
        'conjunctBondCount',
        'conjunctClusterCount',
        'terminalViramaCount',
        'zwnjBrokenViramaCount',
        'malformedViramaCount',
        'aksaraCount',
        'wordCount',
      ]) {
        expect(r[k], c[k]);
      }
      expect((r['conjunctBondsPerWord']! as Map<String, Object?>)['value'],
          c['conjunctBondsPerWord']);
      expect((r['conjunctBondsPer100Words']! as Map<String, Object?>)['value'],
          c['conjunctBondsPer100Words']);
    }

    for (final item in data['scriptSpans'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = inspectScriptSpans(c['text'] as String);
      expect(r['status'], 'observed');
      expect(r['spans'], c['spans']);
      expect(r['scriptedSpanCount'], c['scriptedSpanCount']);
      expect(r['scriptTransitions'], c['scriptTransitions']);
      expect((r['scriptTransitionRate']! as Map<String, Object?>)['value'],
          c['scriptTransitionRate']);
    }

    for (final item in data['latinSchemes'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = detectLatinSchemes(c['text'] as String);
      expect(r['kind'], c['kind']);
      expect(r['ambiguous'], c['ambiguous']);
      expect(r['bestCandidate'], c['bestCandidate']);
      expect(r['compatibleSchemes'], c['compatibleSchemes']);
    }
  });

  test('Indic inspection unavailable on lone surrogate', () {
    final bad = String.fromCharCode(0xD800);
    expect(inspectAksaras(bad)['status'], 'unavailable');
    expect(inspectConjuncts(bad)['status'], 'unavailable');
    expect(inspectScriptSpans(bad)['status'], 'unavailable');
    expect(detectLatinSchemes(bad)['kind'], 'unavailable');
    expect(inspectSyllables(bad)['status'], 'unavailable');
    expect(inspectMatras(bad)['status'], 'unavailable');
    expect(inspectTextCounts(bad)['status'], 'unavailable');
    expect(compressionRatio(bad)['kind'], 'unavailable');
  });

  test('Indic prosody, readability, compression, and diagnostics shared cases',
      () {
    final pData = jsonDecode(
            File('test/indic-prosody-readability.json').readAsStringSync())
        as Map<String, dynamic>;
    for (final item in pData['syllablesAndMatras'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final lang = c['language'] as String;
      final s = inspectSyllables(c['text'] as String, language: lang);
      final m = inspectMatras(
        c['text'] as String,
        language: lang,
        anusvaraAddsWeight: c['anusvaraAddsWeight'] as bool,
      );
      expect(s['count'], c['syllableCount']);
      final sTexts = (s['syllables']! as List<Map<String, Object?>>)
          .map((x) => x['text'])
          .toList();
      expect(sTexts, c['syllables']);
      expect(s['wordCount'], c['wordCount']);
      expect(s['polysyllabicWordCount'], c['polysyllabicWordCount']);
      expect(m['matraCount'], c['matraCount']);
      expect(m['pattern'], c['pattern']);
    }

    final hc = pData['hindiCountsCase'] as Map<String, dynamic>;
    final inputs = (hc['inputs'] as List<dynamic>).cast<int>();
    final hr = hindiReadabilityFromCounts(
        inputs[0], inputs[1], inputs[2], inputs[3], inputs[4]);
    expect(
        ((hr['awl']! as Map<String, Object?>)['value']! as num) -
            (hc['awl'] as num),
        inInclusiveRange(-1e-12, 1e-12));
    expect(
        ((hr['juk']! as Map<String, Object?>)['value']! as num) -
            (hc['juk'] as num),
        inInclusiveRange(-1e-12, 1e-12));
    expect(
        ((hr['rh1']! as Map<String, Object?>)['value']! as num) -
            (hc['rh1'] as num),
        inInclusiveRange(-1e-12, 1e-12));
    expect(
        ((hr['rh2']! as Map<String, Object?>)['value']! as num) -
            (hc['rh2'] as num),
        inInclusiveRange(-1e-12, 1e-12));

    for (final item in pData['mciCases'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = matraComplexityIndex(c['heavy'] as int, c['classified'] as int);
      expect(r['kind'], c['kind']);
      if (c['value'] == null) {
        expect(r['value'], isNull);
      } else {
        expect(
            r['value']! as num, closeTo((c['value'] as num).toDouble(), 1e-12));
      }
    }

    for (final item in pData['indicReadability'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = indicReadability(c['text'] as String,
          language: c['language'] as String);
      final rh1 = r['rh1']! as Map<String, Object?>;
      final rh2 = r['rh2']! as Map<String, Object?>;
      final mci = r['mci']! as Map<String, Object?>;
      expect(rh1['kind'], c['rh1Kind']);
      expect(rh2['kind'], c['rh2Kind']);
      if (c['rh1Value'] != null) {
        expect(rh1['value']! as num,
            closeTo((c['rh1Value'] as num).toDouble(), 1e-12));
      }
      if (c['rh2Value'] != null) {
        expect(rh2['value']! as num,
            closeTo((c['rh2Value'] as num).toDouble(), 1e-12));
      }
      expect(mci['value']! as num,
          closeTo((c['mciValue'] as num).toDouble(), 1e-12));
    }

    for (final item in pData['textCounts'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(inspectTextCounts(c['original'] as String), c);
    }

    for (final item in pData['compression'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = compressionRatio(c['original'] as String);
      expect(r['kind'], c['kind']);
      expect(r['uncompressedBytes'], c['uncompressedBytes']);
      expect(r['compressedBytes'], c['compressedBytes']);
      if (c['value'] == null) {
        expect(r['value'], isNull);
      } else {
        expect(
            r['value']! as num, closeTo((c['value'] as num).toDouble(), 1e-12));
      }
    }

    final d = pData['offsetDivergence'] as Map<String, dynamic>;
    expect(
        classifyOffsetDivergence(d['source'] as String, d['target'] as String),
        d);

    for (final item in pData['conversionLoss'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(
        inspectConversionLoss(
          c['source'] as String,
          c['rendered'] as String,
          c['profile'] as String,
          direction: c['direction'] as String,
        ),
        c,
      );
    }
  });
}
