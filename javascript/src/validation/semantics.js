/** Four-way result semantics for analysis values. */
export function observed(value) {
    if (value === null || value === undefined) {
        throw new TypeError('An observed value cannot be null');
    }
    return { kind: 'observed', value, reason: null };
}

export function notApplicable(reason = null) {
    validateReason(reason);
    return { kind: 'N/A', value: null, reason };
}

export function unavailable(reason = null) {
    validateReason(reason);
    return { kind: 'unavailable', value: null, reason };
}

export function uncertain(reason = null) {
    validateReason(reason);
    return { kind: 'uncertain', value: null, reason };
}

export const not_applicable = notApplicable;

function validateReason(reason) {
    if (reason !== null && typeof reason !== 'string') {
        throw new TypeError('A reason must be a string or null');
    }
}

export function buildAnalysisEvidence({
    kind,
    value = null,
    reason = null,
    unit = null,
    numerator = null,
    denominator = null,
    coverage = null,
    profile = null,
    formulaVersion = null,
    formula_version = formulaVersion,
    provenance = null,
}) {
    if (!['observed', 'N/A', 'unavailable', 'uncertain'].includes(kind)) {
        throw new RangeError('Unknown result state kind');
    }
    validateReason(reason);
    if (kind === 'observed') {
        if (value === null || value === undefined) {
            throw new RangeError('An observed result cannot have a null value');
        }
        if (reason !== null) {
            throw new RangeError('An observed result cannot carry an unavailable/uncertain reason');
        }
    } else if (value !== null && value !== undefined) {
        throw new RangeError('Non-observed results must have a null value');
    }
    for (const [label, field] of [
        ['unit', unit],
        ['profile', profile],
        ['formulaVersion', formula_version],
        ['provenance', provenance],
    ]) {
        if (field !== null && typeof field !== 'string') {
            throw new TypeError(`${label} must be a string or null`);
        }
    }
    for (const [label, num] of [
        ['numerator', numerator],
        ['denominator', denominator],
    ]) {
        if (num !== null) {
            if (typeof num !== 'number' || !Number.isFinite(num)) {
                throw new RangeError(`${label} must be a finite number or null`);
            }
        }
    }
    let covOut = null;
    if (coverage !== null) {
        if (
            typeof coverage !== 'number' ||
            !Number.isFinite(coverage) ||
            coverage < 0 ||
            coverage > 1
        ) {
            throw new RangeError('coverage must be in [0, 1]');
        }
        covOut = coverage;
    }
    return {
        kind,
        value: kind === 'observed' ? value : null,
        reason,
        unit,
        numerator,
        denominator,
        coverage: covOut,
        profile,
        formulaVersion: formula_version,
        provenance,
    };
}
export const build_analysis_evidence = buildAnalysisEvidence;
