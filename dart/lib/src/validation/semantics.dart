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
