"""Agreement between two independent nominal raters."""


def cohen_kappa(rater_a: list[str | None], rater_b: list[str | None]) -> dict:
    """Compute nominal Cohen's kappa over aligned, complete rating pairs.

    Labels are compared as supplied. Confusion entries list the nonzero
    cells in first occurrence order, indexed into the returned labels.
    """
    if not isinstance(rater_a, list) or not isinstance(rater_b, list):
        raise TypeError('Expected two lists of string labels or null')
    if len(rater_a) != len(rater_b):
        raise ValueError('Rating lists must have equal length')

    indices: dict[str, int] = {}
    counts_a: list[int] = []
    counts_b: list[int] = []
    cells: dict[tuple[int, int], int] = {}
    evaluated = agreements = 0
    for a, b in zip(rater_a, rater_b, strict=True):
        if any(label is not None and not isinstance(label, str) for label in (a, b)):
            raise TypeError('Ratings must be strings or null')
        if a is None or b is None:
            continue
        for label in (a, b):
            if label not in indices:
                indices[label] = len(indices)
                counts_a.append(0)
                counts_b.append(0)
        row, col = indices[a], indices[b]
        counts_a[row] += 1
        counts_b[col] += 1
        cells[row, col] = cells.get((row, col), 0) + 1
        agreements += a == b
        evaluated += 1

    observed_agreement = expected_agreement = numerator = denominator = value = None
    if evaluated:
        observed_agreement = agreements / evaluated
        expected_agreement = 0.0
        for count_a, count_b in zip(counts_a, counts_b, strict=True):
            expected_agreement += (count_a / evaluated) * (count_b / evaluated)
        numerator = observed_agreement - expected_agreement
        denominator = 1 - expected_agreement
        if denominator:
            value = numerator / denominator

    reason = None
    if not evaluated:
        reason = 'No complete rating pairs'
    elif value is None:
        reason = 'Expected agreement is one'
    return {
        'kind': 'observed' if value is not None else 'unavailable',
        'value': value,
        'reason': reason,
        'unit': 'item',
        'totalItems': len(rater_a),
        'evaluatedItems': evaluated,
        'excludedItems': len(rater_a) - evaluated,
        'coverage': evaluated / len(rater_a) if rater_a else None,
        'agreementCount': agreements,
        'observedAgreement': observed_agreement,
        'expectedAgreement': expected_agreement,
        'numerator': numerator,
        'denominator': denominator,
        'labels': list(indices),
        'raterACounts': counts_a,
        'raterBCounts': counts_b,
        'confusion': [
            {'row': row, 'column': col, 'count': count} for (row, col), count in cells.items()
        ],
    }


def weighted_cohen_kappa(
    rater_a: list[str | None],
    rater_b: list[str | None],
    order: list[str],
    weighting: str,
) -> dict:
    """Compute weighted ordinal kappa with linear or quadratic disagreement."""
    if (
        not isinstance(order, list)
        or len(order) < 2
        or any(not isinstance(label, str) for label in order)
        or len(set(order)) != len(order)
    ):
        raise ValueError('Expected at least two distinct ordered string labels')
    if weighting not in ('linear', 'quadratic'):
        raise ValueError('Weighting must be linear or quadratic')
    nominal = cohen_kappa(rater_a, rater_b)
    ranks = {label: i for i, label in enumerate(order)}
    if any(label not in ranks for label in nominal['labels']):
        raise ValueError('Complete rating pairs must use declared labels')

    def penalty(row: int, column: int) -> float:
        distance = abs(positions[row] - positions[column]) / (len(order) - 1)
        return distance * distance if weighting == 'quadratic' else distance

    n = nominal['evaluatedItems']
    observed = expected = value = None
    if n:
        positions = [ranks[label] for label in nominal['labels']]
        observed = 0.0
        for cell in nominal['confusion']:
            observed += (cell['count'] / n) * penalty(cell['row'], cell['column'])
        expected = 0.0
        for row, count_a in enumerate(nominal['raterACounts']):
            for column, count_b in enumerate(nominal['raterBCounts']):
                expected += ((count_a / n) * (count_b / n)) * penalty(row, column)
        if expected > 0:
            value = 1 - observed / expected

    return {
        'kind': 'observed' if value is not None else 'unavailable',
        'value': value,
        'reason': (
            'No complete rating pairs'
            if not n
            else 'Expected weighted disagreement is zero'
            if value is None
            else None
        ),
        'weighting': weighting,
        'categoryOrder': list(order),
        'observedDisagreement': observed,
        'expectedDisagreement': expected,
        'nominal': nominal,
    }


def fleiss_kappa(counts: list[list[int]]) -> dict:
    """Compute Fleiss' kappa from item-by-category rating counts.

    Every item must have the same number of ratings (at least two). Rater
    identities and category definitions are supplied by the caller.
    """
    if not isinstance(counts, list):
        raise TypeError('Expected a list of count rows')
    width = len(counts[0]) if counts and isinstance(counts[0], list) else 0
    ratings = None
    for row in counts:
        if not isinstance(row, list) or not width or len(row) != width:
            raise ValueError('Count rows must have the same positive width')
        if any(type(x) is not int or x < 0 or x > 9007199254740991 for x in row):
            raise ValueError('Counts must be nonnegative safe integers')
        total = sum(row)
        if total < 2 or total > 9007199254740991 or (ratings is not None and total != ratings):
            raise ValueError('Each item must have the same safe rating count of at least two')
        ratings = total
    item_agreements = []
    proportions = [0.0] * width
    observed = expected = numerator = denominator = value = None
    if counts:
        for row in counts:
            agreement = 0.0
            for j, count in enumerate(row):
                proportion = count / ratings
                proportions[j] += proportion / len(counts)
                agreement += proportion * ((count - 1) / (ratings - 1))
            item_agreements.append(agreement)
        observed = sum(item_agreements) / len(counts)
        if any(all(row[j] == ratings for row in counts) for j in range(width)):
            proportions = [float(count == ratings) for count in counts[0]]
        expected = sum(p * p for p in proportions)
        numerator = observed - expected
        denominator = 1 - expected
        if denominator > 0:
            value = numerator / denominator
    reason = None
    if not counts:
        reason = 'No rated items'
    elif value is None:
        reason = 'Expected agreement is one'
    return {
        'kind': 'observed' if value is not None else 'unavailable',
        'value': value,
        'reason': reason,
        'unit': 'item',
        'itemCount': len(counts),
        'categoryCount': width,
        'ratingsPerItem': ratings,
        'itemAgreements': item_agreements,
        'categoryProportions': proportions,
        'observedAgreement': observed,
        'expectedAgreement': expected,
        'numerator': numerator,
        'denominator': denominator,
    }


def _validate_paired_finite_numbers(
    x: list[float | None], y: list[float | None]
) -> list[tuple[float, float]]:
    import math

    if not isinstance(x, list) or not isinstance(y, list):
        raise TypeError('Expected two lists of numbers or null')
    if len(x) != len(y):
        raise ValueError('Observation lists must have equal length')
    for item in x + y:
        if item is not None and (
            type(item) not in (int, float)
            or item < -1.7976931348623157e308
            or item > 1.7976931348623157e308
            or not math.isfinite(item)
        ):
            raise ValueError('Observations must be finite numbers or null')
    return [
        (float(a), float(b)) for a, b in zip(x, y, strict=True) if a is not None and b is not None
    ]


def spearman_rho(x: list[float | None], y: list[float | None]) -> dict:
    """Pearson correlation of average ranks for complete paired observations."""
    import math

    pairs = _validate_paired_finite_numbers(x, y)
    for item in x + y:
        if type(item) is int and abs(item) > 9007199254740991:
            raise ValueError(
                'Integer observations outside [-9007199254740991, 9007199254740991] require '
                'spearman_exact_integers or spearman_exact_decimals'
            )

    def ranks(values):
        order = sorted(range(len(values)), key=values.__getitem__)
        result = [0.0] * len(order)
        start = 0
        while start < len(order):
            end = start + 1
            while end < len(order) and values[order[end]] == values[order[start]]:
                end += 1
            rank = (start + 1 + end) / 2
            for position in range(start, end):
                result[order[position]] = rank
            start = end
        return result

    ranks_x = ranks([a for a, _ in pairs])
    ranks_y = ranks([b for _, b in pairs])
    n = len(pairs)
    mean = (n + 1) / 2
    cross = variance_x = variance_y = 0.0
    for a, b in zip(ranks_x, ranks_y, strict=True):
        dx, dy = a - mean, b - mean
        cross += dx * dy
        variance_x += dx * dx
        variance_y += dy * dy
    denominator = math.sqrt(variance_x) * math.sqrt(variance_y)
    value = max(-1.0, min(1.0, cross / denominator)) if n >= 2 and denominator else None
    reason = None
    if n < 2:
        reason = 'Fewer than two complete pairs'
    elif denominator == 0:
        reason = 'At least one rank sequence is constant'
    return {
        'kind': 'observed' if value is not None else 'unavailable',
        'value': value,
        'reason': reason,
        'unit': 'item',
        'totalItems': len(x),
        'evaluatedItems': n,
        'excludedItems': len(x) - n,
        'coverage': n / len(x) if x else None,
        'ranksX': ranks_x,
        'ranksY': ranks_y,
        'numerator': cross,
        'denominator': denominator,
        'rankSquaredDeviationX': variance_x,
        'rankSquaredDeviationY': variance_y,
    }


def kendall_tau_b(x: list[float | None], y: list[float | None]) -> dict:
    """Kendall tau-b over complete paired observations with exact tie counts.

    Uses pair enumeration, requiring quadratic time in the number of pairs.
    """
    import math

    ranked = spearman_rho(x, y)
    n = ranked['evaluatedItems']
    if n * (n - 1) // 2 > 9007199254740991:
        raise ValueError('Pair count exceeds the safe integer range')
    concordant = discordant = ties_x = ties_y = ties_both = 0
    for i in range(n):
        for j in range(i + 1, n):
            a = (ranked['ranksX'][i] > ranked['ranksX'][j]) - (
                ranked['ranksX'][i] < ranked['ranksX'][j]
            )
            b = (ranked['ranksY'][i] > ranked['ranksY'][j]) - (
                ranked['ranksY'][i] < ranked['ranksY'][j]
            )
            if a == 0 and b == 0:
                ties_both += 1
            elif a == 0:
                ties_x += 1
            elif b == 0:
                ties_y += 1
            elif a == b:
                concordant += 1
            else:
                discordant += 1
    numerator = concordant - discordant
    denominator = math.sqrt(concordant + discordant + ties_x) * math.sqrt(
        concordant + discordant + ties_y
    )
    value = max(-1.0, min(1.0, numerator / denominator)) if denominator else None
    return {
        'kind': 'observed' if value is not None else 'unavailable',
        'value': value,
        'reason': None if value is not None else 'Insufficient variation in paired observations',
        'unit': 'item pair',
        'totalItems': len(x),
        'evaluatedItems': n,
        'excludedItems': len(x) - n,
        'coverage': n / len(x) if x else None,
        'concordant': concordant,
        'discordant': discordant,
        'tiesXOnly': ties_x,
        'tiesYOnly': ties_y,
        'tiesBoth': ties_both,
        'numerator': numerator,
        'denominator': denominator,
    }


def bland_altman(x: list[float | None], y: list[float | None]) -> dict:
    """Describe paired differences x-y with 1.96-sample-SD limits.

    Missing pairs are excluded. Repeated-measures corrections, uncertainty
    intervals, and judgments of acceptable agreement are not provided.
    """
    import math

    pairs = _validate_paired_finite_numbers(x, y)
    n = len(pairs)
    points = []
    reason = None
    for a, b in zip(x, y, strict=True):
        if a is None or b is None:
            continue
        a, b = float(a), float(b)
        difference = a - b
        total = a + b
        mean = total / 2 if math.isfinite(total) else a / 2 + b / 2
        if not math.isfinite(difference) or not math.isfinite(mean):
            reason = 'Paired differences exceed the finite numeric range'
            break
        points.append({'mean': mean, 'difference': difference})
    bias = sd = lower = upper = None
    if reason is None and n < 2:
        reason = 'Fewer than two complete pairs'
    elif reason is None:
        # Center before scaling to preserve small differences on a large offset.
        origin = points[0]['difference']
        offsets = [p['difference'] - origin for p in points]
        if not all(math.isfinite(offset) for offset in offsets):
            origin = 0.0
            offsets = [p['difference'] for p in points]
        scale = max(abs(offset) for offset in offsets)
        if scale:
            average = 0.0
            for offset in offsets:
                average += offset / scale / n
            squared = 0.0
            for offset in offsets:
                squared += (offset / scale - average) ** 2
            bias = origin + average * scale
            sd = math.sqrt(squared / (n - 1)) * scale
        else:
            bias, sd = origin, 0.0
        lower = bias - 1.96 * sd
        upper = bias + 1.96 * sd
        if not all(math.isfinite(v) for v in (bias, sd, lower, upper)):
            reason = 'Agreement limits exceed the finite numeric range'
            bias = sd = lower = upper = None
    return {
        'kind': 'unavailable' if reason else 'observed',
        'value': None
        if reason
        else {'bias': bias, 'sampleSD': sd, 'lowerLimit': lower, 'upperLimit': upper},
        'reason': reason,
        'unit': 'paired measurement',
        'totalItems': len(x),
        'evaluatedItems': n,
        'excludedItems': len(x) - n,
        'coverage': n / len(x) if x else None,
        'differenceConvention': 'x-y',
        'limitMultiplier': 1.96,
        'points': points if len(points) == n else None,
    }


def _exact_integer_order(values):
    """Map canonical decimal integer strings to order-preserving finite ranks."""
    import re

    if not isinstance(values, list):
        raise TypeError('Expected a list of canonical integer strings or null')
    if any(
        v is not None and (not isinstance(v, str) or not re.fullmatch(r'0|-?[1-9][0-9]*', v))
        for v in values
    ):
        raise ValueError('Expected canonical decimal integer strings or null')

    def key(v):
        if v.startswith('-'):
            digits = v[1:]
            return (0, -len(digits), tuple(-ord(c) for c in digits))
        return (1, len(v), tuple(ord(c) for c in v))

    ordered = sorted({v for v in values if v is not None}, key=key)
    positions = {v: i for i, v in enumerate(ordered)}
    return [None if v is None else positions[v] for v in values]


def spearman_exact_integers(x, y):
    """Rank canonical decimal integer strings exactly, including beyond binary64."""
    return spearman_rho(_exact_integer_order(x), _exact_integer_order(y))


def kendall_exact_integers(x, y):
    """Compute Kendall tau-b for canonical decimal integer strings."""
    return kendall_tau_b(_exact_integer_order(x), _exact_integer_order(y))


def _decimal_integer_strings(values):
    """Scale decimal strings to a common power of ten without numeric conversion."""
    import re

    if not isinstance(values, list):
        raise TypeError('Expected a list of decimal strings or null')
    pattern = r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?'
    if any(
        v is not None and (not isinstance(v, str) or not re.fullmatch(pattern, v)) for v in values
    ):
        raise ValueError('Expected plain decimal strings or null')
    scale = max((len(v.partition('.')[2]) for v in values if v is not None), default=0)
    result = []
    for value in values:
        if value is None:
            result.append(None)
            continue
        negative = value.startswith('-')
        unsigned = value[1:] if negative else value
        whole, _, fraction = unsigned.partition('.')
        digits = (whole + fraction + '0' * (scale - len(fraction))).lstrip('0') or '0'
        result.append('-' + digits if negative and digits != '0' else digits)
    return result


def spearman_exact_decimals(x, y):
    """Compute Spearman rho from plain decimal strings with exact input ordering."""
    return spearman_exact_integers(_decimal_integer_strings(x), _decimal_integer_strings(y))


def kendall_exact_decimals(x, y):
    """Compute Kendall tau-b from plain decimal strings with exact input ordering."""
    return kendall_exact_integers(_decimal_integer_strings(x), _decimal_integer_strings(y))


def paired_rank_biserial(differences: list[int]) -> dict:
    """Matched-pairs rank-biserial effect on safe integer differences.

    Remove zero differences, assign midranks to tied absolute magnitudes, and
    return (positive rank sum - negative rank sum) / total rank sum.
    """
    if not isinstance(differences, list):
        raise TypeError('Expected a list of integer differences')
    if any(type(x) is not int or abs(x) > 9007199254740991 for x in differences):
        raise ValueError('Differences must be safe integers')
    values = sorted((x for x in differences if x != 0), key=abs)
    n = len(values)
    if n > 94906265:
        raise ValueError('Doubled rank sum exceeds safe integer range')
    base = {
        'pairCount': len(differences),
        'nonzeroCount': n,
        'zeroCount': len(differences) - n,
        'tiePolicy': 'absolute-value midranks',
        'zeroPolicy': 'exclude',
    }
    if not n:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'No nonzero differences',
            'positiveRankSumTimesTwo': 0,
            'negativeRankSumTimesTwo': 0,
            'numerator': 0,
            'denominator': 0,
            'tiedGroups': 0,
        }
    pos = neg = ties = 0
    i = 0
    while i < n:
        j = i + 1
        while j < n and abs(values[j]) == abs(values[i]):
            j += 1
        rank2 = i + 1 + j
        ties += j - i > 1
        for value in values[i:j]:
            if value > 0:
                pos += rank2
            else:
                neg += rank2
        i = j
    denominator = pos + neg
    return {
        **base,
        'kind': 'observed',
        'value': (pos - neg) / denominator,
        'reason': None,
        'positiveRankSumTimesTwo': pos,
        'negativeRankSumTimesTwo': neg,
        'numerator': pos - neg,
        'denominator': denominator,
        'tiedGroups': ties,
    }


def cliffs_delta(first: list[int], second: list[int]) -> dict:
    """Independent-sample ordinal dominance for safe integer observations."""
    from bisect import bisect_left, bisect_right

    if not isinstance(first, list) or not isinstance(second, list):
        raise TypeError('Expected two lists of integer observations')
    if any(type(x) is not int or abs(x) > 9007199254740991 for x in first + second):
        raise ValueError('Observations must be safe integers')
    n, m = len(first), len(second)
    if n * m > 9007199254740991:
        raise ValueError('Pair count exceeds safe integer range')
    base = {'firstCount': n, 'secondCount': m, 'orientation': 'first compared with second'}
    if not n or not m:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'An independent sample is empty',
            'wins': 0,
            'losses': 0,
            'ties': 0,
            'numerator': 0,
            'denominator': 0,
        }
    ordered = sorted(second)
    wins = losses = ties = 0
    for x in first:
        low, high = bisect_left(ordered, x), bisect_right(ordered, x)
        wins += low
        ties += high - low
        losses += m - high
    numerator = wins - losses
    return {
        **base,
        'kind': 'observed',
        'value': numerator / (n * m),
        'reason': None,
        'wins': wins,
        'losses': losses,
        'ties': ties,
        'numerator': numerator,
        'denominator': n * m,
    }


def krippendorff_alpha(ratings: list[list[object]], metric: str = 'nominal') -> dict:
    """Krippendorff's alpha reliability across nominal, ordinal, interval, or ratio metrics."""
    import math

    if metric not in ('nominal', 'ordinal', 'interval', 'ratio'):
        raise ValueError('Unknown reliability metric')
    if not isinstance(ratings, list):
        raise TypeError('Ratings must be a list of unit rating lists')
    evaluable = []
    for row in ratings:
        if not isinstance(row, list):
            raise TypeError('Each unit must be a list of ratings')
        unit = []
        for item in row:
            if item is None:
                continue
            if metric == 'nominal':
                if not isinstance(item, str):
                    raise ValueError('Nominal ratings must be strings or null')
                unit.append(item)
            else:
                if type(item) not in (int, float):
                    raise ValueError('Numeric ratings must be finite numbers or null')
                try:
                    finite = math.isfinite(item)
                except OverflowError:
                    finite = False
                if not finite:
                    raise ValueError('Numeric ratings must be finite numbers or null')
                val = float(item)
                if metric == 'ratio' and val < 0:
                    raise ValueError('Ratio ratings must be nonnegative')
                unit.append(val)
        if len(unit) >= 2:
            evaluable.append(unit)
    n_pairable = sum(len(u) for u in evaluable)
    base = {
        'metric': metric,
        'unitCount': len(ratings),
        'evaluableUnitCount': len(evaluable),
        'excludedUnitCount': len(ratings) - len(evaluable),
        'pairableRatingCount': n_pairable,
    }
    if n_pairable < 2:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Fewer than two pairable ratings',
            'observedDisagreement': None,
            'expectedDisagreement': None,
            'rawAgreement': None,
            'categories': [],
            'marginals': [],
        }
    cats = sorted({x for u in evaluable for x in u})
    idx = {c: i for i, c in enumerate(cats)}
    k_len = len(cats)
    o = [[0.0] * k_len for _ in range(k_len)]
    n = [0] * k_len
    for u in evaluable:
        w = 1.0 / (len(u) - 1)
        counts = {}
        for x in u:
            ci = idx[x]
            counts[ci] = counts.get(ci, 0) + 1
        for c, cn in counts.items():
            n[c] += cn
            if cn >= 2:
                o[c][c] += w * cn * (cn - 1)
            for k, kn in counts.items():
                if k != c:
                    o[c][k] += w * cn * kn
    raw = sum(o[c][c] for c in range(k_len)) / n_pairable
    cum = []
    running = 0
    for c in range(k_len):
        running += n[c]
        cum.append(running)

    def delta2(c: int, k: int) -> float:
        if metric == 'nominal':
            return 1.0
        if metric == 'ordinal':
            s = cum[k] - (cum[c - 1] if c > 0 else 0)
            d = s - (n[c] + n[k]) / 2.0
            return d * d
        if metric == 'interval':
            d = cats[c] - cats[k]
            return d * d
        d = (cats[c] - cats[k]) / (cats[c] + cats[k])
        return d * d

    do_sum = 0.0
    de_sum = 0.0
    for c in range(k_len):
        for k in range(c + 1, k_len):
            d2 = delta2(c, k)
            do_sum += o[c][k] * d2
            de_sum += n[c] * n[k] * d2
    do = (2.0 * do_sum) / n_pairable
    de = (2.0 * de_sum) / (n_pairable * (n_pairable - 1))
    if de == 0.0:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Expected disagreement is zero',
            'observedDisagreement': do,
            'expectedDisagreement': de,
            'rawAgreement': raw,
            'categories': cats,
            'marginals': n,
        }
    return {
        **base,
        'kind': 'observed',
        'value': 1.0 - do / de,
        'reason': None,
        'observedDisagreement': do,
        'expectedDisagreement': de,
        'rawAgreement': raw,
        'categories': cats,
        'marginals': n,
    }


_ICC_FORMS = {
    'icc1_1': ('one-way random', 'absolute agreement', 'single rater'),
    'icc1_k': ('one-way random', 'absolute agreement', 'mean of k raters'),
    'icc2_1': ('two-way random', 'absolute agreement', 'single rater'),
    'icc2_k': ('two-way random', 'absolute agreement', 'mean of k raters'),
    'icc3_1': ('two-way mixed', 'consistency', 'single rater'),
    'icc3_k': ('two-way mixed', 'consistency', 'mean of k raters'),
}


def intraclass_correlation(ratings: list[list[float]], form: str = 'icc2_1') -> dict:
    """Compute Shrout & Fleiss / McGraw & Wong ICC for a complete n x k matrix."""
    import math

    if form not in _ICC_FORMS:
        raise ValueError('Unknown ICC form')
    if not isinstance(ratings, list):
        raise TypeError('Ratings must be a list of target rating rows')
    n = len(ratings)
    k = len(ratings[0]) if n else 0
    for row in ratings:
        if not isinstance(row, list):
            raise TypeError('Each target row must be a list of finite numbers')
        if len(row) != k:
            raise ValueError('Rating matrix must be rectangular')
        for item in row:
            if type(item) not in (int, float):
                raise ValueError('Ratings must be finite numbers')
            try:
                finite = math.isfinite(item)
            except OverflowError:
                finite = False
            if not finite:
                raise ValueError('Ratings must be finite numbers')
    design, definition, rater_type = _ICC_FORMS[form]
    base = {
        'form': form,
        'design': design,
        'definition': definition,
        'type': rater_type,
        'targetCount': n,
        'raterCount': k,
        'unit': 'target',
    }
    if n < 2 or k < 2:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'At least two targets and two raters are required',
            'msb': None,
            'msw': None,
            'msj': None,
            'mse': None,
        }
    origin = float(ratings[0][0])
    centered = [[float(v) - origin for v in row] for row in ratings]
    if any(not math.isfinite(x) for row in centered for x in row):
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Ratings exceed finite arithmetic range',
            'msb': None,
            'msw': None,
            'msj': None,
            'mse': None,
        }
    row_means = [sum(row) / k for row in centered]
    col_means = [sum(centered[i][j] for i in range(n)) / n for j in range(k)]
    grand_mean = sum(row_means) / n
    ssb = k * sum((m - grand_mean) ** 2 for m in row_means)
    ssw = sum((centered[i][j] - row_means[i]) ** 2 for i in range(n) for j in range(k))
    ssj = n * sum((m - grand_mean) ** 2 for m in col_means)
    sse = max(0.0, ssw - ssj)
    msb = ssb / (n - 1)
    msw = ssw / (n * (k - 1))
    msj = ssj / (k - 1)
    mse = sse / ((n - 1) * (k - 1))
    if not all(math.isfinite(v) for v in (msb, msw, msj, mse)):
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Mean squares exceed finite numeric range',
            'msb': None,
            'msw': None,
            'msj': None,
            'mse': None,
        }
    if form == 'icc1_1':
        num, den = msb - msw, msb + (k - 1) * msw
    elif form == 'icc1_k':
        num, den = msb - msw, msb
    elif form == 'icc2_1':
        num, den = msb - mse, msb + (k - 1) * mse + (k / n) * (msj - mse)
    elif form == 'icc2_k':
        num, den = msb - mse, msb + (msj - mse) / n
    elif form == 'icc3_1':
        num, den = msb - mse, msb + (k - 1) * mse
    else:
        num, den = msb - mse, msb
    if den == 0.0 or not math.isfinite(num / den):
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Zero variance denominator',
            'msb': msb,
            'msw': msw,
            'msj': msj,
            'mse': mse,
        }
    return {
        **base,
        'kind': 'observed',
        'value': num / den,
        'reason': None,
        'msb': msb,
        'msw': msw,
        'msj': msj,
        'mse': mse,
    }
