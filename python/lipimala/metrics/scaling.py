"""Lexical scaling laws (Zipf, Heaps) and subsampled voc-D."""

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
