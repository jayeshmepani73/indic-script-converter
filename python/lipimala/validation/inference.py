"""Resampling inference: Monte Carlo paired permutation and cluster bootstrap."""

import math

_M1 = 2147483563
_A1 = 40014
_Q1 = 53668
_R1 = 12211

_M2 = 2147483399
_A2 = 40692
_Q2 = 52774
_R2 = 3791

_Z_MAX = 2147483562


class _LecuyerRng:
    def __init__(self, seed: int) -> None:
        self.s1 = seed
        self.s2 = (seed % (_M2 - 1)) + 1

    def next_int(self) -> int:
        k1 = self.s1 // _Q1
        self.s1 = _A1 * (self.s1 - k1 * _Q1) - k1 * _R1
        if self.s1 < 0:
            self.s1 += _M1
        k2 = self.s2 // _Q2
        self.s2 = _A2 * (self.s2 - k2 * _Q2) - k2 * _R2
        if self.s2 < 0:
            self.s2 += _M2
        z = self.s1 - self.s2
        if z < 1:
            z += _Z_MAX
        return z - 1

    def next_below(self, bound: int) -> int:
        limit = _Z_MAX - (_Z_MAX % bound)
        while True:
            value = self.next_int()
            if value < limit:
                return value % bound

    def next_bit(self) -> int:
        return self.next_int() & 1


def _is_finite_number(value: object) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def paired_permutation_test(
    differences: list[float],
    iterations: int = 10000,
    seed: int = 1,
    alternative: str = 'two-sided',
) -> dict:
    """Deterministic Monte Carlo paired sign-flip permutation test.

    Uses Phipson & Smyth (2010) (extreme + 1) / (iterations + 1) p-value
    estimation with a cross-runtime L'Ecuyer (1988) PRNG.
    """
    if alternative not in ('two-sided', 'greater', 'less'):
        raise ValueError('Unknown alternative')
    label = {
        'two-sided': 'two-sided absolute sum',
        'greater': 'greater signed sum',
        'less': 'less signed sum',
    }[alternative]
    if not isinstance(differences, list):
        raise TypeError('Expected a list of finite numeric paired differences')
    if any(not _is_finite_number(d) for d in differences):
        raise ValueError('Differences must be finite numbers')
    if type(iterations) is not int or iterations < 1 or iterations > 1000000:
        raise ValueError('Iterations must be an integer in [1, 1000000]')
    if type(seed) is not int or seed < 1 or seed > _Z_MAX:
        raise ValueError('Seed must be an integer in [1, 2147483562]')
    n = len(differences)
    base = {
        'pairCount': n,
        'iterations': iterations,
        'seed': seed,
        'alternative': label,
        'method': 'monte carlo paired sign flips',
        'pValueFormula': '(extremeCount + 1) / (iterations + 1)',
    }
    if not n:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'No paired differences',
            'observedSum': None,
            'extremeCount': 0,
        }
    vals = [0.0 if d == 0 else float(d) for d in differences]
    observed = sum(vals)
    if observed == 0.0:
        observed = 0.0
    if not math.isfinite(observed):
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Paired difference sum exceeds finite numeric range',
            'observedSum': None,
            'extremeCount': 0,
        }
    rng = _LecuyerRng(seed)
    extreme = 0
    for _ in range(iterations):
        total = 0.0
        for d in vals:
            total += d if rng.next_bit() else -d
        if not math.isfinite(total):
            return {
                **base,
                'kind': 'unavailable',
                'value': None,
                'reason': 'Permuted sum exceeds finite numeric range',
                'observedSum': observed,
                'extremeCount': 0,
            }
        if alternative == 'two-sided':
            extreme += abs(total) >= abs(observed)
        elif alternative == 'greater':
            extreme += total >= observed
        else:
            extreme += total <= observed
    return {
        **base,
        'kind': 'observed',
        'value': (extreme + 1) / (iterations + 1),
        'reason': None,
        'observedSum': observed,
        'extremeCount': extreme,
    }


def _quantile(sorted_values: list[float], p: float) -> float:
    h = (len(sorted_values) - 1) * p
    lo = math.floor(h)
    hi = math.ceil(h)
    frac = h - lo
    a, b = sorted_values[lo], sorted_values[hi]
    if a == b:
        return a
    return a * (1.0 - frac) + b * frac


def cluster_bootstrap(
    clusters: list[list[float]],
    iterations: int = 2000,
    seed: int = 1,
    confidence_level: float = 0.95,
) -> dict:
    """Cluster-level percentile bootstrap confidence interval for the grand mean."""
    if not isinstance(clusters, list):
        raise TypeError('Clusters must be a list of observation lists')
    for cluster in clusters:
        if not isinstance(cluster, list):
            raise TypeError('Each cluster must be a list of finite numbers')
        if not cluster:
            raise ValueError('Clusters must be nonempty')
        if any(not _is_finite_number(x) for x in cluster):
            raise ValueError('Observations must be finite numbers')
    if type(iterations) is not int or iterations < 1 or iterations > 100000:
        raise ValueError('Iterations must be an integer in [1, 100000]')
    if type(seed) is not int or seed < 1 or seed > _Z_MAX:
        raise ValueError('Seed must be an integer in [1, 2147483562]')
    if (
        not _is_finite_number(confidence_level)
        or confidence_level <= 0.0
        or confidence_level >= 1.0
    ):
        raise ValueError('Confidence level must be a finite number strictly in (0, 1)')
    c_count = len(clusters)
    obs_count = sum(len(c) for c in clusters)
    conf = float(confidence_level)
    base = {
        'clusterCount': c_count,
        'observationCount': obs_count,
        'iterations': iterations,
        'seed': seed,
        'confidenceLevel': conf,
        'method': 'cluster percentile bootstrap',
        'unit': 'observation',
    }
    if c_count < 2:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'At least two clusters are required',
            'lower': None,
            'upper': None,
            'standardError': None,
        }
    origin = float(clusters[0][0])
    cluster_sums = []
    cluster_lens = []
    total_shifted = 0.0
    for cluster in clusters:
        s = sum(float(x) - origin for x in cluster)
        if not math.isfinite(s):
            return {
                **base,
                'kind': 'unavailable',
                'value': None,
                'reason': 'Observations exceed finite arithmetic range',
                'lower': None,
                'upper': None,
                'standardError': None,
            }
        cluster_sums.append(s)
        cluster_lens.append(len(cluster))
        total_shifted += s
    point_estimate = origin + total_shifted / obs_count
    if not math.isfinite(point_estimate):
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Mean exceeds finite numeric range',
            'lower': None,
            'upper': None,
            'standardError': None,
        }
    rng = _LecuyerRng(seed)
    replicates = []
    for _ in range(iterations):
        boot_sum = 0.0
        boot_n = 0
        for _ in range(c_count):
            idx = rng.next_below(c_count)
            boot_sum += cluster_sums[idx]
            boot_n += cluster_lens[idx]
        rep = origin + boot_sum / boot_n
        if not math.isfinite(rep):
            return {
                **base,
                'kind': 'unavailable',
                'value': None,
                'reason': 'Bootstrap replicate exceeds finite numeric range',
                'lower': None,
                'upper': None,
                'standardError': None,
            }
        replicates.append(rep)
    replicates.sort()
    alpha = 1.0 - conf
    lower = _quantile(replicates, alpha / 2.0)
    upper = _quantile(replicates, 1.0 - alpha / 2.0)
    if iterations > 1:
        rep_origin = replicates[0]
        rep_mean_shift = sum(r - rep_origin for r in replicates) / iterations
        ss = sum((r - rep_origin - rep_mean_shift) ** 2 for r in replicates)
        se = math.sqrt(ss / (iterations - 1))
    else:
        se = 0.0
    return {
        **base,
        'kind': 'observed',
        'value': point_estimate,
        'reason': None,
        'lower': lower,
        'upper': upper,
        'standardError': se,
    }
