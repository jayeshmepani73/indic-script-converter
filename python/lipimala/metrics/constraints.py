"""Constraint-satisfaction metrics on caller-provided counts."""


def constraint_satisfaction(passed: int, tested: int) -> dict:
    """Return the fraction of tested constraints that passed."""
    if (
        type(passed) is not int
        or type(tested) is not int
        or passed < 0
        or tested < 0
        or passed > tested
        or tested > 9007199254740991
    ):
        raise ValueError('Counts must be safe nonnegative integers with passed <= tested')
    return {
        'kind': 'observed' if tested else 'unavailable',
        'value': passed / tested if tested else None,
        'reason': None if tested else 'No constraints tested',
        'numerator': passed,
        'denominator': tested,
        'violations': tested - passed,
        'unit': 'constraint',
    }


def constraint_information(valid: int, total: int) -> dict:
    """Return log2(total/valid) for equiprobable arrangements."""
    import math

    if (
        type(valid) is not int
        or type(total) is not int
        or valid < 0
        or total < 0
        or valid > total
        or total > 9007199254740991
    ):
        raise ValueError('Counts must be safe nonnegative integers with valid <= total')
    value = None
    status = 'unavailable' if total == 0 else 'infeasible' if valid == 0 else 'feasible'
    if valid:
        x = (total - valid) / valid
        if x <= 0.001:
            term = x
            result = 0.0
            for k in range(1, 13):
                result += term / k if k % 2 else -term / k
                term *= x
        else:
            result = math.log(1 + x)
        value = result / math.log(2)
    return {
        'kind': 'observed' if value is not None else 'unavailable',
        'value': value,
        'reason': None
        if valid
        else ('No arrangements supplied' if total == 0 else 'No valid arrangements'),
        'feasibility': status,
        'validCount': valid,
        'totalCount': total,
        'unit': 'bits',
    }


def evaluate_boundary_arrangements(
    units: list[str],
    *,
    min_segment_length: int = 1,
    max_segment_length: int | None = None,
    required_boundaries: list[int] | None = None,
    forbidden_boundaries: list[int] | None = None,
    allowed_segments: list[list[str]] | None = None,
    include_arrangements: bool = False,
) -> dict:
    """Enumerate/count valid boundary segmentations and compute constraint information."""
    if not isinstance(units, list) or any(not isinstance(u, str) for u in units):
        raise TypeError('units must be a list of strings')
    if (
        type(min_segment_length) is not int
        or min_segment_length < 1
        or min_segment_length > 9007199254740991
    ):
        raise ValueError('min_segment_length must be a positive safe integer')
    if max_segment_length is not None and (
        type(max_segment_length) is not int
        or max_segment_length < min_segment_length
        or max_segment_length > 9007199254740991
    ):
        raise ValueError('max_segment_length must be >= min_segment_length or null')
    if type(include_arrangements) is not bool:
        raise TypeError('include_arrangements must be a boolean')

    n = len(units)
    if n == 0:
        return {
            'kind': 'unavailable',
            'value': None,
            'reason': 'No units supplied',
            'feasibility': 'unavailable',
            'validCount': 0,
            'totalCount': 0,
            'unit': 'bits',
            'unitCount': 0,
            'boundarySlotCount': 0,
            'permittedBoundaries': [],
            'validArrangements': None,
        }
    slots = n - 1
    if slots > 52:
        raise ValueError('Boundary slot count exceeds safe integer arrangement limit (52)')

    req_set: set[int] = set()
    if required_boundaries is not None:
        if not isinstance(required_boundaries, list):
            raise TypeError('required_boundaries must be a list of integers or null')
        for b in required_boundaries:
            if type(b) is not int or b < 1 or b > slots:
                raise ValueError('Boundary index out of range [1, len(units) - 1]')
            req_set.add(b)

    forb_set: set[int] = set()
    if forbidden_boundaries is not None:
        if not isinstance(forbidden_boundaries, list):
            raise TypeError('forbidden_boundaries must be a list of integers or null')
        for b in forbidden_boundaries:
            if type(b) is not int or b < 1 or b > slots:
                raise ValueError('Boundary index out of range [1, len(units) - 1]')
            forb_set.add(b)

    allowed_set: set[tuple[str, ...]] | None = None
    if allowed_segments is not None:
        if not isinstance(allowed_segments, list):
            raise TypeError('allowed_segments must be a list of string lists or null')
        allowed_set = set()
        for seg in allowed_segments:
            if not isinstance(seg, list) or not seg or any(not isinstance(u, str) for u in seg):
                raise ValueError('Each allowed segment must be a nonempty list of strings')
            allowed_set.add(tuple(seg))

    permitted = [b for b in range(1, n) if b not in forb_set]
    total_count = 1 << slots
    dp = [0] * (n + 1)
    dp[0] = 1
    conflict = bool(req_set & forb_set)
    if not conflict:
        for i in range(1, n + 1):
            if i < n and i in forb_set:
                continue
            for j in range(i):
                if dp[j] == 0:
                    continue
                seg_len = i - j
                if seg_len < min_segment_length:
                    continue
                if max_segment_length is not None and seg_len > max_segment_length:
                    continue
                if any(j < b < i for b in req_set):
                    continue
                if allowed_set is not None and tuple(units[j:i]) not in allowed_set:
                    continue
                dp[i] += dp[j]

    valid_count = dp[n]
    info = constraint_information(valid_count, total_count)
    arrangements: list[list[list[str]]] | None = None
    if include_arrangements:
        if slots > 16 or valid_count > 256:
            raise ValueError(
                'include_arrangements requires at most 16 boundary slots and 256 valid arrangements'
            )
        arrangements = []
        if valid_count > 0:

            def _bt(pos: int, current: list[list[str]]) -> None:
                if pos == n:
                    arrangements.append([seg.copy() for seg in current])
                    return
                for end in range(pos + min_segment_length, n + 1):
                    if max_segment_length is not None and end - pos > max_segment_length:
                        break
                    if end < n and end in forb_set:
                        continue
                    if any(pos < b < end for b in req_set):
                        continue
                    seg = units[pos:end]
                    if allowed_set is not None and tuple(seg) not in allowed_set:
                        continue
                    if end == n or dp[end] > 0:
                        current.append(seg)
                        _bt(end, current)
                        current.pop()

            _bt(0, [])

    return {
        **info,
        'unitCount': n,
        'boundarySlotCount': slots,
        'permittedBoundaries': permitted,
        'validArrangements': arrangements,
    }


def evaluate_constraint_matrix(checks: list[list[bool]]) -> dict:
    """Compute constraint satisfaction and arrangement information from boolean checks."""
    if not isinstance(checks, list):
        raise TypeError('checks must be a list of boolean lists')
    if not checks:
        return {
            'satisfaction': constraint_satisfaction(0, 0),
            'information': constraint_information(0, 0),
            'arrangementCount': 0,
            'validArrangementCount': 0,
            'constraintCount': 0,
        }
    width: int | None = None
    passed_checks = 0
    tested_checks = 0
    valid_arrangements = 0
    for row in checks:
        if not isinstance(row, list) or any(type(x) is not bool for x in row):
            raise TypeError('Each arrangement check row must be a list of booleans')
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError('Constraint matrix rows must have equal length')
        if not row:
            raise ValueError('Each arrangement must evaluate at least one constraint')
        row_passed = sum(1 for x in row if x)
        passed_checks += row_passed
        tested_checks += len(row)
        if row_passed == len(row):
            valid_arrangements += 1
        if tested_checks > 9007199254740991:
            raise ValueError('Checked count exceeds safe integer limit')
    return {
        'satisfaction': constraint_satisfaction(passed_checks, tested_checks),
        'information': constraint_information(valid_arrangements, len(checks)),
        'arrangementCount': len(checks),
        'validArrangementCount': valid_arrangements,
        'constraintCount': width or 0,
    }
