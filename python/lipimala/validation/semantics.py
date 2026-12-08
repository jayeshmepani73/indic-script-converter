"""Four-way result semantics for analysis values."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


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


def to_analysis_evidence(
    result: Mapping[str, Any],
    *,
    unit: str | None = None,
    profile: str | None = None,
    formula_version: str | None = None,
    provenance: str | None = None,
) -> dict:
    """Adapt a legacy or structured measure result into a validated evidence envelope."""
    if not isinstance(result, Mapping):
        raise TypeError('result must be a mapping')
    kind = result.get('kind')
    if kind is None:
        kind = result.get('status')
    primary_sub: Mapping[str, Any] | None = None
    if kind is None:
        for sub_key in ('f1', 'accuracy', 'hrs', 'rh1', 'awl'):
            sub = result.get(sub_key)
            if isinstance(sub, Mapping) and (
                sub.get('kind') is not None or sub.get('status') is not None
            ):
                primary_sub = sub
                kind = sub.get('kind') if sub.get('kind') is not None else sub.get('status')
                break
    if not isinstance(kind, str):
        raise ValueError('result must declare a four-way kind or status')

    value = None
    if kind == 'observed':
        for key in (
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
        ):
            if result.get(key) is not None:
                value = result[key]
                break
        if value is None:
            for sub_key in ('hrs', 'f1', 'accuracy', 'rh1', 'awl'):
                sub = result.get(sub_key)
                if isinstance(sub, Mapping) and sub.get('value') is not None:
                    if primary_sub is None:
                        primary_sub = sub
                    value = sub['value']
                    break
        if value is None:
            raise ValueError('Observed result must carry a non-null value, count, or score')

    reason = (
        None
        if kind == 'observed'
        else (
            result.get('reason')
            if result.get('reason') is not None
            else (primary_sub.get('reason') if primary_sub is not None else None)
        )
    )
    resolved_unit = (
        unit
        if unit is not None
        else (
            result.get('unit')
            if result.get('unit') is not None
            else (primary_sub.get('unit') if primary_sub is not None else None)
        )
    )

    num = result.get('numerator')
    den = result.get('denominator')
    if num is None and den is None and primary_sub is not None:
        if primary_sub.get('numerator') is not None and primary_sub.get('denominator') is not None:
            num, den = primary_sub['numerator'], primary_sub['denominator']
    if num is None and den is None:
        if result.get('passed') is not None and result.get('tested') is not None:
            num, den = result['passed'], result['tested']
        elif result.get('matchedCount') is not None and result.get('evaluatedItems') is not None:
            num, den = result['matchedCount'], result['evaluatedItems']
        elif result.get('unique') is not None and result.get('total') is not None:
            num, den = result['unique'], result['total']
        elif result.get('uniqueCount') is not None and result.get('tokenCount') is not None:
            num, den = result['uniqueCount'], result['tokenCount']
        elif result.get('typeCount') is not None and result.get('tokenCount') is not None:
            num, den = result['typeCount'], result['tokenCount']

    cov = result.get('coverage')
    if (
        cov is None
        and result.get('evaluatedItems') is not None
        and result.get('totalItems') is not None
        and isinstance(result['totalItems'], (int, float))
        and not isinstance(result['totalItems'], bool)
        and result['totalItems'] > 0
    ):
        cov = result['evaluatedItems'] / result['totalItems']

    resolved_profile = (
        profile
        if profile is not None
        else (
            result.get('profile') if result.get('profile') is not None else result.get('language')
        )
    )
    resolved_formula = (
        formula_version if formula_version is not None else result.get('formulaVersion')
    )
    resolved_provenance = provenance if provenance is not None else result.get('provenance')

    return build_analysis_evidence(
        kind,
        value,
        reason,
        unit=resolved_unit,
        numerator=num,
        denominator=den,
        coverage=cov,
        profile=resolved_profile,
        formula_version=resolved_formula,
        provenance=resolved_provenance,
    )


toAnalysisEvidence = to_analysis_evidence
