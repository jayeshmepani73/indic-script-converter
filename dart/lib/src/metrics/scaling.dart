import 'dart:convert' show utf8;
import 'dart:math' as math;

import '../../text_inspection.dart';

const _m1 = 2147483563;
const _a1 = 40014;
const _q1 = 53668;
const _r1 = 12211;

const _m2 = 2147483399;
const _a2 = 40692;
const _q2 = 52774;
const _r2 = 3791;

const _zMax = 2147483562;
const _maxSafe = 9007199254740991;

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
}

Map<String, Object?>? _olsLogFit(List<double> xs, List<double> ys) {
  final n = xs.length;
  final meanX = xs.fold<double>(0, (a, b) => a + b) / n;
  final meanY = ys.fold<double>(0, (a, b) => a + b) / n;
  var sxx = 0.0;
  for (final x in xs) {
    final d = x - meanX;
    sxx += d * d;
  }
  if (sxx == 0) return null;
  var sxy = 0.0;
  for (var i = 0; i < n; i++) {
    sxy += (xs[i] - meanX) * (ys[i] - meanY);
  }
  final slope = sxy / sxx;
  final intercept = meanY - slope * meanX;
  final residuals = <double>[];
  var sse = 0.0;
  var sst = 0.0;
  for (var i = 0; i < n; i++) {
    final r = ys[i] - (intercept + slope * xs[i]);
    residuals.add(r);
    sse += r * r;
    final dy = ys[i] - meanY;
    sst += dy * dy;
  }
  final rawR2 = sst == 0 ? 0.0 : 1 - sse / sst;
  final rSquared =
      sst == 0 ? null : (rawR2 < 0 ? 0.0 : (rawR2 > 1 ? 1.0 : rawR2));
  return {
    'slope': slope,
    'intercept': intercept,
    'residuals': residuals,
    'rSquared': rSquared,
    'rmse': math.sqrt(sse / n),
  };
}

/// Zipf log-log rank-frequency OLS fit ln(f) = ln(C) - s * ln(r).
Map<String, Object?> zipfLawFit(List<int> frequencies) {
  for (final f in frequencies) {
    if (f < 1 || f > _maxSafe) {
      throw RangeError('Frequencies must be positive safe integers');
    }
  }
  final ordered = List<int>.of(frequencies)..sort((a, b) => b.compareTo(a));
  final v = ordered.length;
  final tokenCount = ordered.fold<int>(0, (a, b) => a + b);
  final base = <String, Object?>{
    'typeCount': v,
    'tokenCount': tokenCount,
    'unit': 'rank-frequency',
  };
  if (v < 2) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'At least two distinct frequency ranks are required',
      'exponentS': null,
      'constantC': null,
      'slope': null,
      'intercept': null,
      'rSquared': null,
      'rmse': null,
      'residuals': <double>[],
    };
  }
  final xs = List<double>.generate(v, (i) => math.log(i + 1));
  final ys = ordered.map(math.log).toList();
  final fit = _olsLogFit(xs, ys)!;
  final slope = fit['slope']! as double;
  final intercept = fit['intercept']! as double;
  final exponentS = -slope;
  return {
    ...base,
    'kind': 'observed',
    'value': exponentS,
    'reason': null,
    'exponentS': exponentS,
    'constantC': math.exp(intercept),
    'slope': slope,
    'intercept': intercept,
    'rSquared': fit['rSquared'],
    'rmse': fit['rmse'],
    'residuals': fit['residuals'],
  };
}

/// Heaps log-log vocabulary growth OLS fit ln(V) = ln(K) + beta * ln(N).
Map<String, Object?> heapsLawFit(List<int> tokenCounts, List<int> typeCounts) {
  if (tokenCounts.length != typeCounts.length) {
    throw ArgumentError('Token and type count lists must have equal length');
  }
  for (var i = 0; i < tokenCounts.length; i++) {
    final nVal = tokenCounts[i];
    final vVal = typeCounts[i];
    if (nVal < 1 || vVal < 1 || vVal > nVal || nVal > _maxSafe) {
      throw RangeError('Counts must be positive safe integers with V <= N');
    }
  }
  final m = tokenCounts.length;
  final base = <String, Object?>{
    'pointCount': m,
    'unit': 'vocabulary-growth',
  };
  if (m < 2) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'At least two distinct corpus sizes are required',
      'beta': null,
      'constantK': null,
      'slope': null,
      'intercept': null,
      'rSquared': null,
      'rmse': null,
      'residuals': <double>[],
    };
  }
  final xs = tokenCounts.map(math.log).toList();
  final ys = typeCounts.map(math.log).toList();
  final fit = _olsLogFit(xs, ys);
  if (fit == null) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Token counts must contain at least two distinct values',
      'beta': null,
      'constantK': null,
      'slope': null,
      'intercept': null,
      'rSquared': null,
      'rmse': null,
      'residuals': <double>[],
    };
  }
  final slope = fit['slope']! as double;
  final intercept = fit['intercept']! as double;
  return {
    ...base,
    'kind': 'observed',
    'value': slope,
    'reason': null,
    'beta': slope,
    'constantK': math.exp(intercept),
    'slope': slope,
    'intercept': intercept,
    'rSquared': fit['rSquared'],
    'rmse': fit['rmse'],
    'residuals': fit['residuals'],
  };
}

double _vocdTtr(double d, int n) => (d / n) * (math.sqrt(1 + (2 * n) / d) - 1);

double _vocdSse(double logD, List<int> sampleSizes, List<double> meanTtrs) {
  final d = math.exp(logD);
  var total = 0.0;
  for (var i = 0; i < sampleSizes.length; i++) {
    final diff = _vocdTtr(d, sampleSizes[i]) - meanTtrs[i];
    total += diff * diff;
  }
  return total;
}

double _vocdDeriv(double logD, List<int> sampleSizes, List<double> meanTtrs) {
  final d = math.exp(logD);
  var total = 0.0;
  for (var i = 0; i < sampleSizes.length; i++) {
    final n = sampleSizes[i];
    final r = n / d;
    final s = math.sqrt(1 + 2 * r);
    final dg = r / (s * (1 + r + s));
    total += (_vocdTtr(d, n) - meanTtrs[i]) * dg;
  }
  return total;
}

/// Deterministic subsampling voc-D estimator.
Map<String, Object?> vocD(List<String> tokens,
    {int seed = 1, int trials = 100, List<int>? sampleSizes}) {
  if (seed < 1 || seed > _zMax) {
    throw RangeError('Seed must be an integer in [1, 2147483562]');
  }
  if (trials < 1 || trials > 1000) {
    throw RangeError('Trials must be an integer in [1, 1000]');
  }
  final sizes = sampleSizes ?? List<int>.generate(16, (i) => 35 + i);
  if (sizes.isEmpty || sizes.any((s) => s < 2 || s > _maxSafe)) {
    throw RangeError('Sample sizes must be a nonempty list of integers >= 2');
  }
  final nTokens = tokens.length;
  final nTypes = tokens.toSet().length;
  final base = <String, Object?>{
    'tokenCount': nTokens,
    'typeCount': nTypes,
    'sampleSizes': List<int>.of(sizes),
    'trials': trials,
    'seed': seed,
    'protocol': 'lecuyer-1988-subsampling',
    'unit': 'D',
  };
  final maxSize = sizes.reduce(math.max);
  if (nTokens < maxSize) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Token count is smaller than the largest sample size',
      'meanTtrs': <double>[],
      'sse': null,
      'rmse': null,
    };
  }
  if (nTypes < 2) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'At least two distinct token types are required',
      'meanTtrs': <double>[],
      'sse': null,
      'rmse': null,
    };
  }
  final tokenIds = <String, int>{};
  final encoded = <int>[];
  for (final t in tokens) {
    encoded.add(tokenIds.putIfAbsent(t, () => tokenIds.length));
  }
  final rng = _LecuyerRng(seed);
  final indices = List<int>.generate(nTokens, (i) => i);
  final meanTtrs = <double>[];
  for (final size in sizes) {
    var ttrSum = 0.0;
    for (var tr = 0; tr < trials; tr++) {
      final seen = <int>{};
      for (var i = 0; i < size; i++) {
        final j = i + rng.nextBelow(nTokens - i);
        final tmp = indices[i];
        indices[i] = indices[j];
        indices[j] = tmp;
        seen.add(encoded[indices[i]]);
      }
      ttrSum += seen.length / size;
    }
    meanTtrs.add(ttrSum / trials);
  }
  if (meanTtrs.every((t) => t >= 1 - 1e-12)) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Sample TTR is identically 1.0; D is unbounded',
      'meanTtrs': meanTtrs,
      'sse': null,
      'rmse': null,
    };
  }
  const loGrid = -14.0;
  const hiGrid = 16.0;
  const steps = 60;
  final grid = List<double>.generate(
      steps + 1, (i) => loGrid + (hiGrid - loGrid) * i / steps);
  final vals = grid.map((x) => _vocdSse(x, sizes, meanTtrs)).toList();
  var bestI = 0;
  for (var i = 1; i < vals.length; i++) {
    if (vals[i] < vals[bestI]) bestI = i;
  }
  var a = grid[math.max(0, bestI - 1)];
  var b = grid[math.min(steps, bestI + 1)];
  if (_vocdDeriv(a, sizes, meanTtrs) <= 0 &&
      _vocdDeriv(b, sizes, meanTtrs) >= 0) {
    for (var step = 0; step < 80; step++) {
      final mid = (a + b) / 2;
      if (_vocdDeriv(mid, sizes, meanTtrs) < 0) {
        a = mid;
      } else {
        b = mid;
      }
    }
  } else {
    final phi = (math.sqrt(5) - 1) / 2;
    var c = b - phi * (b - a);
    var dPt = a + phi * (b - a);
    var fc = _vocdSse(c, sizes, meanTtrs);
    var fd = _vocdSse(dPt, sizes, meanTtrs);
    for (var step = 0; step < 80; step++) {
      if (fc < fd) {
        b = dPt;
        dPt = c;
        fd = fc;
        c = b - phi * (b - a);
        fc = _vocdSse(c, sizes, meanTtrs);
      } else {
        a = c;
        c = dPt;
        fc = fd;
        dPt = a + phi * (b - a);
        fd = _vocdSse(dPt, sizes, meanTtrs);
      }
    }
  }
  final bestLogD = (a + b) / 2;
  final dValue = math.exp(bestLogD);
  final sse = _vocdSse(bestLogD, sizes, meanTtrs);
  return {
    ...base,
    'kind': 'observed',
    'value': dValue,
    'reason': null,
    'meanTtrs': meanTtrs,
    'sse': sse,
    'rmse': math.sqrt(sse / sizes.length),
  };
}

/// Ure's lexical density (proportion and percentage) from token counts.
Map<String, Object?> lexicalDensity(int lexicalCount, int totalCount) {
  if (lexicalCount < 0 ||
      totalCount < 0 ||
      lexicalCount > totalCount ||
      totalCount > _maxSafe) {
    throw RangeError(
        'Counts must be nonnegative safe integers with lexicalCount <= totalCount');
  }
  final base = <String, Object?>{
    'lexicalCount': lexicalCount,
    'totalCount': totalCount,
    'numerator': lexicalCount,
    'denominator': totalCount,
    'unit': 'ratio',
    'formulaVersion': '1.0',
  };
  if (totalCount == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'proportion': null,
      'percentage': null,
      'reason': 'No tokens supplied',
    };
  }
  final proportion = lexicalCount / totalCount;
  return {
    ...base,
    'kind': 'observed',
    'value': proportion,
    'proportion': proportion,
    'percentage': proportion * 100.0,
    'reason': null,
  };
}

/// Computes cross-port deterministic LZ77 UTF-8 byte compression ratio.
Map<String, Object?> compressionRatio(String text) {
  final scalarRes = inspectUnicodeScalars(text);
  if (scalarRes['scalars'] == null) {
    return {
      'original': text,
      'kind': 'unavailable',
      'value': null,
      'inverseRatio': null,
      'uncompressedBytes': null,
      'compressedBytes': null,
      'encoding': 'utf-8',
      'algorithm': 'deterministic-lz77-utf8-v1',
      'reason': 'Invalid Unicode scalar input',
    };
  }
  final raw = utf8.encode(text);
  final n = raw.length;
  if (n == 0) {
    return {
      'original': text,
      'kind': 'unavailable',
      'value': null,
      'inverseRatio': null,
      'uncompressedBytes': 0,
      'compressedBytes': 0,
      'encoding': 'utf-8',
      'algorithm': 'deterministic-lz77-utf8-v1',
      'reason': 'Empty input has zero UTF-8 bytes',
    };
  }
  var compressedBytes = 0;
  var pos = 0;
  while (pos < n) {
    var bestLen = 0;
    final windowStart = pos > 255 ? pos - 255 : 0;
    final maxLen = (n - pos) < 255 ? (n - pos) : 255;
    if (maxLen >= 3) {
      for (var cand = windowStart; cand < pos; cand++) {
        var length = 0;
        while (length < maxLen && raw[cand + length] == raw[pos + length]) {
          length++;
        }
        if (length > bestLen) bestLen = length;
      }
    }
    if (bestLen >= 3) {
      compressedBytes += 3;
      pos += bestLen;
    } else {
      compressedBytes += 2;
      pos += 1;
    }
  }
  return {
    'original': text,
    'kind': 'observed',
    'value': n / compressedBytes,
    'inverseRatio': compressedBytes / n,
    'uncompressedBytes': n,
    'compressedBytes': compressedBytes,
    'encoding': 'utf-8',
    'algorithm': 'deterministic-lz77-utf8-v1',
    'reason': null,
  };
}
