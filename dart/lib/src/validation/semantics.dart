/// Four-way result semantics for analysis values.
Map<String, Object?> observed(Object value) =>
    {'kind': 'observed', 'value': value, 'reason': null};

Map<String, Object?> notApplicable([String? reason]) =>
    {'kind': 'N/A', 'value': null, 'reason': reason};

Map<String, Object?> unavailable([String? reason]) =>
    {'kind': 'unavailable', 'value': null, 'reason': reason};

Map<String, Object?> uncertain([String? reason]) =>
    {'kind': 'uncertain', 'value': null, 'reason': reason};

Map<String, Object?> buildAnalysisEvidence({
  required String kind,
  Object? value,
  String? reason,
  String? unit,
  num? numerator,
  num? denominator,
  double? coverage,
  String? profile,
  String? formulaVersion,
  String? provenance,
}) {
  if (!['observed', 'N/A', 'unavailable', 'uncertain'].contains(kind)) {
    throw ArgumentError('Unknown result state kind');
  }
  if (kind == 'observed') {
    if (value == null) {
      throw ArgumentError('An observed result cannot have a null value');
    }
    if (reason != null) {
      throw ArgumentError(
          'An observed result cannot carry an unavailable/uncertain reason');
    }
  } else if (value != null) {
    throw ArgumentError('Non-observed results must have a null value');
  }
  if (numerator != null && !numerator.isFinite) {
    throw ArgumentError('numerator must be finite');
  }
  if (denominator != null && !denominator.isFinite) {
    throw ArgumentError('denominator must be finite');
  }
  if (coverage != null &&
      (!coverage.isFinite || coverage < 0 || coverage > 1)) {
    throw RangeError('coverage must be in [0, 1]');
  }
  return {
    'kind': kind,
    'value': value,
    'reason': reason,
    'unit': unit,
    'numerator': numerator,
    'denominator': denominator,
    'coverage': coverage,
    'profile': profile,
    'formulaVersion': formulaVersion,
    'provenance': provenance,
  };
}

Map<String, Object?> toAnalysisEvidence(
  Map<String, Object?> result, {
  String? unit,
  String? profile,
  String? formulaVersion,
  String? provenance,
}) {
  var kind = result['kind'] ?? result['status'];
  Map<String, Object?>? primarySub;
  if (kind == null) {
    for (final subKey in ['f1', 'accuracy', 'hrs', 'rh1', 'awl']) {
      final sub = result[subKey];
      if (sub is Map<String, Object?> &&
          (sub['kind'] != null || sub['status'] != null)) {
        primarySub = sub;
        kind = sub['kind'] ?? sub['status'];
        break;
      }
    }
  }
  if (kind is! String) {
    throw ArgumentError('result must declare a four-way kind or status');
  }
  Object? value;
  if (kind == 'observed') {
    for (final key in [
      'value',
      'count',
      'score',
      'distinctN',
      'ece',
      'estimate',
      'pValue',
      'finalModularity',
      'partitionModularity',
      'ttr',
      'movingAverageTtr',
      'mean',
      'meanDifference',
      'slope',
      'beta',
      'wordCount',
      'classifiedCount',
      'violationCount',
      'ipa',
    ]) {
      if (result[key] != null) {
        value = result[key];
        break;
      }
    }
    if (value == null) {
      for (final subKey in ['hrs', 'f1', 'accuracy', 'rh1', 'awl']) {
        final sub = result[subKey];
        if (sub is Map<String, Object?> && sub['value'] != null) {
          primarySub ??= sub;
          value = sub['value'];
          break;
        }
      }
    }
    if (value == null) {
      throw ArgumentError(
          'Observed result must carry a non-null value, count, or score');
    }
  }
  final reason = kind == 'observed'
      ? null
      : (result['reason'] ?? primarySub?['reason']) as String?;
  final resolvedUnit =
      unit ?? (result['unit'] ?? primarySub?['unit']) as String?;

  var numVal = result['numerator'] as num?;
  var denVal = result['denominator'] as num?;
  if (numVal == null && denVal == null && primarySub != null) {
    if (primarySub['numerator'] is num && primarySub['denominator'] is num) {
      numVal = primarySub['numerator']! as num;
      denVal = primarySub['denominator']! as num;
    }
  }
  if (numVal == null && denVal == null) {
    if (result['passed'] is num && result['tested'] is num) {
      numVal = result['passed']! as num;
      denVal = result['tested']! as num;
    } else if (result['matchedCount'] is num &&
        result['evaluatedItems'] is num) {
      numVal = result['matchedCount']! as num;
      denVal = result['evaluatedItems']! as num;
    } else if (result['unique'] is num && result['total'] is num) {
      numVal = result['unique']! as num;
      denVal = result['total']! as num;
    } else if (result['uniqueCount'] is num && result['tokenCount'] is num) {
      numVal = result['uniqueCount']! as num;
      denVal = result['tokenCount']! as num;
    } else if (result['typeCount'] is num && result['tokenCount'] is num) {
      numVal = result['typeCount']! as num;
      denVal = result['tokenCount']! as num;
    }
  }

  var cov = (result['coverage'] as num?)?.toDouble();
  if (cov == null &&
      result['evaluatedItems'] is num &&
      result['totalItems'] is num &&
      (result['totalItems']! as num) > 0) {
    cov = (result['evaluatedItems']! as num) / (result['totalItems']! as num);
  }

  final resolvedProfile =
      profile ?? result['profile'] as String? ?? result['language'] as String?;
  final resolvedFormula = formulaVersion ?? result['formulaVersion'] as String?;
  final resolvedProvenance = provenance ?? result['provenance'] as String?;

  return buildAnalysisEvidence(
    kind: kind,
    value: value,
    reason: reason,
    unit: resolvedUnit,
    numerator: numVal,
    denominator: denVal,
    coverage: cov,
    profile: resolvedProfile,
    formulaVersion: resolvedFormula,
    provenance: resolvedProvenance,
  );
}
