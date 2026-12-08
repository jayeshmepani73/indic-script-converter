/** Fraction of caller-supplied tested constraints that passed. */
export function constraintSatisfaction(passed, tested) {
    if (
        !Number.isSafeInteger(passed) ||
        !Number.isSafeInteger(tested) ||
        passed < 0 ||
        tested < 0 ||
        passed > tested
    ) {
        throw new RangeError('Counts must be safe nonnegative integers with passed <= tested');
    }
    return {
        kind: tested ? 'observed' : 'unavailable',
        value: tested ? passed / tested : null,
        reason: tested ? null : 'No constraints tested',
        numerator: passed,
        denominator: tested,
        violations: tested - passed,
        unit: 'constraint',
    };
}
export const constraint_satisfaction = constraintSatisfaction;

/** Information in bits from caller-supplied equiprobable arrangement counts. */
export function constraintInformation(valid, total) {
    if (![valid, total].every((n) => Number.isSafeInteger(n) && n >= 0) || valid > total) {
        throw new RangeError('Counts must be safe nonnegative integers with valid <= total');
    }
    let value = null;
    if (valid) {
        const x = (total - valid) / valid;
        let result = 0;
        if (x <= 0.001) {
            let term = x;
            for (let k = 1; k <= 12; k++) {
                result += k % 2 ? term / k : -term / k;
                term *= x;
            }
        } else {
            result = Math.log(1 + x);
        }
        value = result / Math.LN2;
    }
    return {
        kind: value === null ? 'unavailable' : 'observed',
        value,
        reason: valid ? null : total ? 'No valid arrangements' : 'No arrangements supplied',
        feasibility: !total ? 'unavailable' : !valid ? 'infeasible' : 'feasible',
        validCount: valid,
        totalCount: total,
        unit: 'bits',
    };
}
export const constraint_information = constraintInformation;

/** Enumerate/count valid boundary segmentations and compute constraint information. */
export function evaluateBoundaryArrangements(
    units,
    {
        minSegmentLength = 1,
        min_segment_length = minSegmentLength,
        maxSegmentLength = null,
        max_segment_length = maxSegmentLength,
        requiredBoundaries = null,
        required_boundaries = requiredBoundaries,
        forbiddenBoundaries = null,
        forbidden_boundaries = forbiddenBoundaries,
        allowedSegments = null,
        allowed_segments = allowedSegments,
        includeArrangements = false,
        include_arrangements = includeArrangements,
    } = {},
) {
    if (!Array.isArray(units) || Array.from(units).some((u) => typeof u !== 'string')) {
        throw new TypeError('units must be an array of strings');
    }
    if (!Number.isSafeInteger(min_segment_length) || min_segment_length < 1) {
        throw new RangeError('minSegmentLength must be a positive safe integer');
    }
    if (
        max_segment_length !== null &&
        (!Number.isSafeInteger(max_segment_length) || max_segment_length < min_segment_length)
    ) {
        throw new RangeError('maxSegmentLength must be >= minSegmentLength or null');
    }
    if (typeof include_arrangements !== 'boolean') {
        throw new TypeError('includeArrangements must be a boolean');
    }

    const n = units.length;
    if (n === 0) {
        return {
            kind: 'unavailable',
            value: null,
            reason: 'No units supplied',
            feasibility: 'unavailable',
            validCount: 0,
            totalCount: 0,
            unit: 'bits',
            unitCount: 0,
            boundarySlotCount: 0,
            permittedBoundaries: [],
            validArrangements: null,
        };
    }
    const slots = n - 1;
    if (slots > 52) {
        throw new RangeError('Boundary slot count exceeds safe integer arrangement limit (52)');
    }

    const reqSet = new Set();
    if (required_boundaries !== null) {
        if (!Array.isArray(required_boundaries)) {
            throw new TypeError('requiredBoundaries must be an array of integers or null');
        }
        for (const b of required_boundaries) {
            if (!Number.isSafeInteger(b) || b < 1 || b > slots) {
                throw new RangeError('Boundary index out of range [1, units.length - 1]');
            }
            reqSet.add(b);
        }
    }

    const forbSet = new Set();
    if (forbidden_boundaries !== null) {
        if (!Array.isArray(forbidden_boundaries)) {
            throw new TypeError('forbiddenBoundaries must be an array of integers or null');
        }
        for (const b of forbidden_boundaries) {
            if (!Number.isSafeInteger(b) || b < 1 || b > slots) {
                throw new RangeError('Boundary index out of range [1, units.length - 1]');
            }
            forbSet.add(b);
        }
    }

    let allowedSet = null;
    if (allowed_segments !== null) {
        if (!Array.isArray(allowed_segments)) {
            throw new TypeError('allowedSegments must be an array of string arrays or null');
        }
        allowedSet = new Set();
        for (const seg of allowed_segments) {
            if (
                !Array.isArray(seg) ||
                seg.length === 0 ||
                Array.from(seg).some((u) => typeof u !== 'string')
            ) {
                throw new RangeError('Each allowed segment must be a nonempty array of strings');
            }
            allowedSet.add(JSON.stringify(seg));
        }
    }

    const permitted = [];
    for (let b = 1; b < n; b += 1) {
        if (!forbSet.has(b)) permitted.push(b);
    }
    const totalCount = 2 ** slots;
    const dp = Array(n + 1).fill(0);
    dp[0] = 1;
    let conflict = false;
    for (const b of reqSet) {
        if (forbSet.has(b)) {
            conflict = true;
            break;
        }
    }
    if (!conflict) {
        for (let i = 1; i <= n; i += 1) {
            if (i < n && forbSet.has(i)) continue;
            for (let j = 0; j < i; j += 1) {
                if (dp[j] === 0) continue;
                const segLen = i - j;
                if (segLen < min_segment_length) continue;
                if (max_segment_length !== null && segLen > max_segment_length) continue;
                let hasReqInside = false;
                for (const b of reqSet) {
                    if (b > j && b < i) {
                        hasReqInside = true;
                        break;
                    }
                }
                if (hasReqInside) continue;
                if (allowedSet !== null && !allowedSet.has(JSON.stringify(units.slice(j, i)))) {
                    continue;
                }
                dp[i] += dp[j];
            }
        }
    }

    const validCount = dp[n];
    const info = constraintInformation(validCount, totalCount);
    let arrangements = null;
    if (include_arrangements) {
        if (slots > 16 || validCount > 256) {
            throw new RangeError(
                'includeArrangements requires at most 16 boundary slots and 256 valid arrangements',
            );
        }
        arrangements = [];
        if (validCount > 0) {
            const bt = (pos, current) => {
                if (pos === n) {
                    arrangements.push(current.map((seg) => [...seg]));
                    return;
                }
                for (let end = pos + min_segment_length; end <= n; end += 1) {
                    if (max_segment_length !== null && end - pos > max_segment_length) break;
                    if (end < n && forbSet.has(end)) continue;
                    let hasReqInside = false;
                    for (const b of reqSet) {
                        if (b > pos && b < end) {
                            hasReqInside = true;
                            break;
                        }
                    }
                    if (hasReqInside) continue;
                    const seg = units.slice(pos, end);
                    if (allowedSet !== null && !allowedSet.has(JSON.stringify(seg))) continue;
                    if (end === n || dp[end] > 0) {
                        current.push(seg);
                        bt(end, current);
                        current.pop();
                    }
                }
            };
            bt(0, []);
        }
    }

    return {
        ...info,
        unitCount: n,
        boundarySlotCount: slots,
        permittedBoundaries: permitted,
        validArrangements: arrangements,
    };
}
export const evaluate_boundary_arrangements = evaluateBoundaryArrangements;

/** Compute constraint satisfaction and arrangement information from boolean checks. */
export function evaluateConstraintMatrix(checks) {
    if (!Array.isArray(checks)) {
        throw new TypeError('checks must be an array of boolean arrays');
    }
    if (checks.length === 0) {
        return {
            satisfaction: constraintSatisfaction(0, 0),
            information: constraintInformation(0, 0),
            arrangementCount: 0,
            validArrangementCount: 0,
            constraintCount: 0,
        };
    }
    let width = null;
    let passedChecks = 0;
    let testedChecks = 0;
    let validArrangements = 0;
    for (const row of checks) {
        if (!Array.isArray(row) || Array.from(row).some((x) => typeof x !== 'boolean')) {
            throw new TypeError('Each arrangement check row must be an array of booleans');
        }
        if (width === null) {
            width = row.length;
        } else if (row.length !== width) {
            throw new RangeError('Constraint matrix rows must have equal length');
        }
        if (row.length === 0) {
            throw new RangeError('Each arrangement must evaluate at least one constraint');
        }
        let rowPassed = 0;
        for (const x of row) {
            if (x) rowPassed += 1;
        }
        passedChecks += rowPassed;
        testedChecks += row.length;
        if (rowPassed === row.length) validArrangements += 1;
        if (!Number.isSafeInteger(testedChecks)) {
            throw new RangeError('Checked count exceeds safe integer limit');
        }
    }
    return {
        satisfaction: constraintSatisfaction(passedChecks, testedChecks),
        information: constraintInformation(validArrangements, checks.length),
        arrangementCount: checks.length,
        validArrangementCount: validArrangements,
        constraintCount: width ?? 0,
    };
}
export const evaluate_constraint_matrix = evaluateConstraintMatrix;
