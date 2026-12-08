import 'dart:convert';
import 'dart:io';

import 'package:lipimala/lipimala.dart';
import 'package:test/test.dart';

dynamic _load(String name) => jsonDecode(File('test/$name').readAsStringSync());

void _approx(Object? actual, Object? expected, {double tol = 1e-12}) {
  if (expected == null) {
    expect(actual, isNull);
  } else {
    expect((actual! as num).toDouble(),
        closeTo((expected as num).toDouble(), tol));
  }
}

void main() {
  test('ICC shared cases', () {
    final cases = _load('intraclass-correlation.json') as List<dynamic>;
    for (final item in cases) {
      final c = item as Map<String, dynamic>;
      final ratings = (c['ratings'] as List<dynamic>)
          .map((row) => (row as List<dynamic>).cast<num>())
          .toList();
      final r = intraclassCorrelation(ratings, form: c['form'] as String);
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['reason'], e['reason']);
      expect(r['targetCount'], e['targetCount']);
      expect(r['raterCount'], e['raterCount']);
      for (final key in ['value', 'msb', 'msw', 'msj', 'mse']) {
        _approx(r[key], e[key]);
      }
    }
    expect(
        () => intraclassCorrelation([
              [1, 2],
              [3, 4]
            ], form: 'bad'),
        throwsArgumentError);
    expect(
        () => intraclassCorrelation([
              [1, 2],
              [3]
            ]),
        throwsArgumentError);
  });

  test('Probability calibration shared cases', () {
    final cases = _load('probability-calibration.json') as List<dynamic>;
    for (final item in cases) {
      final c = item as Map<String, dynamic>;
      final exp = (c['expected'] as List<dynamic>).cast<bool?>();
      final probs = (c['probabilities'] as List<dynamic>).cast<num?>();
      final r =
          probabilityCalibration(exp, probs, numBins: c['numBins'] as int);
      final e = c['result'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['reason'], e['reason']);
      expect(r['evaluatedItems'], e['evaluatedItems']);
      for (final key in [
        'value',
        'ece',
        'mce',
        'brierScore',
        'meanProbability',
        'empiricalRate',
        'calibrationInTheLarge'
      ]) {
        _approx(r[key], e[key]);
      }
      final rBins = r['bins']! as List<Map<String, Object?>>;
      final eBins = e['bins'] as List<dynamic>;
      expect(rBins.length, eBins.length);
      for (var i = 0; i < rBins.length; i++) {
        final eb = eBins[i] as Map<String, dynamic>;
        expect(rBins[i]['count'], eb['count']);
        _approx(rBins[i]['meanProbability'], eb['meanProbability']);
        _approx(rBins[i]['empiricalRate'], eb['empiricalRate']);
        _approx(rBins[i]['gap'], eb['gap']);
      }
    }
    expect(() => probabilityCalibration([true], [1.5]), throwsRangeError);
    expect(() => probabilityCalibration([true], [0.5], numBins: 0),
        throwsRangeError);
  });

  test('Inference resampling shared cases', () {
    final data = _load('inference-resampling.json') as Map<String, dynamic>;
    for (final item in data['pairedPermutation'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = pairedPermutationTest(
        (c['differences'] as List<dynamic>).cast<num>(),
        iterations: c['iterations'] as int,
        seed: c['seed'] as int,
        alternative: c['alternative'] as String,
      );
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['extremeCount'], e['extremeCount']);
      _approx(r['value'], e['value']);
      _approx(r['observedSum'], e['observedSum']);
    }
    for (final item in data['clusterBootstrap'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final clusters = (c['clusters'] as List<dynamic>)
          .map((cl) => (cl as List<dynamic>).cast<num>())
          .toList();
      final r = clusterBootstrap(
        clusters,
        iterations: c['iterations'] as int,
        seed: c['seed'] as int,
        confidenceLevel: c['confidenceLevel'] as num,
      );
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['clusterCount'], e['clusterCount']);
      expect(r['observationCount'], e['observationCount']);
      for (final key in ['value', 'lower', 'upper', 'standardError']) {
        _approx(r[key], e[key]);
      }
    }
    expect(() => pairedPermutationTest([], alternative: 'bad'),
        throwsArgumentError);
    expect(() => clusterBootstrap([[]]), throwsArgumentError);
  });

  test('Latin readability shared cases', () {
    for (final item in _load('latin-readability.json') as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final args = c['args'] as List<dynamic>;
      late final Map<String, Object?> r;
      switch (c['fn'] as String) {
        case 'flesch_kincaid_grade':
          r = fleschKincaidGrade(
              args[0] as int, args[1] as int, args[2] as int);
        case 'flesch_reading_ease':
          r = fleschReadingEase(args[0] as int, args[1] as int, args[2] as int);
        case 'gunning_fog_index':
          r = gunningFogIndex(args[0] as int, args[1] as int, args[2] as int);
        case 'coleman_liau_index':
          r = colemanLiauIndex(args[0] as int, args[1] as int, args[2] as int);
        case 'automated_readability_index':
          r = automatedReadabilityIndex(
              args[0] as int, args[1] as int, args[2] as int);
        default:
          r = smogIndex(args[0] as int, args[1] as int,
              simplified: args[2] as bool);
      }
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['reason'], e['reason']);
      _approx(r['value'], e['value']);
    }
    expect(() => gunningFogIndex(5, 1, 6), throwsRangeError);
    expect(() => fleschKincaidGrade(-1, 1, 1), throwsRangeError);
  });

  test('Log ratio shared cases', () {
    for (final item in _load('log-ratio.json') as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = logRatio(
        c['countA'] as int,
        c['totalA'] as int,
        c['countB'] as int,
        c['totalB'] as int,
        smoothing: c['smoothing'] as num,
      );
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['reason'], e['reason']);
      _approx(r['value'], e['value']);
    }
    expect(() => logRatio(5, 4, 1, 2), throwsRangeError);
  });

  test('Lexical scaling shared cases', () {
    final data = _load('lexical-scaling.json') as Map<String, dynamic>;
    for (final item in data['zipf'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = zipfLawFit((c['frequencies'] as List<dynamic>).cast<int>());
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      for (final key in [
        'value',
        'exponentS',
        'constantC',
        'rSquared',
        'rmse'
      ]) {
        _approx(r[key], e[key]);
      }
    }
    for (final item in data['heaps'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = heapsLawFit(
        (c['tokenCounts'] as List<dynamic>).cast<int>(),
        (c['typeCounts'] as List<dynamic>).cast<int>(),
      );
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      for (final key in ['value', 'beta', 'constantK', 'rSquared', 'rmse']) {
        _approx(r[key], e[key]);
      }
    }
    for (final item in data['vocD'] as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = vocD(
        (c['tokens'] as List<dynamic>).cast<String>(),
        seed: c['seed'] as int,
        trials: c['trials'] as int,
        sampleSizes: (c['sampleSizes'] as List<dynamic>).cast<int>(),
      );
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['reason'], e['reason']);
      _approx(r['value'], e['value'], tol: 1e-9);
      _approx(r['sse'], e['sse'], tol: 1e-11);
    }
    expect(() => zipfLawFit([0, 2]), throwsRangeError);
    expect(() => heapsLawFit([10, 20], [11, 15]), throwsRangeError);
    expect(() => vocD(['a', 'b'], seed: 0), throwsRangeError);
  });

  test('Code switching shared cases', () {
    for (final item in _load('code-switching.json') as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final tokens = (c['tokens'] as List<dynamic>)
          .map((t) => Map<String, Object?>.from(t as Map<String, dynamic>))
          .toList();
      final r = codeSwitchRate(tokens);
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['languageSwitches'], e['languageSwitches']);
      expect(r['scriptTransitions'], e['scriptTransitions']);
      _approx(r['value'], e['value']);
      _approx(r['scriptTransitionRate'], e['scriptTransitionRate']);
    }
    expect(
        () => codeSwitchRate([
              {'language': '', 'script': 'Deva'}
            ]),
        throwsArgumentError);
  });

  test('Lexical density shared cases', () {
    for (final item in _load('lexical-density.json') as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r =
          lexicalDensity(c['lexicalCount'] as int, c['totalCount'] as int);
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['reason'], e['reason']);
      expect(r['numerator'], e['numerator']);
      expect(r['denominator'], e['denominator']);
      for (final key in ['value', 'proportion', 'percentage']) {
        _approx(r[key], e[key]);
      }
    }
    expect(() => lexicalDensity(5, 4), throwsRangeError);
  });

  test('Multiclass classification shared cases', () {
    for (final item
        in _load('multiclass-classification.json') as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = multiclassClassificationMetrics(
        (c['expected'] as List<dynamic>).cast<String?>(),
        (c['predicted'] as List<dynamic>).cast<String?>(),
        (c['labels'] as List<dynamic>).cast<String>(),
      );
      final e = c['result'] as Map<String, dynamic>;
      expect(r['matrix'], e['matrix']);
      expect(r['classCount'], e['classCount']);
      expect(r['totalCount'], e['totalCount']);
      expect(r['correctCount'], e['correctCount']);
      expect(r['totalItems'], e['totalItems']);
      expect(r['evaluatedItems'], e['evaluatedItems']);
      expect(r['excludedItems'], e['excludedItems']);
      _approx(r['coverage'], e['coverage']);
      expect((r['microF1']! as Map<String, Object?>)['kind'], e['microF1Kind']);
      _approx((r['microF1']! as Map<String, Object?>)['value'], e['microF1']);
      expect((r['macroF1']! as Map<String, Object?>)['kind'], e['macroF1Kind']);
      _approx((r['macroF1']! as Map<String, Object?>)['value'], e['macroF1']);
    }
    expect(() => multiclassClassificationMetrics(['c'], ['a'], ['a', 'b']),
        throwsArgumentError);
  });

  test('ROUGE-L shared cases', () {
    for (final item in _load('rouge-l.json') as List<dynamic>) {
      final c = item as Map<String, dynamic>;
      final r = rougeL(
        (c['candidate'] as List<dynamic>).cast<String>(),
        (c['reference'] as List<dynamic>).cast<String>(),
        (c['beta'] as num).toDouble(),
      );
      final e = c['expected'] as Map<String, dynamic>;
      expect(r['kind'], e['kind']);
      expect(r['reason'], e['reason']);
      expect(r['lcsLength'], e['lcsLength']);
      for (final key in ['value', 'precision', 'recall', 'fBeta']) {
        _approx(r[key], e[key]);
      }
    }
    expect(() => rougeL(['a'], ['a'], 0), throwsArgumentError);
  });
}
