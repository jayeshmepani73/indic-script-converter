import 'dart:math' as math;

/// Unsmoothed 2x2 likelihood-ratio statistic; no p-value is inferred.
Map<String, Object?> likelihoodRatioG2(int a, int b, int c, int d) {
  const limit = 9007199254740991;
  final cells = [a, b, c, d];
  if (cells.any((x) => x < 0 || x > limit)) {
    throw RangeError(
        'Counts must be nonnegative integers within the supported limit');
  }
  final total = a + b + c + d;
  if (total > limit) {
    throw RangeError('Table total exceeds the supported limit');
  }
  final rows = [a + b, c + d];
  final cols = [a + c, b + d];
  final expected = total == 0
      ? null
      : rows
          .map((r) => cols.map((k) => r.toDouble() * k / total).toList())
          .toList();
  final result = <String, Object?>{
    'kind': total == 0 ? 'unavailable' : 'observed',
    'value': null,
    'reason': total == 0 ? 'Empty table' : null,
    'observed': [
      [a, b],
      [c, d]
    ],
    'expected': expected,
    'rowTotals': rows,
    'columnTotals': cols,
    'totalCount': total,
    'degenerate': total != 0 && (rows.contains(0) || cols.contains(0)),
    'maxTotal': limit
  };
  if (total == 0) return result;
  final determinant =
      (BigInt.from(a) * BigInt.from(d) - BigInt.from(b) * BigInt.from(c))
          .toDouble();
  var sum = 0.0;
  for (var i = 0; i < 4; i++) {
    final row = rows[i ~/ 2];
    final col = cols[i % 2];
    final obs = cells[i];
    if (row == 0 || col == 0) continue;
    final e = row.toDouble() * col / total;
    if (obs == 0) {
      sum += e;
      continue;
    }
    final z = (i == 0 || i == 3 ? determinant : -determinant) /
        (row.toDouble() * col);
    double h;
    if (z <= -1) {
      final ratio = obs / e;
      h = ratio * math.log(ratio) - ratio + 1;
    } else if (z.abs() < 0.01) {
      h = 0;
      var power = z * z;
      for (var k = 2; k <= 12; k++) {
        h += (k.isEven ? 1 : -1) * power / (k * (k - 1));
        power *= z;
      }
    } else {
      h = (1 + z) * math.log(1 + z) - z;
    }
    sum += e * h;
  }
  result['value'] = 2 * sum;
  return result;
}

/// Log2 relative frequency ratio between two corpora with optional binary Laplace smoothing.
Map<String, Object?> logRatio(int countA, int totalA, int countB, int totalB,
    {num smoothing = 0}) {
  const limit = 9007199254740991;
  if (countA < 0 ||
      totalA < 0 ||
      countB < 0 ||
      totalB < 0 ||
      countA > totalA ||
      countB > totalB ||
      totalA > limit ||
      totalB > limit) {
    throw RangeError(
        'Counts and totals must be safe nonnegative integers with count <= total');
  }
  if (!smoothing.isFinite || smoothing < 0) {
    throw RangeError('Smoothing must be a finite nonnegative number');
  }
  final alpha = smoothing.toDouble();
  final denA = totalA + 2 * alpha;
  final denB = totalB + 2 * alpha;
  final relA = denA > 0 ? (countA + alpha) / denA : null;
  final relB = denB > 0 ? (countB + alpha) / denB : null;
  String? reason;
  double? value;
  if (relA == null || relB == null) {
    reason = 'Zero corpus total';
  } else if (relA == 0 || relB == 0) {
    reason = 'Zero relative frequency without smoothing';
  } else {
    value = math.log(relA / relB) / math.ln2;
  }
  return {
    'kind': value != null ? 'observed' : 'unavailable',
    'value': value,
    'reason': reason,
    'countA': countA,
    'totalA': totalA,
    'countB': countB,
    'totalB': totalB,
    'relativeFrequencyA': relA,
    'relativeFrequencyB': relB,
    'smoothing': alpha,
    'smoothingConvention': alpha == 0 ? 'none' : 'binary-laplace',
    'unit': 'bits',
  };
}
