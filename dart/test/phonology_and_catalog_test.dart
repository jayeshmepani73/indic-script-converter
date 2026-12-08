import 'dart:convert';
import 'dart:io';

import 'package:lipimala/lipimala.dart';
import 'package:test/test.dart';

void main() {
  final data =
      jsonDecode(File('test/phonology-and-catalog.json').readAsStringSync())
          as Map<String, dynamic>;

  test(
      'Phonology, span composition, protection, accessibility, and catalog shared cases',
      () {
    final ev = data['evidence'] as List<dynamic>;
    expect(
      buildAnalysisEvidence(
        kind: 'observed',
        value: 0.875,
        unit: 'matra-ratio',
        numerator: 7,
        denominator: 8,
        coverage: 1,
        profile: 'sanskrit',
        formulaVersion: '1.0',
        provenance: 'Pingala / Paninian',
      ),
      ev[0],
    );
    expect(
      buildAnalysisEvidence(
        kind: 'unavailable',
        reason: 'No dictionary evidence',
        unit: 'item',
        coverage: 0,
      ),
      ev[1],
    );

    final cs = data['composeSpans'] as List<dynamic>;
    expect(
      composeScalarSpans(
        'abc',
        'axby',
        [
          [0, 1, 0, 2],
          [1, 2, 2, 3],
          [2, 3, 3, 4],
        ],
        'AXBYZ',
        [
          [0, 2, 0, 2],
          [2, 3, 2, 3],
          [3, 4, 3, 5],
        ],
      ),
      cs[0],
    );
    expect(
      composeScalarSpans(
        'abc',
        'ac',
        [
          [0, 1, 0, 1],
          [1, 2, 1, 1],
          [2, 3, 1, 2],
        ],
        'aZc',
        [
          [0, 1, 0, 1],
          [1, 1, 1, 2],
          [1, 2, 2, 3],
        ],
      ),
      cs[1],
    );

    for (final item in data['normalizationLayers'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(
        inspectNormalizationLayers(
            c['original'] as String, c['form'] as String),
        c,
      );
    }

    for (final item in data['atomicGroups'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(inspectAtomicGroups(c['original'] as String), c);
    }

    final ps = data['protectedSpans'] as List<dynamic>;
    expect(
      parseProtectedSpans(
          (ps[0] as Map<String, dynamic>)['original'] as String),
      ps[0],
    );
    expect(
      parseProtectedSpans(
          (ps[1] as Map<String, dynamic>)['original'] as String),
      ps[1],
    );
    expect(
      convertWithProtectedSpans(
        (ps[2] as Map<String, dynamic>)['original'] as String,
        'deva_to_latn_iast',
      ),
      ps[2],
    );
    expect(
      convertWithProtectedSpans(
        (ps[3] as Map<String, dynamic>)['original'] as String,
        'deva_to_latn_iast',
        protectedRanges: const [
          [7, 11],
        ],
      ),
      ps[3],
    );

    for (final item in data['accessibility'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(
        inspectAccessibilityMetadata(
          c['original'] as String,
          c['declaredLanguage'] as String,
        ),
        c,
      );
    }

    for (final item in data['ipa'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = inspectIpa(c['original'] as String);
      expect(r['status'], c['status']);
      expect(r['notation'], c['notation']);
      expect(r['segments'], c['segments']);
      expect(r['vowelToConsonantRatio'], c['vowelToConsonantRatio']);
      if (c['phonemeEntropyBits'] == null) {
        expect(r['phonemeEntropyBits'], isNull);
      } else {
        expect(
          r['phonemeEntropyBits']! as num,
          closeTo((c['phonemeEntropyBits'] as num).toDouble(), 1e-12),
        );
      }
    }

    final son = data['sonority'] as List<dynamic>;
    expect(
      inspectSonority(const [
        ['p', 'ɾ', 'eː', 'm'],
        ['k', 'ə'],
        ['m', 'ə', 'l'],
      ]),
      son[0],
    );
    expect(
      inspectSonority(const [
        ['s', 't', 'a'],
        ['k', '?'],
      ]),
      son[1],
    );

    for (final item in data['g2p'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(
        brahmicToIpa(
          c['original'] as String,
          language: c['language'] as String,
          schwaPolicy: c['schwaPolicy'] as String,
        ),
        c,
      );
    }

    final prof = data['profiles'] as Map<String, dynamic>;
    final summary = prof['summary'] as Map<String, dynamic>;
    final lp = listProfiles();
    expect(lp['profileCount'], summary['profileCount']);
    expect(lp['curatedCount'], summary['curatedCount']);
    expect(lp['uncuratedCount'], summary['uncuratedCount']);
    for (final item in prof['lookup'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(getProfile(c['id'] as String), c);
    }

    for (final item in data['scriptTraps'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(inspectScriptTraps(c['original'] as String), c);
    }

    for (final item in data['latinCollisions'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(
        resolveLatinCollision(c['token'] as String, c['scheme'] as String?),
        c,
      );
    }

    for (final item in data['sandhi'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(splitSanskritSandhi(c['original'] as String), c);
    }

    for (final item in data['morphology'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      expect(
        inspectMorphologyMarkers(
          c['original'] as String,
          c['language'] as String,
        ),
        c,
      );
    }
  });

  test('Phonology and catalog unavailable/validation edges', () {
    final bad = String.fromCharCode(0xD800);
    expect(inspectNormalizationLayers(bad)['status'], 'unavailable');
    expect(inspectAtomicGroups(bad)['status'], 'unavailable');
    expect(parseProtectedSpans(bad)['status'], 'unavailable');
    expect(convertWithProtectedSpans(bad, 'deva_to_latn_iast')['status'],
        'unavailable');
    expect(inspectAccessibilityMetadata(bad)['status'], 'unavailable');
    expect(inspectIpa(bad)['status'], 'unavailable');
    expect(brahmicToIpa(bad)['status'], 'unavailable');
    expect(inspectScriptTraps(bad)['status'], 'unavailable');
    expect(splitSanskritSandhi(bad)['status'], 'unavailable');
    expect(inspectMorphologyMarkers(bad)['status'], 'unavailable');
    expect(
        () => inspectNormalizationLayers('abc', 'NFKC'), throwsArgumentError);
    expect(() => buildAnalysisEvidence(kind: 'observed'), throwsArgumentError);
    expect(() => convertWithProtectedSpans('abc', 'unknown_target'),
        throwsArgumentError);
    expect(() => brahmicToIpa('क', language: 'klingon'), throwsArgumentError);
    expect(
        () => resolveLatinCollision('ṛ', 'unknownScheme'), throwsArgumentError);
  });

  test('Evidence adapter, rank precision contract, and explicit schwa policies',
      () {
    final evZero = toAnalysisEvidence(
      constraintSatisfaction(0, 4),
      unit: 'constraint-ratio',
      formulaVersion: '1.0',
      provenance: 'caller',
    );
    expect(evZero['kind'], 'observed');
    expect(evZero['value'], 0.0);
    expect(evZero['numerator'], 0);
    expect(evZero['denominator'], 4);
    expect(evZero['unit'], 'constraint-ratio');
    expect(evZero['formulaVersion'], '1.0');

    final evHerdan =
        toAnalysisEvidence(herdanC(['a', 'b', 'a']), unit: 'herdan-c');
    expect(evHerdan['kind'], 'observed');
    expect(evHerdan['numerator'], 2);
    expect(evHerdan['denominator'], 3);

    final evAks = toAnalysisEvidence(inspectAksaras('कमल'), unit: 'aksara');
    expect(evAks['kind'], 'observed');
    expect(evAks['value'], 3);

    final evUnavail = toAnalysisEvidence(herdanC(['a']));
    expect(evUnavail['kind'], 'unavailable');
    expect(evUnavail['value'], isNull);

    expect(
      () => spearmanRho([9007199254740992, 9007199254740991], [1, 2]),
      throwsArgumentError,
    );
    expect(
      () => kendallTauB([9007199254740992, 9007199254740991], [1, 2]),
      throwsArgumentError,
    );
    expect(
      spearmanExactIntegers(
        ['9007199254740992', '9007199254740993'],
        ['1', '2'],
      )['value']! as num,
      closeTo(1.0, 1e-12),
    );
    expect(
      kendallExactIntegers(
        ['9007199254740992', '9007199254740993'],
        ['1', '2'],
      )['value'],
      1.0,
    );
    expect(
      blandAltman([10000000000000000, 10000000000000002], [0, 0])['kind'],
      'observed',
    );

    expect(
      brahmicToIpa('कमल', language: 'hindi', schwaPolicy: 'none')['ipa'],
      '/kə.mə.lə/',
    );
    expect(
      brahmicToIpa('कमल', language: 'hindi', schwaPolicy: 'final')['ipa'],
      '/kə.məl/',
    );
    expect(
      inspectSyllables('कमल', language: 'hindi', schwaPolicy: 'none')['count'],
      3,
    );
    expect(
      inspectMatras('कमल', language: 'hindi', schwaPolicy: 'none')['pattern'],
      'LLL',
    );

    expect(brahmicToIpa('क्\u200d')['ipa'], '/k/');
    final khoja = brahmicToIpa('કુ૽', language: 'gujarati');
    expect(khoja['ipa'], '/qu/');
    expect(
      ((khoja['words']! as List<dynamic>)[0]
          as Map<String, dynamic>)['ambiguousReasons'],
      contains('khoja-arabic-convention-dependent'),
    );
    final extG2p = brahmicToIpa('कऺ');
    expect(extG2p['status'], 'uncertain');
    expect(
      ((extG2p['words']! as List<dynamic>)[0]
          as Map<String, dynamic>)['ambiguousReasons'],
      contains('unmapped-extended-vowel'),
    );

    expect(inspectMatras('')['status'], 'unavailable');
    expect(inspectMatras('')['matraCount'], isNull);
    expect(inspectMatras('क्')['status'], 'uncertain');
    expect(inspectMatras('क्')['matraCount'], isNull);
    expect(inspectMatras('ॲ')['status'], 'uncertain');
    expect(inspectMatras('ॲ')['matraCount'], isNull);
    expect(inspectMatras('ॲ')['uncertainSyllableCount'], 1);

    final hyph = indicReadability('कमलाला-कमलाला', language: 'hindi');
    expect(hyph['kind'], 'observed');
    expect(hyph['words'], 1);
    expect(hyph['polysyllabicWords'], 1);
    expect(
      () => indicReadability(String.fromCharCode(0xD800), language: 'klingon'),
      throwsRangeError,
    );

    expect(splitSanskritSandhi('કમલ')['status'], 'unavailable');
    expect(splitSanskritSandhi('કમલ')['inputScript'], 'Gujarati');
    expect(splitSanskritSandhi('123')['inputScript'], 'Other');

    final ipaWs = inspectIpa('/p\u3000a/');
    expect(ipaWs['status'], 'observed');
    expect(ipaWs['classifiedCount'], 2);
    final ipaSingle = inspectIpa('/p/')['phonemeEntropyBits']! as double;
    expect(ipaSingle, 0.0);
    expect(ipaSingle.isNegative, isFalse);
    final permZero =
        pairedPermutationTest([-0.0], iterations: 10, seed: 1)['observedSum']!
            as double;
    expect(permZero, 0.0);
    expect(permZero.isNegative, isFalse);
  });
}
