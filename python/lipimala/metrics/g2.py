"""Likelihood-ratio G² for caller-supplied 2x2 event counts."""

import math

_MAX_TOTAL = 9007199254740991  # Largest integer exactly representable by every port.


def likelihood_ratio_g2(a: int, b: int, c: int, d: int) -> dict:
    """Evaluate the unsmoothed independence statistic, not a p-value.

    The four cells share one population. A bounded total preserves exact integer
    determinants across the supported runtimes; callers are responsible for sampling.
    """
    counts = (a, b, c, d)
    if any(type(x) is not int or x < 0 or x > _MAX_TOTAL for x in counts):
        raise ValueError('Counts must be nonnegative integers within the supported limit')
    total = sum(counts)
    if total > _MAX_TOTAL:
        raise ValueError('Table total exceeds the supported limit')
    rows = (a + b, c + d)
    cols = (a + c, b + d)
    expected = [[rows[i] * cols[j] / total for j in range(2)] for i in range(2)] if total else None
    result = {
        'kind': 'observed' if total else 'unavailable',
        'value': None,
        'reason': None if total else 'Empty table',
        'observed': [[a, b], [c, d]],
        'expected': expected,
        'rowTotals': list(rows),
        'columnTotals': list(cols),
        'totalCount': total,
        'degenerate': bool(total and (0 in rows or 0 in cols)),
        'maxTotal': _MAX_TOTAL,
    }
    if not total:
        return result
    determinant = a * d - b * c
    terms = []
    for i, obs in enumerate(counts):
        row, col = rows[i // 2], cols[i % 2]
        if not row or not col:
            continue
        e = row * col / total
        if not obs:
            terms.append(e)
            continue
        z = (determinant if i in (0, 3) else -determinant) / (row * col)
        if z <= -1:
            ratio = obs / e
            term = ratio * math.log(ratio) - ratio + 1
        elif abs(z) < 0.01:
            term, power = 0.0, z * z
            for k in range(2, 13):
                term += (1 if k % 2 == 0 else -1) * power / (k * (k - 1))
                power *= z
        else:
            term = (1 + z) * math.log1p(z) - z
        terms.append(e * term)
    result['value'] = 2 * sum(terms)
    return result


def log_ratio(
    count_a: int,
    total_a: int,
    count_b: int,
    total_b: int,
    smoothing: float = 0.0,
) -> dict:
    """Compute log2 relative frequency ratio between two corpora with optional binary Laplace smoothing."""
    if (
        type(count_a) is not int
        or type(total_a) is not int
        or type(count_b) is not int
        or type(total_b) is not int
        or count_a < 0
        or total_a < 0
        or count_b < 0
        or total_b < 0
        or count_a > total_a
        or count_b > total_b
        or total_a > _MAX_TOTAL
        or total_b > _MAX_TOTAL
    ):
        raise ValueError('Counts and totals must be safe nonnegative integers with count <= total')
    if type(smoothing) not in (int, float):
        raise ValueError('Smoothing must be a finite nonnegative number')
    try:
        finite = math.isfinite(smoothing)
    except OverflowError:
        finite = False
    if not finite or smoothing < 0:
        raise ValueError('Smoothing must be a finite nonnegative number')
    alpha = float(smoothing)
    den_a = total_a + 2.0 * alpha
    den_b = total_b + 2.0 * alpha
    rel_a = (count_a + alpha) / den_a if den_a > 0 else None
    rel_b = (count_b + alpha) / den_b if den_b > 0 else None
    if rel_a is None or rel_b is None:
        reason = 'Zero corpus total'
        value = None
    elif rel_a == 0.0 or rel_b == 0.0:
        reason = 'Zero relative frequency without smoothing'
        value = None
    else:
        reason = None
        value = math.log2(rel_a / rel_b)
    return {
        'kind': 'observed' if value is not None else 'unavailable',
        'value': value,
        'reason': reason,
        'countA': count_a,
        'totalA': total_a,
        'countB': count_b,
        'totalB': total_b,
        'relativeFrequencyA': rel_a,
        'relativeFrequencyB': rel_b,
        'smoothing': alpha,
        'smoothingConvention': 'none' if alpha == 0.0 else 'binary-laplace',
        'unit': 'bits',
    }
