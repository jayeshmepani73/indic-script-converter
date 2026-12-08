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

/** Adapt a legacy or structured measure result into a validated evidence envelope. */
export function toAnalysisEvidence(
    result,
    {
        unit = null,
        profile = null,
        formulaVersion = null,
        formula_version = formulaVersion,
        provenance = null,
    } = {},
) {
    if (result === null || typeof result !== 'object' || Array.isArray(result)) {
        throw new TypeError('result must be a plain object');
    }
    let kind = result.kind ?? result.status ?? null;
    let primarySub = null;
    if (kind === null) {
        for (const subKey of ['f1', 'accuracy', 'hrs', 'rh1', 'awl']) {
            const sub = result[subKey];
            if (
                sub !== null &&
                typeof sub === 'object' &&
                !Array.isArray(sub) &&
                (sub.kind !== undefined || sub.status !== undefined)
            ) {
                primarySub = sub;
                kind = sub.kind ?? sub.status ?? null;
                break;
            }
        }
    }
    if (typeof kind !== 'string') {
        throw new RangeError('result must declare a four-way kind or status');
    }
    let value = null;
    if (kind === 'observed') {
        for (const key of [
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
        ]) {
            if (result[key] !== null && result[key] !== undefined) {
                value = result[key];
                break;
            }
        }
        if (value === null) {
            for (const subKey of ['hrs', 'f1', 'accuracy', 'rh1', 'awl']) {
                const sub = result[subKey];
                if (
                    sub !== null &&
                    typeof sub === 'object' &&
                    !Array.isArray(sub) &&
                    sub.value !== null &&
                    sub.value !== undefined
                ) {
                    if (primarySub === null) primarySub = sub;
                    value = sub.value;
                    break;
                }
            }
        }
        if (value === null) {
            throw new RangeError('Observed result must carry a non-null value, count, or score');
        }
    }
    const reason = kind === 'observed' ? null : (result.reason ?? primarySub?.reason ?? null);
    const resolvedUnit = unit !== null ? unit : (result.unit ?? primarySub?.unit ?? null);

    const hasVal = (v) => v !== null && v !== undefined;
    let num = result.numerator ?? null;
    let den = result.denominator ?? null;
    if (num === null && den === null && primarySub !== null) {
        if (hasVal(primarySub.numerator) && hasVal(primarySub.denominator)) {
            num = primarySub.numerator;
            den = primarySub.denominator;
        }
    }
    if (num === null && den === null) {
        if (hasVal(result.passed) && hasVal(result.tested)) {
            num = result.passed;
            den = result.tested;
        } else if (hasVal(result.matchedCount) && hasVal(result.evaluatedItems)) {
            num = result.matchedCount;
            den = result.evaluatedItems;
        } else if (hasVal(result.unique) && hasVal(result.total)) {
            num = result.unique;
            den = result.total;
        } else if (hasVal(result.uniqueCount) && hasVal(result.tokenCount)) {
            num = result.uniqueCount;
            den = result.tokenCount;
        } else if (hasVal(result.typeCount) && hasVal(result.tokenCount)) {
            num = result.typeCount;
            den = result.tokenCount;
        }
    }

    let cov = result.coverage ?? null;
    if (
        cov === null &&
        hasVal(result.evaluatedItems) &&
        typeof result.totalItems === 'number' &&
        result.totalItems > 0
    ) {
        cov = result.evaluatedItems / result.totalItems;
    }

    const resolvedProfile =
        profile !== null ? profile : (result.profile ?? result.language ?? null);
    const resolvedFormula =
        formula_version !== null ? formula_version : (result.formulaVersion ?? null);
    const resolvedProvenance = provenance !== null ? provenance : (result.provenance ?? null);

    return buildAnalysisEvidence({
        kind,
        value,
        reason,
        unit: resolvedUnit,
        numerator: num,
        denominator: den,
        coverage: cov,
        profile: resolvedProfile,
        formulaVersion: resolvedFormula,
        provenance: resolvedProvenance,
    });
}
export const to_analysis_evidence = toAnalysisEvidence;
