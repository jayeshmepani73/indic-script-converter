import 'dart:convert';
import 'dart:math' as math;

/// Fraction of caller-supplied tested constraints that passed.
Map<String, Object?> constraintSatisfaction(int passed, int tested) {
  if (passed < 0 ||
      tested < 0 ||
      passed > tested ||
      tested > 9007199254740991) {
    throw RangeError(
        'Counts must be safe nonnegative integers with passed <= tested');
  }
  return {
    'kind': tested == 0 ? 'unavailable' : 'observed',
    'value': tested == 0 ? null : passed / tested,
    'reason': tested == 0 ? 'No constraints tested' : null,
    'numerator': passed,
    'denominator': tested,
    'violations': tested - passed,
    'unit': 'constraint',
  };
}

/// Information in bits from caller-supplied equiprobable arrangement counts.
Map<String, Object?> constraintInformation(int valid, int total) {
  if (valid < 0 || total < 0 || valid > total || total > 9007199254740991) {
    throw RangeError(
        'Counts must be safe nonnegative integers with valid <= total');
  }
  double? value;
  if (valid > 0) {
    final x = (total - valid) / valid;
    var result = 0.0;
    if (x <= 0.001) {
      var term = x;
      for (var k = 1; k <= 12; k++) {
        result += k.isOdd ? term / k : -term / k;
        term *= x;
      }
    } else {
      result = math.log(1 + x);
    }
    value = result / math.ln2;
  }
  return {
    'kind': value == null ? 'unavailable' : 'observed',
    'value': value,
    'reason': valid > 0
        ? null
        : total > 0
            ? 'No valid arrangements'
            : 'No arrangements supplied',
    'feasibility': total == 0
        ? 'unavailable'
        : valid == 0
            ? 'infeasible'
            : 'feasible',
    'validCount': valid,
    'totalCount': total,
    'unit': 'bits'
  };
}

/// Enumerate/count valid boundary segmentations and compute constraint information.
Map<String, Object?> evaluateBoundaryArrangements(
  List<String> units, {
  int minSegmentLength = 1,
  int? maxSegmentLength,
  List<int>? requiredBoundaries,
  List<int>? forbiddenBoundaries,
  List<List<String>>? allowedSegments,
  bool includeArrangements = false,
}) {
  if (minSegmentLength < 1 || minSegmentLength > 9007199254740991) {
    throw RangeError('minSegmentLength must be a positive safe integer');
  }
  if (maxSegmentLength != null &&
      (maxSegmentLength < minSegmentLength ||
          maxSegmentLength > 9007199254740991)) {
    throw RangeError('maxSegmentLength must be >= minSegmentLength or null');
  }
  final n = units.length;
  if (n == 0) {
    return {
      'kind': 'unavailable',
      'value': null,
      'reason': 'No units supplied',
      'feasibility': 'unavailable',
      'validCount': 0,
      'totalCount': 0,
      'unit': 'bits',
      'unitCount': 0,
      'boundarySlotCount': 0,
      'permittedBoundaries': <int>[],
      'validArrangements': null,
    };
  }
  final slots = n - 1;
  if (slots > 52) {
    throw RangeError(
        'Boundary slot count exceeds safe integer arrangement limit (52)');
  }
  final reqSet = <int>{};
  if (requiredBoundaries != null) {
    for (final b in requiredBoundaries) {
      if (b < 1 || b > slots) {
        throw RangeError('Boundary index out of range [1, units.length - 1]');
      }
      reqSet.add(b);
    }
  }
  final forbSet = <int>{};
  if (forbiddenBoundaries != null) {
    for (final b in forbiddenBoundaries) {
      if (b < 1 || b > slots) {
        throw RangeError('Boundary index out of range [1, units.length - 1]');
      }
      forbSet.add(b);
    }
  }
  Set<String>? allowedSet;
  if (allowedSegments != null) {
    allowedSet = <String>{};
    for (final seg in allowedSegments) {
      if (seg.isEmpty) {
        throw ArgumentError('Each allowed segment must be nonempty');
      }
      allowedSet.add(jsonEncode(seg));
    }
  }

  final permitted = [
    for (var b = 1; b < n; b++)
      if (!forbSet.contains(b)) b
  ];
  final totalCount = 1 << slots;
  final dp = List<int>.filled(n + 1, 0);
  dp[0] = 1;
  final conflict = reqSet.any(forbSet.contains);
  if (!conflict) {
    for (var i = 1; i <= n; i++) {
      if (i < n && forbSet.contains(i)) continue;
      for (var j = 0; j < i; j++) {
        if (dp[j] == 0) continue;
        final segLen = i - j;
        if (segLen < minSegmentLength) continue;
        if (maxSegmentLength != null && segLen > maxSegmentLength) continue;
        if (reqSet.any((b) => b > j && b < i)) continue;
        if (allowedSet != null &&
            !allowedSet.contains(jsonEncode(units.sublist(j, i)))) {
          continue;
        }
        dp[i] += dp[j];
      }
    }
  }

  final validCount = dp[n];
  final info = constraintInformation(validCount, totalCount);
  List<List<List<String>>>? arrangements;
  if (includeArrangements) {
    if (slots > 16 || validCount > 256) {
      throw RangeError(
          'includeArrangements requires at most 16 boundary slots and 256 valid arrangements');
    }
    arrangements = <List<List<String>>>[];
    if (validCount > 0) {
      void bt(int pos, List<List<String>> current) {
        if (pos == n) {
          arrangements!.add(current.map(List<String>.of).toList());
          return;
        }
        for (var end = pos + minSegmentLength; end <= n; end++) {
          if (maxSegmentLength != null && end - pos > maxSegmentLength) break;
          if (end < n && forbSet.contains(end)) continue;
          if (reqSet.any((b) => b > pos && b < end)) continue;
          final seg = units.sublist(pos, end);
          if (allowedSet != null && !allowedSet.contains(jsonEncode(seg))) {
            continue;
          }
          if (end == n || dp[end] > 0) {
            current.add(seg);
            bt(end, current);
            current.removeLast();
          }
        }
      }

      bt(0, <List<String>>[]);
    }
  }

  return {
    ...info,
    'unitCount': n,
    'boundarySlotCount': slots,
    'permittedBoundaries': permitted,
    'validArrangements': arrangements,
  };
}

/// Compute constraint satisfaction and arrangement information from boolean checks.
Map<String, Object?> evaluateConstraintMatrix(List<List<bool>> checks) {
  if (checks.isEmpty) {
    return {
      'satisfaction': constraintSatisfaction(0, 0),
      'information': constraintInformation(0, 0),
      'arrangementCount': 0,
      'validArrangementCount': 0,
      'constraintCount': 0,
    };
  }
  int? width;
  var passedChecks = 0;
  var testedChecks = 0;
  var validArrangements = 0;
  for (final row in checks) {
    if (width == null) {
      width = row.length;
    } else if (row.length != width) {
      throw ArgumentError('Constraint matrix rows must have equal length');
    }
    if (row.isEmpty) {
      throw ArgumentError(
          'Each arrangement must evaluate at least one constraint');
    }
    var rowPassed = 0;
    for (final x in row) {
      if (x) rowPassed++;
    }
    passedChecks += rowPassed;
    testedChecks += row.length;
    if (rowPassed == row.length) validArrangements++;
    if (testedChecks > 9007199254740991) {
      throw RangeError('Checked count exceeds safe integer limit');
    }
  }
  return {
    'satisfaction': constraintSatisfaction(passedChecks, testedChecks),
    'information': constraintInformation(validArrangements, checks.length),
    'arrangementCount': checks.length,
    'validArrangementCount': validArrangements,
    'constraintCount': width ?? 0,
  };
}
