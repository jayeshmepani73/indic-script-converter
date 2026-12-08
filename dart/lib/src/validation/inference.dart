import 'dart:math' as math;

const _m1 = 2147483563;
const _a1 = 40014;
const _q1 = 53668;
const _r1 = 12211;

const _m2 = 2147483399;
const _a2 = 40692;
const _q2 = 52774;
const _r2 = 3791;

const _zMax = 2147483562;

class _LecuyerRng {
  _LecuyerRng(int seed)
      : s1 = seed,
        s2 = (seed % (_m2 - 1)) + 1;

  int s1;
  int s2;

  int nextInt() {
    final k1 = s1 ~/ _q1;
    s1 = _a1 * (s1 - k1 * _q1) - k1 * _r1;
    if (s1 < 0) s1 += _m1;
    final k2 = s2 ~/ _q2;
    s2 = _a2 * (s2 - k2 * _q2) - k2 * _r2;
    if (s2 < 0) s2 += _m2;
    var z = s1 - s2;
    if (z < 1) z += _zMax;
    return z - 1;
  }

  int nextBelow(int bound) {
    final limit = _zMax - (_zMax % bound);
    while (true) {
      final value = nextInt();
      if (value < limit) return value % bound;
    }
  }

  int nextBit() => nextInt() & 1;
}

const _labels = {
  'two-sided': 'two-sided absolute sum',
  'greater': 'greater signed sum',
  'less': 'less signed sum',
};

/// Deterministic Monte Carlo paired sign-flip permutation test.
Map<String, Object?> pairedPermutationTest(List<num> differences,
    {int iterations = 10000, int seed = 1, String alternative = 'two-sided'}) {
  final label = _labels[alternative];
  if (label == null) {
    throw ArgumentError('Unknown alternative');
  }
  for (final d in differences) {
    if (!d.isFinite) {
      throw RangeError('Differences must be finite numbers');
    }
  }
  if (iterations < 1 || iterations > 1000000) {
    throw RangeError('Iterations must be an integer in [1, 1000000]');
  }
  if (seed < 1 || seed > _zMax) {
    throw RangeError('Seed must be an integer in [1, 2147483562]');
  }
  final n = differences.length;
  final base = <String, Object?>{
    'pairCount': n,
    'iterations': iterations,
    'seed': seed,
    'alternative': label,
    'method': 'monte carlo paired sign flips',
    'pValueFormula': '(extremeCount + 1) / (iterations + 1)',
  };
  if (n == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'No paired differences',
      'observedSum': null,
      'extremeCount': 0,
    };
  }
  final vals = differences.map((d) => d == 0 ? 0.0 : d.toDouble()).toList();
  var observed = 0.0;
  for (final d in vals) {
    observed += d;
  }
  if (observed == 0.0) {
    observed = 0.0;
  }
  if (!observed.isFinite) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Paired difference sum exceeds finite numeric range',
      'observedSum': null,
      'extremeCount': 0,
    };
  }
  final rng = _LecuyerRng(seed);
  var extreme = 0;
  for (var it = 0; it < iterations; it++) {
    var total = 0.0;
    for (var i = 0; i < n; i++) {
      total += rng.nextBit() == 1 ? vals[i] : -vals[i];
    }
    if (!total.isFinite) {
      return {
        ...base,
        'kind': 'unavailable',
        'value': null,
        'reason': 'Permuted sum exceeds finite numeric range',
        'observedSum': observed,
        'extremeCount': 0,
      };
    }
    if (alternative == 'two-sided') {
      if (total.abs() >= observed.abs()) extreme++;
    } else if (alternative == 'greater') {
      if (total >= observed) extreme++;
    } else if (total <= observed) {
      extreme++;
    }
  }
  return {
    ...base,
    'kind': 'observed',
    'value': (extreme + 1) / (iterations + 1),
    'reason': null,
    'observedSum': observed,
    'extremeCount': extreme,
  };
}

double _quantile(List<double> sortedValues, double p) {
  final h = (sortedValues.length - 1) * p;
  final lo = h.floor();
  final hi = h.ceil();
  final frac = h - lo;
  final a = sortedValues[lo];
  final b = sortedValues[hi];
  if (a == b) return a;
  return a * (1 - frac) + b * frac;
}

/// Cluster-level percentile bootstrap confidence interval for the grand mean.
Map<String, Object?> clusterBootstrap(List<List<num>> clusters,
    {int iterations = 2000, int seed = 1, num confidenceLevel = 0.95}) {
  for (final cluster in clusters) {
    if (cluster.isEmpty) {
      throw ArgumentError('Clusters must be nonempty');
    }
    for (final x in cluster) {
      if (!x.isFinite) {
        throw RangeError('Observations must be finite numbers');
      }
    }
  }
  if (iterations < 1 || iterations > 100000) {
    throw RangeError('Iterations must be an integer in [1, 100000]');
  }
  if (seed < 1 || seed > _zMax) {
    throw RangeError('Seed must be an integer in [1, 2147483562]');
  }
  if (!confidenceLevel.isFinite ||
      confidenceLevel <= 0 ||
      confidenceLevel >= 1) {
    throw RangeError(
        'Confidence level must be a finite number strictly in (0, 1)');
  }
  final cCount = clusters.length;
  final obsCount = clusters.fold<int>(0, (sum, c) => sum + c.length);
  final conf = confidenceLevel.toDouble();
  final base = <String, Object?>{
    'clusterCount': cCount,
    'observationCount': obsCount,
    'iterations': iterations,
    'seed': seed,
    'confidenceLevel': conf,
    'method': 'cluster percentile bootstrap',
    'unit': 'observation',
  };
  if (cCount < 2) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'At least two clusters are required',
      'lower': null,
      'upper': null,
      'standardError': null,
    };
  }
  final origin = clusters[0][0].toDouble();
  final clusterSums = <double>[];
  final clusterLens = <int>[];
  var totalShifted = 0.0;
  for (final cluster in clusters) {
    var s = 0.0;
    for (final x in cluster) {
      s += x.toDouble() - origin;
    }
    if (!s.isFinite) {
      return {
        ...base,
        'kind': 'unavailable',
        'value': null,
        'reason': 'Observations exceed finite arithmetic range',
        'lower': null,
        'upper': null,
        'standardError': null,
      };
    }
    clusterSums.add(s);
    clusterLens.add(cluster.length);
    totalShifted += s;
  }
  final pointEstimate = origin + totalShifted / obsCount;
  if (!pointEstimate.isFinite) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Mean exceeds finite numeric range',
      'lower': null,
      'upper': null,
      'standardError': null,
    };
  }
  final rng = _LecuyerRng(seed);
  final replicates = <double>[];
  for (var it = 0; it < iterations; it++) {
    var bootSum = 0.0;
    var bootN = 0;
    for (var c = 0; c < cCount; c++) {
      final idx = rng.nextBelow(cCount);
      bootSum += clusterSums[idx];
      bootN += clusterLens[idx];
    }
    final rep = origin + bootSum / bootN;
    if (!rep.isFinite) {
      return {
        ...base,
        'kind': 'unavailable',
        'value': null,
        'reason': 'Bootstrap replicate exceeds finite numeric range',
        'lower': null,
        'upper': null,
        'standardError': null,
      };
    }
    replicates.add(rep);
  }
  replicates.sort();
  final alpha = 1 - conf;
  final lower = _quantile(replicates, alpha / 2);
  final upper = _quantile(replicates, 1 - alpha / 2);
  var se = 0.0;
  if (iterations > 1) {
    final repOrigin = replicates[0];
    var shiftSum = 0.0;
    for (final r in replicates) {
      shiftSum += r - repOrigin;
    }
    final repMeanShift = shiftSum / iterations;
    var ss = 0.0;
    for (final r in replicates) {
      final d = r - repOrigin - repMeanShift;
      ss += d * d;
    }
    se = math.sqrt(ss / (iterations - 1));
  }
  return {
    ...base,
    'kind': 'observed',
    'value': pointEstimate,
    'reason': null,
    'lower': lower,
    'upper': upper,
    'standardError': se,
  };
}
