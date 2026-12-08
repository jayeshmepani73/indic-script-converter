import 'dart:convert';
import 'dart:io';
import 'package:lipimala/lipimala.dart';
import 'package:test/test.dart';

void _assertCloseOrEq(Object? actual, Object? expected, [String label = '']) {
  if (expected is List) {
    expect(actual, isA<List<Object?>>(), reason: label);
    final actualList = actual! as List<Object?>;
    expect(actualList.length, expected.length, reason: label);
    for (var i = 0; i < expected.length; i++) {
      _assertCloseOrEq(actualList[i], expected[i], '$label[$i]');
    }
  } else if (expected is Map) {
    expect(actual, isA<Map<Object?, Object?>>(), reason: label);
    final actualMap = actual! as Map<Object?, Object?>;
    expect(actualMap.keys.toSet(), expected.keys.toSet(), reason: label);
    for (final entry in expected.entries) {
      _assertCloseOrEq(
          actualMap[entry.key], entry.value, '$label.${entry.key}');
    }
  } else if (expected is double) {
    expect(actual, isA<num>(), reason: label);
    expect((actual! as num).toDouble(), closeTo(expected, 1e-12),
        reason: label);
  } else {
    expect(actual, expected, reason: label);
  }
}

void main() {
  test('pure-code closures match shared vectors', () {
    final data =
        jsonDecode(File('test/pure-code-closures.json').readAsStringSync())
            as Map<String, dynamic>;

    final rl = data['rougeLVariants'] as Map<String, dynamic>;
    final rlCand = (rl['candidate'] as List<dynamic>).cast<String>();
    final rlRefs = (rl['references'] as List<dynamic>)
        .map((r) => (r as List<dynamic>).cast<String>())
        .toList();
    final rlBeta = (rl['beta'] as num).toDouble();
    _assertCloseOrEq(
        rougeLBestReference(rlCand, rlRefs, rlBeta), rl['best'], 'rougeL.best');
    _assertCloseOrEq(rougeLPooledRecall(rlCand, rlRefs, rlBeta), rl['pooled'],
        'rougeL.pooled');
    _assertCloseOrEq(rougeLJackknife(rlCand, rlRefs, rlBeta), rl['jackknife'],
        'rougeL.jackknife');
    _assertCloseOrEq(
      rougeLJackknife([
        'a',
        'b'
      ], [
        ['a', 'b']
      ], 1),
      rl['singleRefUnavailable'],
      'rougeL.singleRefUnavailable',
    );
    _assertCloseOrEq(
      rougeLBestReference(['a', 'b'], [], 1),
      rl['emptyRefs'],
      'rougeL.emptyRefs',
    );

    final sm = data['smoothing'] as Map<String, dynamic>;
    _assertCloseOrEq(
      corpusBleu([
        ['a', 'b', 'c']
      ], [
        [
          ['a', 'd', 'c']
        ]
      ], 3, 'floor', 0.1),
      sm['bleuFloor'],
      'smoothing.bleuFloor',
    );
    _assertCloseOrEq(
      corpusBleu([
        ['a', 'b', 'c']
      ], [
        [
          ['a', 'd', 'c']
        ]
      ], 3, 'add-one'),
      sm['bleuAddOne'],
      'smoothing.bleuAddOne',
    );
    _assertCloseOrEq(
      corpusBleu([
        ['a', 'b', 'c']
      ], [
        [
          ['a', 'd', 'c']
        ]
      ], 3, 'exponential'),
      sm['bleuExponential'],
      'smoothing.bleuExponential',
    );
    _assertCloseOrEq(
      selfBleu([
        ['a', 'b', 'c'],
        ['a', 'd', 'c']
      ], 3, 'floor', 0.2),
      sm['selfBleuFloor'],
      'smoothing.selfBleuFloor',
    );
    _assertCloseOrEq(
      chrf(['a', 'b', 'c'], ['a', 'd', 'c'], 3, 2, 'floor', 0.1),
      sm['chrfFloor'],
      'smoothing.chrfFloor',
    );
    _assertCloseOrEq(
      chrf(['a', 'b', 'c'], ['a', 'd', 'c'], 3, 2, 'add-one'),
      sm['chrfAddOne'],
      'smoothing.chrfAddOne',
    );
    _assertCloseOrEq(
      chrf(['a', 'b', 'c'], ['a', 'd', 'c'], 3, 2, 'laplace'),
      sm['chrfLaplace'],
      'smoothing.chrfLaplace',
    );

    final jsd = data['jsdProbabilities'] as Map<String, dynamic>;
    _assertCloseOrEq(
      jensenShannonDivergenceFromProbabilities([0.25, 0.75], [0.25, 0.75]),
      jsd['identical'],
      'jsd.identical',
    );
    _assertCloseOrEq(
      jensenShannonDivergenceFromProbabilities([1, 0], [0, 1]),
      jsd['disjoint'],
      'jsd.disjoint',
    );
    _assertCloseOrEq(
      jensenShannonDivergenceFromProbabilities(
          [0.7, 0.2, 0.1], [0.1, 0.4, 0.5]),
      jsd['asymmetric'],
      'jsd.asymmetric',
    );
    _assertCloseOrEq(
      jensenShannonDivergenceFromProbabilities([], []),
      jsd['empty'],
      'jsd.empty',
    );

    final lv = data['louvainResolutionAndNull'] as Map<String, dynamic>;
    final units = (lv['units'] as List<dynamic>).cast<String>();
    _assertCloseOrEq(
      cooccurrenceModularity(units, 1, [0, 0, 1, 1], 0.5),
      lv['modLowRes'],
      'louvain.modLowRes',
    );
    _assertCloseOrEq(
      cooccurrenceModularity(units, 1, [0, 0, 1, 1], 1.5),
      lv['modHighRes'],
      'louvain.modHighRes',
    );
    _assertCloseOrEq(
      cooccurrenceLocalMove(units, 1, 5, 1.5),
      lv['localMoveHighRes'],
      'louvain.localMoveHighRes',
    );
    _assertCloseOrEq(
      cooccurrenceLouvain(units, 1, 5, 3, 1.5),
      lv['louvainHighRes'],
      'louvain.louvainHighRes',
    );
    _assertCloseOrEq(
      cooccurrenceLouvainNullComparison(
        units,
        1,
        5,
        3,
        resolution: 1,
        nullIterations: 15,
        seed: 7,
        nullModel: 'configuration-model',
      ),
      lv['nullConfigModel'],
      'louvain.nullConfigModel',
    );
    _assertCloseOrEq(
      cooccurrenceLouvainNullComparison(
        units,
        1,
        5,
        3,
        resolution: 1,
        nullIterations: 15,
        seed: 7,
        nullModel: 'sequence-permutation',
      ),
      lv['nullSeqPerm'],
      'louvain.nullSeqPerm',
    );
    _assertCloseOrEq(
      cooccurrenceLouvainNullComparison(
        ['a'],
        1,
        5,
        3,
        resolution: 1,
        nullIterations: 5,
        seed: 1,
      ),
      lv['nullUnavailable'],
      'louvain.nullUnavailable',
    );

    final ca = data['constraintsArrangements'] as Map<String, dynamic>;
    _assertCloseOrEq(
      evaluateBoundaryArrangements(
        ['a', 'b', 'c', 'd'],
        minSegmentLength: 1,
        maxSegmentLength: 2,
        requiredBoundaries: [2],
        forbiddenBoundaries: [1],
        includeArrangements: true,
      ),
      ca['enumBoundary'],
      'constraints.enumBoundary',
    );
    _assertCloseOrEq(
      evaluateBoundaryArrangements(
        ['k', 'a', 'm', 'a'],
        allowedSegments: [
          ['k', 'a'],
          ['m', 'a'],
          ['k', 'a', 'm', 'a']
        ],
        includeArrangements: true,
      ),
      ca['allowedSegments'],
      'constraints.allowedSegments',
    );
    _assertCloseOrEq(
      evaluateBoundaryArrangements(
        ['a', 'b', 'c'],
        requiredBoundaries: [1],
        forbiddenBoundaries: [1],
        includeArrangements: true,
      ),
      ca['infeasible'],
      'constraints.infeasible',
    );
    _assertCloseOrEq(
      evaluateBoundaryArrangements([]),
      ca['empty'],
      'constraints.empty',
    );
    _assertCloseOrEq(
      evaluateConstraintMatrix([
        [true, true],
        [true, false],
        [false, true],
        [true, true]
      ]),
      ca['matrix'],
      'constraints.matrix',
    );
    _assertCloseOrEq(
      evaluateConstraintMatrix([]),
      ca['matrixEmpty'],
      'constraints.matrixEmpty',
    );
  });

  test('TransliterationResult scalarSpans and toAnalysisEvidence adaptation',
      () {
    final envelopes = [
      'Kṛṣṇa ā́tman ḷa'.toDevanagari(),
      'Kṛṣṇa'.toDevanagari(
        options: const IastToDevanagariOptions(embedExactSourceMetadata: true),
      ),
      'Kṛṣṇa namaste'.toGujarati(),
      'Kṛṣṇa namaste'.toPlainEnglish(),
      'कमल खिलता है'.toPlainEnglishFromDevanagariResult(),
      'નમસ્તે દુનિયા'.toHunterianFromGujaratiResult(),
      ''.toDevanagari(),
    ];
    for (final env in envelopes) {
      expect(env.scalarSpans, isNotNull);
      final part = validateScalarSpanPartition(
          env.original, env.rendered, env.scalarSpans!);
      expect(part['valid'], true);
      final rt = TransliterationResult.fromJson(env.toJson());
      expect(rt.scalarSpans, env.scalarSpans);
    }

    expect(envelopes[0].scalarSpans!.length, 5);
    expect(envelopes[1].scalarSpans!.length, 2);
    expect(envelopes[1].scalarSpans![1][0], envelopes[1].scalarSpans![1][1]);
    expect(envelopes[6].scalarSpans, isEmpty);

    final ng = toAnalysisEvidence(ngramStatistics(['a', 'b', 'a'], 1),
        profile: 'test');
    expect(ng['kind'], 'observed');
    expect(ng['numerator'], 2);
    expect(ng['denominator'], 3);

    final cal = toAnalysisEvidence(
        probabilityCalibration([true, false], [0.9, 0.1], numBins: 2));
    expect(cal['kind'], 'observed');
    expect((cal['value']! as num).toDouble(), closeTo(0.1, 1e-12));

    expect(
      toAnalysisEvidence(
          cooccurrenceLouvain(['a', 'b', 'a', 'b'], 1, 5, 3))['kind'],
      'observed',
    );
    final hrsEv =
        toAnalysisEvidence(hindiHrs('यह सरल वाक्य है।', language: 'hindi'));
    expect(hrsEv['kind'], 'observed');
    expect(hrsEv['profile'], 'hindi');
    final irEv = toAnalysisEvidence(
        indicReadability('यह सरल वाक्य है।', language: 'hindi'));
    expect(irEv['kind'], 'observed');
    expect(irEv['profile'], 'hi');
    final rlEv = toAnalysisEvidence(rougeL(['a', 'b'], ['a', 'c']));
    expect(rlEv['kind'], 'observed');
    expect((rlEv['value']! as num).toDouble(), closeTo(0.5, 1e-12));

    expect(
        () => corpusBleu([
              ['a']
            ], [
              [
                ['a']
              ]
            ], 1, 'bad'),
        throwsArgumentError);
    expect(() => chrf(['a'], ['a'], 1, 2, 'exponential'), throwsArgumentError);
    expect(
      () => jensenShannonDivergenceFromProbabilities([0.4, 0.4], [0.5, 0.5]),
      throwsRangeError,
    );
    expect(() => cooccurrenceLouvain(['a', 'b'], 1, 5, 3, 0), throwsRangeError);
    expect(
      () => cooccurrenceLouvainNullComparison(['a', 'b'], 1, 5, 3,
          nullModel: 'bad'),
      throwsArgumentError,
    );
    expect(
      () => evaluateBoundaryArrangements(['a', 'b'], requiredBoundaries: [2]),
      throwsRangeError,
    );
    expect(
      () => evaluateConstraintMatrix([
        [true],
        [true, false]
      ]),
      throwsArgumentError,
    );
  });
}
