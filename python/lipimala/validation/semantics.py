"""Four-way result semantics for analysis values."""


def observed(value):
    """Return an observed value, including valid zero and false values."""
    if value is None:
        raise ValueError('An observed value cannot be null')
    return {'kind': 'observed', 'value': value, 'reason': None}


def not_applicable(reason=None):
    """Indicate that a measure does not apply."""
    _validate_reason(reason)
    return {'kind': 'N/A', 'value': None, 'reason': reason}


def unavailable(reason=None):
    """Indicate that a measure lacks the required evidence."""
    _validate_reason(reason)
    return {'kind': 'unavailable', 'value': None, 'reason': reason}


def uncertain(reason=None):
    """Indicate that unresolved alternatives prevent a determinate result."""
    _validate_reason(reason)
    return {'kind': 'uncertain', 'value': None, 'reason': reason}


def _validate_reason(reason):
    if reason is not None and not isinstance(reason, str):
        raise TypeError('A reason must be a string or null')


def build_analysis_evidence(
    kind: str,
    value=None,
    reason: str | None = None,
    *,
    unit: str | None = None,
    numerator=None,
    denominator=None,
    coverage: float | None = None,
    profile: str | None = None,
    formula_version: str | None = None,
    provenance: str | None = None,
) -> dict:
    """Build an auditable four-way result envelope carrying quantitative evidence."""
    import math

    if kind not in ('observed', 'N/A', 'unavailable', 'uncertain'):
        raise ValueError('Unknown result state kind')
    _validate_reason(reason)
    if kind == 'observed':
        if value is None:
            raise ValueError('An observed result cannot have a null value')
        if reason is not None:
            raise ValueError('An observed result cannot carry an unavailable/uncertain reason')
    elif value is not None:
        raise ValueError('Non-observed results must have a null value')
    for label, field in (
        ('unit', unit),
        ('profile', profile),
        ('formula_version', formula_version),
        ('provenance', provenance),
    ):
        if field is not None and not isinstance(field, str):
            raise TypeError(f'{label} must be a string or null')
    for label, num in (('numerator', numerator), ('denominator', denominator)):
        if num is not None:
            if isinstance(num, bool) or not isinstance(num, (int, float)):
                raise TypeError(f'{label} must be a finite number or null')
            try:
                num_f = float(num)
            except OverflowError as exc:
                raise ValueError(f'{label} must be finite') from exc
            if not math.isfinite(num_f):
                raise ValueError(f'{label} must be finite')
    cov_out = None
    if coverage is not None:
        if isinstance(coverage, bool) or not isinstance(coverage, (int, float)):
            raise TypeError('coverage must be a finite number in [0, 1] or null')
        try:
            cov_f = float(coverage)
        except OverflowError as exc:
            raise ValueError('coverage must be in [0, 1]') from exc
        if not math.isfinite(cov_f) or cov_f < 0.0 or cov_f > 1.0:
            raise ValueError('coverage must be in [0, 1]')
        cov_out = cov_f
    return {
        'kind': kind,
        'value': value,
        'reason': reason,
        'unit': unit,
        'numerator': numerator,
        'denominator': denominator,
        'coverage': cov_out,
        'profile': profile,
        'formulaVersion': formula_version,
        'provenance': provenance,
    }


buildAnalysisEvidence = build_analysis_evidence
