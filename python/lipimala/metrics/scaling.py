"""Lexical scaling laws (Zipf, Heaps), subsampled voc-D, sophistication, and diction."""

from collections.abc import Mapping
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
_MAX_SAFE = 9007199254740991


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


def _ols_log_fit(xs: list[float], ys: list[float]) -> dict | None:
    n = len(xs)
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    sxx = sum((x - mean_x) ** 2 for x in xs)
    if sxx == 0.0:
        return None
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True))
    slope = sxy / sxx
    intercept = mean_y - slope * mean_x
    residuals = [y - (intercept + slope * x) for x, y in zip(xs, ys, strict=True)]
    sse = sum(r * r for r in residuals)
    sst = sum((y - mean_y) ** 2 for y in ys)
    r_squared = None if sst == 0.0 else max(0.0, min(1.0, 1.0 - sse / sst))
    return {
        'slope': slope,
        'intercept': intercept,
        'residuals': residuals,
        'rSquared': r_squared,
        'rmse': math.sqrt(sse / n),
    }


def zipf_law_fit(frequencies: list[int]) -> dict:
    """Fit Zipf log-log rank-frequency regression ln(f) = ln(C) - s * ln(r)."""
    if not isinstance(frequencies, list):
        raise TypeError('Expected a list of positive integer frequencies')
    if any(type(f) is not int or f < 1 or f > _MAX_SAFE for f in frequencies):
        raise ValueError('Frequencies must be positive safe integers')
    ordered = sorted(frequencies, reverse=True)
    v = len(ordered)
    total_tokens = sum(ordered)
    base = {
        'typeCount': v,
        'tokenCount': total_tokens,
        'unit': 'rank-frequency',
    }
    if v < 2:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'At least two distinct frequency ranks are required',
            'exponentS': None,
            'constantC': None,
            'slope': None,
            'intercept': None,
            'rSquared': None,
            'rmse': None,
            'residuals': [],
        }
    xs = [math.log(r) for r in range(1, v + 1)]
    ys = [math.log(f) for f in ordered]
    fit = _ols_log_fit(xs, ys)
    assert fit is not None
    exponent_s = -fit['slope']
    return {
        **base,
        'kind': 'observed',
        'value': exponent_s,
        'reason': None,
        'exponentS': exponent_s,
        'constantC': math.exp(fit['intercept']),
        'slope': fit['slope'],
        'intercept': fit['intercept'],
        'rSquared': fit['rSquared'],
        'rmse': fit['rmse'],
        'residuals': fit['residuals'],
    }


def heaps_law_fit(token_counts: list[int], type_counts: list[int]) -> dict:
    """Fit Heaps log-log vocabulary growth regression ln(V) = ln(K) + beta * ln(N)."""
    if not isinstance(token_counts, list) or not isinstance(type_counts, list):
        raise TypeError('Expected two lists of positive safe integers')
    if len(token_counts) != len(type_counts):
        raise ValueError('Token and type count lists must have equal length')
    for n_val, v_val in zip(token_counts, type_counts, strict=True):
        if (
            type(n_val) is not int
            or type(v_val) is not int
            or n_val < 1
            or v_val < 1
            or v_val > n_val
            or n_val > _MAX_SAFE
        ):
            raise ValueError('Counts must be positive safe integers with V <= N')
    m = len(token_counts)
    base = {
        'pointCount': m,
        'unit': 'vocabulary-growth',
    }
    if m < 2:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'At least two distinct corpus sizes are required',
            'beta': None,
            'constantK': None,
            'slope': None,
            'intercept': None,
            'rSquared': None,
            'rmse': None,
            'residuals': [],
        }
    xs = [math.log(n_val) for n_val in token_counts]
    ys = [math.log(v_val) for v_val in type_counts]
    fit = _ols_log_fit(xs, ys)
    if fit is None:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Token counts must contain at least two distinct values',
            'beta': None,
            'constantK': None,
            'slope': None,
            'intercept': None,
            'rSquared': None,
            'rmse': None,
            'residuals': [],
        }
    return {
        **base,
        'kind': 'observed',
        'value': fit['slope'],
        'reason': None,
        'beta': fit['slope'],
        'constantK': math.exp(fit['intercept']),
        'slope': fit['slope'],
        'intercept': fit['intercept'],
        'rSquared': fit['rSquared'],
        'rmse': fit['rmse'],
        'residuals': fit['residuals'],
    }


def _vocd_ttr(d: float, n: int) -> float:
    return (d / n) * (math.sqrt(1.0 + (2.0 * n) / d) - 1.0)


def _vocd_sse(log_d: float, sample_sizes: list[int], mean_ttrs: list[float]) -> float:
    d = math.exp(log_d)
    total = 0.0
    for n, target in zip(sample_sizes, mean_ttrs, strict=True):
        diff = _vocd_ttr(d, n) - target
        total += diff * diff
    return total


def _vocd_deriv(log_d: float, sample_sizes: list[int], mean_ttrs: list[float]) -> float:
    d = math.exp(log_d)
    total = 0.0
    for n, target in zip(sample_sizes, mean_ttrs, strict=True):
        r = n / d
        s = math.sqrt(1.0 + 2.0 * r)
        dg = r / (s * (1.0 + r + s))
        total += (_vocd_ttr(d, n) - target) * dg
    return total


def voc_d(
    tokens: list[str],
    seed: int = 1,
    trials: int = 100,
    sample_sizes: list[int] | None = None,
) -> dict:
    """Estimate voc-D via deterministic without-replacement subsampling and nonlinear least squares."""
    if not isinstance(tokens, list) or any(not isinstance(t, str) for t in tokens):
        raise TypeError('Expected a list of string tokens')
    if type(seed) is not int or seed < 1 or seed > _Z_MAX:
        raise ValueError('Seed must be an integer in [1, 2147483562]')
    if type(trials) is not int or trials < 1 or trials > 1000:
        raise ValueError('Trials must be an integer in [1, 1000]')
    sizes = list(range(35, 51)) if sample_sizes is None else sample_sizes
    if (
        not isinstance(sizes, list)
        or not sizes
        or any(type(s) is not int or s < 2 or s > _MAX_SAFE for s in sizes)
    ):
        raise ValueError('Sample sizes must be a nonempty list of integers >= 2')
    n_tokens = len(tokens)
    n_types = len(set(tokens))
    base = {
        'tokenCount': n_tokens,
        'typeCount': n_types,
        'sampleSizes': list(sizes),
        'trials': trials,
        'seed': seed,
        'protocol': 'lecuyer-1988-subsampling',
        'unit': 'D',
    }
    max_size = max(sizes)
    if n_tokens < max_size:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Token count is smaller than the largest sample size',
            'meanTtrs': [],
            'sse': None,
            'rmse': None,
        }
    if n_types < 2:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'At least two distinct token types are required',
            'meanTtrs': [],
            'sse': None,
            'rmse': None,
        }
    token_ids: dict[str, int] = {}
    encoded = []
    for t in tokens:
        tid = token_ids.get(t)
        if tid is None:
            tid = len(token_ids)
            token_ids[t] = tid
        encoded.append(tid)
    rng = _LecuyerRng(seed)
    indices = list(range(n_tokens))
    mean_ttrs = []
    for size in sizes:
        ttr_sum = 0.0
        for _ in range(trials):
            seen = set()
            for i in range(size):
                j = i + rng.next_below(n_tokens - i)
                indices[i], indices[j] = indices[j], indices[i]
                seen.add(encoded[indices[i]])
            ttr_sum += len(seen) / size
        mean_ttrs.append(ttr_sum / trials)
    if all(t >= 1.0 - 1e-12 for t in mean_ttrs):
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Sample TTR is identically 1.0; D is unbounded',
            'meanTtrs': mean_ttrs,
            'sse': None,
            'rmse': None,
        }
    lo_grid, hi_grid = -14.0, 16.0
    steps = 60
    grid = [lo_grid + (hi_grid - lo_grid) * i / steps for i in range(steps + 1)]
    vals = [_vocd_sse(x, sizes, mean_ttrs) for x in grid]
    best_i = min(range(len(grid)), key=vals.__getitem__)
    a = grid[max(0, best_i - 1)]
    b = grid[min(steps, best_i + 1)]
    if _vocd_deriv(a, sizes, mean_ttrs) <= 0.0 <= _vocd_deriv(b, sizes, mean_ttrs):
        for _ in range(80):
            mid = (a + b) / 2.0
            if _vocd_deriv(mid, sizes, mean_ttrs) < 0.0:
                a = mid
            else:
                b = mid
    else:
        phi = (math.sqrt(5.0) - 1.0) / 2.0
        c = b - phi * (b - a)
        d_pt = a + phi * (b - a)
        fc = _vocd_sse(c, sizes, mean_ttrs)
        fd = _vocd_sse(d_pt, sizes, mean_ttrs)
        for _ in range(80):
            if fc < fd:
                b = d_pt
                d_pt = c
                fd = fc
                c = b - phi * (b - a)
                fc = _vocd_sse(c, sizes, mean_ttrs)
            else:
                a = c
                c = d_pt
                fc = fd
                d_pt = a + phi * (b - a)
                fd = _vocd_sse(d_pt, sizes, mean_ttrs)
    best_log_d = (a + b) / 2.0
    d_value = math.exp(best_log_d)
    sse = _vocd_sse(best_log_d, sizes, mean_ttrs)
    return {
        **base,
        'kind': 'observed',
        'value': d_value,
        'reason': None,
        'meanTtrs': mean_ttrs,
        'sse': sse,
        'rmse': math.sqrt(sse / len(sizes)),
    }


def lexical_density(lexical_count: int, total_count: int) -> dict:
    """Compute Ure's lexical density (proportion and percentage) from token counts."""
    if type(lexical_count) is not int or type(total_count) is not int:
        raise ValueError('Counts must be nonnegative safe integers with lexicalCount <= totalCount')
    if (
        lexical_count < 0
        or total_count < 0
        or lexical_count > total_count
        or total_count > _MAX_SAFE
    ):
        raise ValueError('Counts must be nonnegative safe integers with lexicalCount <= totalCount')
    base = {
        'lexicalCount': lexical_count,
        'totalCount': total_count,
        'numerator': lexical_count,
        'denominator': total_count,
        'unit': 'ratio',
        'formulaVersion': '1.0',
    }
    if total_count == 0:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'proportion': None,
            'percentage': None,
            'reason': 'No tokens supplied',
        }
    proportion = lexical_count / total_count
    return {
        **base,
        'kind': 'observed',
        'value': proportion,
        'proportion': proportion,
        'percentage': proportion * 100.0,
        'reason': None,
    }


def compression_ratio(text: str) -> dict:
    """Compute cross-port deterministic LZ77 UTF-8 byte compression ratio (raw / compressed)."""
    from ..text_inspection import inspect_unicode_scalars

    scalar_res = inspect_unicode_scalars(text)
    if scalar_res['scalars'] is None:
        return {
            'original': text,
            'kind': 'unavailable',
            'value': None,
            'inverseRatio': None,
            'uncompressedBytes': None,
            'compressedBytes': None,
            'encoding': 'utf-8',
            'algorithm': 'deterministic-lz77-utf8-v1',
            'reason': 'Invalid Unicode scalar input',
        }
    raw = text.encode('utf-8')
    n = len(raw)
    if not n:
        return {
            'original': text,
            'kind': 'unavailable',
            'value': None,
            'inverseRatio': None,
            'uncompressedBytes': 0,
            'compressedBytes': 0,
            'encoding': 'utf-8',
            'algorithm': 'deterministic-lz77-utf8-v1',
            'reason': 'Empty input has zero UTF-8 bytes',
        }
    # Deterministic LZ77 greedy encoder: literal = 2 bytes (0x00, byte), match (len>=3, dist<=255, len<=255) = 3 bytes (0x01, dist, len).
    compressed_bytes = 0
    pos = 0
    while pos < n:
        best_len = 0
        window_start = max(0, pos - 255)
        max_len = min(255, n - pos)
        if max_len >= 3:
            for cand in range(window_start, pos):
                length = 0
                while length < max_len and raw[cand + length] == raw[pos + length]:
                    length += 1
                if length > best_len:
                    best_len = length
        if best_len >= 3:
            compressed_bytes += 3
            pos += best_len
        else:
            compressed_bytes += 2
            pos += 1
    return {
        'original': text,
        'kind': 'observed',
        'value': n / compressed_bytes,
        'inverseRatio': compressed_bytes / n,
        'uncompressedBytes': n,
        'compressedBytes': compressed_bytes,
        'encoding': 'utf-8',
        'algorithm': 'deterministic-lz77-utf8-v1',
        'reason': None,
    }


def _type7_quantile(sorted_vals: list[float], p: float) -> float:
    h = (len(sorted_vals) - 1) * p
    lo = math.floor(h)
    hi = math.ceil(h)
    fraction = h - lo
    if sorted_vals[lo] == sorted_vals[hi]:
        return sorted_vals[lo]
    if max(abs(sorted_vals[lo]), abs(sorted_vals[hi])) < 2.2250738585072014e-308:
        scale = 4503599627370496.0
        return (
            (sorted_vals[lo] * scale) * (1.0 - fraction) + (sorted_vals[hi] * scale) * fraction
        ) / scale
    return sorted_vals[lo] * (1.0 - fraction) + sorted_vals[hi] * fraction


def _check_positive_finite(val: object, message: str) -> float:
    if type(val) not in (int, float):
        raise ValueError(message)
    try:
        fval = float(val)
    except OverflowError as exc:
        raise ValueError(message) from exc
    if not math.isfinite(fval) or fval <= 0.0:
        raise ValueError(message)
    return fval


def _check_nonnegative_finite(val: object, message: str) -> float:
    if type(val) not in (int, float):
        raise ValueError(message)
    try:
        fval = float(val)
    except OverflowError as exc:
        raise ValueError(message) from exc
    if not math.isfinite(fval) or fval < 0.0:
        raise ValueError(message)
    return fval


def lexical_sophistication(
    tokens: list[str],
    reference_frequencies: Mapping[str, float | int],
    *,
    reference_total: float | int | None = None,
    threshold_percentile: float | None = None,
    frequency_threshold: float | int | None = None,
    age_of_acquisition: Mapping[str, float | int] | None = None,
    provenance: str | None = None,
) -> dict:
    """Compute reference-corpus lexical sophistication, coverage, OOV rate, rare share, and AoA."""
    if not isinstance(tokens, list) or any(not isinstance(t, str) for t in tokens):
        raise TypeError('Expected a list of string tokens')
    if not isinstance(reference_frequencies, Mapping) or not reference_frequencies:
        raise ValueError(
            'reference_frequencies must be a nonempty mapping of token to positive frequency'
        )
    ref_freqs: dict[str, float] = {}
    for key, val in reference_frequencies.items():
        if not isinstance(key, str) or not key:
            raise ValueError('reference_frequencies keys must be nonempty strings')
        ref_freqs[key] = _check_positive_finite(
            val, 'reference_frequencies values must be positive finite numbers'
        )

    ref_total_val: float | None = None
    if reference_total is not None:
        ref_total_val = _check_positive_finite(
            reference_total, 'reference_total must be a positive finite number'
        )

    if threshold_percentile is not None and frequency_threshold is not None:
        raise ValueError('Specify either threshold_percentile or frequency_threshold, not both')
    thresh_pct: float | None = None
    if threshold_percentile is not None:
        thresh_pct = _check_positive_finite(
            threshold_percentile, 'threshold_percentile must be in (0, 1)'
        )
        if thresh_pct >= 1.0:
            raise ValueError('threshold_percentile must be in (0, 1)')
    freq_thresh: float | None = None
    if frequency_threshold is not None:
        freq_thresh = _check_positive_finite(
            frequency_threshold, 'frequency_threshold must be a positive finite number'
        )

    aoa_map: dict[str, float] | None = None
    if age_of_acquisition is not None:
        if not isinstance(age_of_acquisition, Mapping):
            raise TypeError('age_of_acquisition must be a mapping or null')
        aoa_map = {}
        for key, val in age_of_acquisition.items():
            if not isinstance(key, str) or not key:
                raise ValueError('age_of_acquisition keys must be nonempty strings')
            aoa_map[key] = _check_nonnegative_finite(
                val, 'age_of_acquisition values must be nonnegative finite numbers'
            )

    clean_provenance: str | None = None
    if provenance is not None:
        if not isinstance(provenance, str) or not provenance.strip():
            raise ValueError('provenance must be a nonempty string when provided')
        clean_provenance = provenance.strip()

    n_tokens = len(tokens)
    unique_tokens = set(tokens)
    n_types = len(unique_tokens)

    covered_freqs = [ref_freqs[t] for t in tokens if t in ref_freqs]
    covered_tokens = len(covered_freqs)
    oov_tokens = n_tokens - covered_tokens
    covered_types = sum(1 for t in unique_tokens if t in ref_freqs)
    oov_types = n_types - covered_types

    aoa_vals = [aoa_map[t] for t in tokens if aoa_map is not None and t in aoa_map]

    def _aoa_sub(reason_empty: str) -> dict:
        if aoa_map is None:
            return {
                'kind': 'N/A',
                'value': None,
                'coveredTokenCount': None,
                'tokenCoverage': None,
                'reason': 'ageOfAcquisition ratings not supplied',
            }
        if n_tokens == 0:
            return {
                'kind': 'unavailable',
                'value': None,
                'coveredTokenCount': 0,
                'tokenCoverage': None,
                'reason': reason_empty,
            }
        if not aoa_vals:
            return {
                'kind': 'unavailable',
                'value': None,
                'coveredTokenCount': 0,
                'tokenCoverage': 0.0,
                'reason': 'No tokens covered by age-of-acquisition ratings',
            }
        return {
            'kind': 'observed',
            'value': sum(aoa_vals) / len(aoa_vals),
            'coveredTokenCount': len(aoa_vals),
            'tokenCoverage': len(aoa_vals) / n_tokens,
            'reason': None,
        }

    base = {
        'tokenCount': n_tokens,
        'typeCount': n_types,
        'coveredTokenCount': covered_tokens,
        'oovTokenCount': oov_tokens,
        'coveredTypeCount': covered_types,
        'oovTypeCount': oov_types,
        'numerator': covered_tokens,
        'denominator': n_tokens,
        'unit': 'mean log10 frequency',
        'requiresMatchedReferenceCorpus': True,
        'provenance': clean_provenance,
        'formulaVersion': '1.0',
    }

    if n_tokens == 0:
        unavail_reason = 'No tokens supplied'
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': unavail_reason,
            'coverage': None,
            'tokenCoverage': None,
            'oovRate': None,
            'typeCoverage': None,
            'meanLog10Frequency': None,
            'meanLnFrequency': None,
            'meanZipfFrequency': (
                {'kind': 'N/A', 'value': None, 'reason': 'referenceTotal not supplied'}
                if ref_total_val is None
                else {'kind': 'unavailable', 'value': None, 'reason': unavail_reason}
            ),
            'shareBelowThreshold': (
                {
                    'kind': 'N/A',
                    'value': None,
                    'reason': 'No reference threshold or percentile supplied',
                }
                if thresh_pct is None and freq_thresh is None
                else {'kind': 'unavailable', 'value': None, 'reason': unavail_reason}
            ),
            'meanAgeOfAcquisition': _aoa_sub(unavail_reason),
        }

    tok_cov = covered_tokens / n_tokens
    oov_rate = oov_tokens / n_tokens
    typ_cov = covered_types / n_types

    if covered_tokens == 0:
        unavail_reason = 'No tokens covered by reference frequencies'
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': unavail_reason,
            'coverage': tok_cov,
            'tokenCoverage': tok_cov,
            'oovRate': oov_rate,
            'typeCoverage': typ_cov,
            'meanLog10Frequency': None,
            'meanLnFrequency': None,
            'meanZipfFrequency': (
                {'kind': 'N/A', 'value': None, 'reason': 'referenceTotal not supplied'}
                if ref_total_val is None
                else {'kind': 'unavailable', 'value': None, 'reason': unavail_reason}
            ),
            'shareBelowThreshold': (
                {
                    'kind': 'N/A',
                    'value': None,
                    'reason': 'No reference threshold or percentile supplied',
                }
                if thresh_pct is None and freq_thresh is None
                else {'kind': 'unavailable', 'value': None, 'reason': unavail_reason}
            ),
            'meanAgeOfAcquisition': _aoa_sub(unavail_reason),
        }

    mean_log10 = sum(math.log10(f) for f in covered_freqs) / covered_tokens
    mean_ln = sum(math.log(f) for f in covered_freqs) / covered_tokens

    if ref_total_val is None:
        zipf_sub = {'kind': 'N/A', 'value': None, 'reason': 'referenceTotal not supplied'}
    else:
        log10_total = math.log10(ref_total_val)
        mean_zipf = sum(math.log10(f) - log10_total + 9.0 for f in covered_freqs) / covered_tokens
        zipf_sub = {
            'kind': 'observed',
            'value': mean_zipf,
            'unit': 'Zipf scale (log10 per billion)',
            'referenceTotal': ref_total_val,
            'reason': None,
        }

    if thresh_pct is not None:
        cutoff = _type7_quantile(sorted(ref_freqs.values()), thresh_pct)
        below = sum(1 for f in covered_freqs if f < cutoff)
        thresh_sub = {
            'kind': 'observed',
            'value': below / covered_tokens,
            'threshold': cutoff,
            'thresholdType': 'reference-percentile',
            'thresholdPercentile': thresh_pct,
            'belowCount': below,
            'denominator': covered_tokens,
            'reason': None,
        }
    elif freq_thresh is not None:
        below = sum(1 for f in covered_freqs if f < freq_thresh)
        thresh_sub = {
            'kind': 'observed',
            'value': below / covered_tokens,
            'threshold': freq_thresh,
            'thresholdType': 'frequency-threshold',
            'thresholdPercentile': None,
            'belowCount': below,
            'denominator': covered_tokens,
            'reason': None,
        }
    else:
        thresh_sub = {
            'kind': 'N/A',
            'value': None,
            'reason': 'No reference threshold or percentile supplied',
        }

    return {
        **base,
        'kind': 'observed',
        'value': mean_log10,
        'reason': None,
        'coverage': tok_cov,
        'tokenCoverage': tok_cov,
        'oovRate': oov_rate,
        'typeCoverage': typ_cov,
        'meanLog10Frequency': mean_log10,
        'meanLnFrequency': mean_ln,
        'meanZipfFrequency': zipf_sub,
        'shareBelowThreshold': thresh_sub,
        'meanAgeOfAcquisition': _aoa_sub('No tokens supplied'),
    }


def _summarize_diction_dimension(labels: list[str | None]) -> dict:
    counts: dict[str, int] = {}
    classified = 0
    ambiguous = 0
    unclassified = 0
    for label in labels:
        if label is None:
            unclassified += 1
        elif label == 'ambiguous':
            ambiguous += 1
        else:
            classified += 1
            counts[label] = counts.get(label, 0) + 1
    ordered_counts = {k: counts[k] for k in sorted(counts)}
    fractions = {k: c / classified for k, c in ordered_counts.items()} if classified > 0 else {}
    return {
        'counts': ordered_counts,
        'fractions': fractions,
        'classifiedCount': classified,
        'ambiguousCount': ambiguous,
        'unclassifiedCount': unclassified,
    }


def diction_profile(tokens: list[dict], *, provenance: str | None = None) -> dict:
    """Summarize lexical stratum (etymology) and register/era/concreteness diction annotations."""
    if not isinstance(tokens, list):
        raise TypeError('Expected a list of token dictionaries')
    clean_provenance: str | None = None
    if provenance is not None:
        if not isinstance(provenance, str) or not provenance.strip():
            raise ValueError('provenance must be a nonempty string when provided')
        clean_provenance = provenance.strip()

    stratum_tok_counts: dict[str, int] = {}
    classified_tok = 0
    ambiguous_tok = 0
    unclassified_tok = 0

    type_strata: dict[str, set[str]] = {}
    type_ambiguous: dict[str, bool] = {}

    registers: list[str | None] = []
    eras: list[str | None] = []
    concreteness_vals: list[str | None] = []

    for item in tokens:
        if not isinstance(item, dict):
            raise TypeError('Each token entry must be a dictionary')
        tok = item.get('token')
        if not isinstance(tok, str) or not tok:
            raise ValueError('Each token entry requires a nonempty string token')
        ambiguous = item.get('ambiguous', False)
        if type(ambiguous) is not bool:
            raise TypeError('Token ambiguous flag must be a boolean')

        def _opt_label(field: str, entry: dict = item) -> str | None:
            val = entry.get(field)
            if val is None:
                return None
            if not isinstance(val, str) or not val.strip():
                raise ValueError(f'Token {field} must be a nonempty string or null')
            return val.strip()

        stratum = _opt_label('stratum')
        registers.append(_opt_label('register'))
        eras.append(_opt_label('era'))
        concreteness_vals.append(_opt_label('concreteness'))

        if tok not in type_strata:
            type_strata[tok] = set()
            type_ambiguous[tok] = False

        if ambiguous or stratum == 'ambiguous':
            ambiguous_tok += 1
            type_ambiguous[tok] = True
        elif stratum is not None:
            classified_tok += 1
            stratum_tok_counts[stratum] = stratum_tok_counts.get(stratum, 0) + 1
            type_strata[tok].add(stratum)
        else:
            unclassified_tok += 1

    stratum_typ_counts: dict[str, int] = {}
    classified_typ = 0
    ambiguous_typ = 0
    unclassified_typ = 0
    for tok, strata in type_strata.items():
        if type_ambiguous[tok] or len(strata) > 1:
            ambiguous_typ += 1
        elif len(strata) == 1:
            classified_typ += 1
            label = next(iter(strata))
            stratum_typ_counts[label] = stratum_typ_counts.get(label, 0) + 1
        else:
            unclassified_typ += 1

    n_tokens = len(tokens)
    n_types = len(type_strata)
    ord_tok_counts = {k: stratum_tok_counts[k] for k in sorted(stratum_tok_counts)}
    ord_typ_counts = {k: stratum_typ_counts[k] for k in sorted(stratum_typ_counts)}
    tok_fractions = (
        {k: c / classified_tok for k, c in ord_tok_counts.items()} if classified_tok > 0 else {}
    )
    typ_fractions = (
        {k: c / classified_typ for k, c in ord_typ_counts.items()} if classified_typ > 0 else {}
    )
    tok_cov = classified_tok / n_tokens if n_tokens > 0 else None
    typ_cov = classified_typ / n_types if n_types > 0 else None

    if classified_tok == 0:
        kind = 'unavailable'
        value = None
        reason = (
            'No tokens supplied' if n_tokens == 0 else 'No non-ambiguous stratum-classified tokens'
        )
    else:
        kind = 'observed'
        value = tok_fractions
        reason = None

    return {
        'kind': kind,
        'value': value,
        'reason': reason,
        'tokenCount': n_tokens,
        'typeCount': n_types,
        'classifiedTokenCount': classified_tok,
        'ambiguousTokenCount': ambiguous_tok,
        'unclassifiedTokenCount': unclassified_tok,
        'classifiedTypeCount': classified_typ,
        'ambiguousTypeCount': ambiguous_typ,
        'unclassifiedTypeCount': unclassified_typ,
        'tokenCoverage': tok_cov,
        'typeCoverage': typ_cov,
        'coverage': tok_cov,
        'numerator': classified_tok,
        'denominator': n_tokens,
        'unit': 'stratum-fraction',
        'stratumTokenCounts': ord_tok_counts,
        'stratumTokenFractions': tok_fractions,
        'stratumTypeCounts': ord_typ_counts,
        'stratumTypeFractions': typ_fractions,
        'registerSummary': _summarize_diction_dimension(registers),
        'eraSummary': _summarize_diction_dimension(eras),
        'concretenessSummary': _summarize_diction_dimension(concreteness_vals),
        'ambiguousPreservedSeparately': True,
        'provenance': clean_provenance,
        'formulaVersion': '1.0',
    }
