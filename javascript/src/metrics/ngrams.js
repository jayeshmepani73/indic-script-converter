/** Distinct-n and repeat rate over supplied string units. */
export function ngramStatistics(units, n) {
    if (!Array.isArray(units) || Array.from(units).some((unit) => typeof unit !== 'string')) {
        throw new TypeError('Expected an array of strings');
    }
    if (!Number.isSafeInteger(n) || n <= 0) {
        throw new RangeError('n must be a positive safe integer');
    }
    const total = Math.max(0, units.length - n + 1);
    const seen = new Set();
    for (let i = 0; i < total; i += 1) {
        seen.add(JSON.stringify(units.slice(i, i + n)));
    }
    const unique = seen.size;
    return {
        n,
        unit: 'caller-supplied string',
        total,
        unique,
        kind: total ? 'observed' : 'unavailable',
        reason: total ? null : 'No n-grams available',
        distinctN: total ? unique / total : null,
        repeatRate: total ? 1 - unique / total : null,
    };
}
export const ngram_statistics = ngramStatistics;

/** Novelty of generated n-grams compared with an explicit reference. */
export function ngramNovelty(generated, reference, n) {
    if (
        !Array.isArray(generated) ||
        !Array.isArray(reference) ||
        [...generated, ...reference].some((unit) => typeof unit !== 'string')
    ) {
        throw new TypeError('Expected two arrays of strings');
    }
    if (!Number.isSafeInteger(n) || n <= 0) {
        throw new RangeError('n must be a positive safe integer');
    }
    const total = Math.max(0, generated.length - n + 1);
    const referenceTotal = Math.max(0, reference.length - n + 1);
    const reason = !total
        ? 'No generated n-grams available'
        : !referenceTotal
          ? 'No reference n-grams available'
          : null;
    let novelCount = null;
    if (reason === null) {
        const seen = new Set();
        for (let i = 0; i < referenceTotal; i += 1) {
            seen.add(JSON.stringify(reference.slice(i, i + n)));
        }
        novelCount = 0;
        for (let i = 0; i < total; i += 1) {
            if (!seen.has(JSON.stringify(generated.slice(i, i + n)))) novelCount += 1;
        }
    }
    return {
        n,
        unit: 'caller-supplied string',
        kind: reason === null ? 'observed' : 'unavailable',
        reason,
        numerator: novelCount,
        denominator: total,
        referenceNgramCount: referenceTotal,
        value: novelCount === null ? null : novelCount / total,
    };
}
export const ngram_novelty = ngramNovelty;

/** Single-reference clipped n-gram recall over supplied units. */
export function rougeN(candidate, reference, n) {
    if (
        !Array.isArray(candidate) ||
        !Array.isArray(reference) ||
        [...candidate, ...reference].some((x) => typeof x !== 'string')
    ) {
        throw new TypeError('Expected two arrays of strings');
    }
    if (!Number.isSafeInteger(n) || n <= 0) {
        throw new RangeError('n must be a positive safe integer');
    }
    const candidateCount = Math.max(0, candidate.length - n + 1);
    const referenceCount = Math.max(0, reference.length - n + 1);
    const counts = (units, total) => {
        const map = new Map();
        for (let i = 0; i < total; i += 1) {
            const key = JSON.stringify(units.slice(i, i + n));
            map.set(key, (map.get(key) ?? 0) + 1);
        }
        return map;
    };
    const c = counts(candidate, candidateCount),
        ref = counts(reference, referenceCount);
    let overlap = 0;
    for (const [key, count] of ref) overlap += Math.min(count, c.get(key) ?? 0);
    return {
        kind: referenceCount ? 'observed' : 'unavailable',
        value: referenceCount ? overlap / referenceCount : null,
        reason: referenceCount ? null : 'No reference n-grams available',
        n,
        unit: 'caller-supplied string',
        numerator: overlap,
        denominator: referenceCount,
        candidateNgramCount: candidateCount,
    };
}
export const rouge_n = rougeN;

/** Single-reference clipped n-gram precision, recall and F1. */
export function rougeNScores(candidate, reference, n) {
    const base = rougeN(candidate, reference, n);
    const overlap = base.numerator,
        candidateCount = base.candidateNgramCount,
        referenceCount = base.denominator;
    const measure = (numerator, denominator, reason) => ({
        kind: denominator ? 'observed' : 'unavailable',
        value: denominator ? numerator / denominator : null,
        reason: denominator ? null : reason,
        numerator,
        denominator,
    });
    const precision = measure(overlap, candidateCount, 'No candidate n-grams available');
    const recall = measure(overlap, referenceCount, 'No reference n-grams available');
    const f1 = measure(2 * overlap, candidateCount + referenceCount, 'No n-grams available');
    if (!candidateCount || !referenceCount) {
        f1.kind = 'unavailable';
        f1.value = null;
        f1.reason = 'Precision or recall is unavailable';
    }
    return {
        n,
        unit: 'caller-supplied string',
        overlapCount: overlap,
        candidateNgramCount: candidateCount,
        referenceNgramCount: referenceCount,
        precision,
        recall,
        f1,
    };
}
export const rouge_n_scores = rougeNScores;

/** Best pairwise ROUGE-N recall; every reference must be evaluable. */
export function rougeNBestReference(candidate, references, n) {
    rougeN(candidate, [], n);
    if (!Array.isArray(references) || Array.from(references).some((x) => !Array.isArray(x))) {
        throw new TypeError('Expected an array of reference arrays');
    }
    const scores = references.map((ref) => rougeN(candidate, ref, n));
    const evaluated = scores.filter((score) => score.kind === 'observed').length;
    const reason = !scores.length
        ? 'No references supplied'
        : evaluated < scores.length
          ? 'Reference n-grams unavailable'
          : null;
    let value = null,
        indices = null;
    if (reason === null) {
        value = scores[0].value;
        for (const score of scores) {
            if (score.value > value) value = score.value;
        }
        indices = scores.flatMap((score, i) => (score.value === value ? [i] : []));
    }
    return {
        kind: reason === null ? 'observed' : 'unavailable',
        value,
        reason,
        n,
        unit: 'caller-supplied string',
        policy: 'maximum-pairwise-recall',
        referenceCount: scores.length,
        evaluatedReferenceCount: evaluated,
        bestReferenceIndices: indices,
        pairwise: scores,
    };
}
export const rouge_n_best_reference = rougeNBestReference;

/** Pooled-reference ROUGE-N recall over fully evaluable references. */
export function rougeNPooledRecall(candidate, references, n) {
    const base = rougeNBestReference(candidate, references, n);
    let numerator = 0,
        denominator = 0;
    for (const score of base.pairwise) {
        numerator += score.numerator;
        denominator += score.denominator;
    }
    return {
        kind: base.kind,
        value: base.kind === 'observed' ? numerator / denominator : null,
        reason: base.reason,
        n,
        unit: 'caller-supplied string',
        policy: 'pooled-reference-recall',
        numerator,
        denominator,
        referenceCount: base.referenceCount,
        evaluatedReferenceCount: base.evaluatedReferenceCount,
        pairwise: base.pairwise,
    };
}
export const rouge_n_pooled_recall = rougeNPooledRecall;

/** Mean of leave-one-reference-out best pairwise ROUGE-N recalls. */
export function rougeNJackknifeRecall(candidate, references, n) {
    const base = rougeNBestReference(candidate, references, n);
    const scores = base.pairwise;
    const reason = base.reason ?? (scores.length < 2 ? 'At least two references required' : null);
    let leaveOneOut = null,
        value = null;
    if (reason === null) {
        let first = -1,
            second = -1,
            bestIndex = -1;
        for (let i = 0; i < scores.length; i += 1) {
            const x = scores[i].value;
            if (x >= first) {
                second = first;
                first = x;
                bestIndex = i;
            } else if (x > second) {
                second = x;
            }
        }
        leaveOneOut = scores.map((_, i) => (i === bestIndex ? second : first));
        let total = 0;
        for (const x of leaveOneOut) total += x;
        value = total / scores.length;
    }
    return {
        kind: reason === null ? 'observed' : 'unavailable',
        value,
        reason,
        n,
        unit: 'caller-supplied string',
        policy: 'jackknife-mean-best-pairwise-recall',
        referenceCount: base.referenceCount,
        evaluatedReferenceCount: base.evaluatedReferenceCount,
        leaveOneOutScores: leaveOneOut,
        pairwise: scores,
    };
}
export const rouge_n_jackknife_recall = rougeNJackknifeRecall;

/** Corpus BLEU over caller-tokenized segments and multiple references with optional smoothing. */
export function corpusBleu(
    candidates,
    references,
    maxOrder = 4,
    smoothing = 'none',
    smoothingEpsilon = 0.1,
) {
    if (!Number.isSafeInteger(maxOrder) || maxOrder <= 0) {
        throw new RangeError('maxOrder must be a positive safe integer');
    }
    if (
        typeof smoothing !== 'string' ||
        !['none', 'floor', 'add-one', 'exponential'].includes(smoothing)
    ) {
        throw new RangeError("smoothing must be one of 'none', 'floor', 'add-one', 'exponential'");
    }
    if (
        typeof smoothingEpsilon !== 'number' ||
        !Number.isFinite(smoothingEpsilon) ||
        smoothingEpsilon <= 0 ||
        smoothingEpsilon > 1
    ) {
        throw new RangeError('smoothingEpsilon must be a finite number in (0, 1]');
    }
    if (
        !Array.isArray(candidates) ||
        !Array.isArray(references) ||
        candidates.length !== references.length
    ) {
        throw new TypeError('Candidates and references must be equally sized arrays');
    }
    let c = 0,
        r = 0,
        longest = 0;
    for (let i = 0; i < candidates.length; i++) {
        const candidate = candidates[i],
            refs = references[i];
        if (!Array.isArray(candidate) || Array.from(candidate).some((x) => typeof x !== 'string')) {
            throw new TypeError('Expected candidate arrays of strings');
        }
        if (!Array.isArray(refs) || refs.length === 0) {
            throw new TypeError('Each candidate requires at least one reference');
        }
        if (
            Array.from(refs).some(
                (ref) => !Array.isArray(ref) || Array.from(ref).some((x) => typeof x !== 'string'),
            )
        ) {
            throw new TypeError('Expected reference arrays of strings');
        }
        c += candidate.length;
        longest = Math.max(longest, candidate.length);
        const lengths = refs
            .map((ref) => ref.length)
            .sort(
                (a, b) => Math.abs(a - candidate.length) - Math.abs(b - candidate.length) || a - b,
            );
        r += lengths[0];
    }
    const base = {
        maxOrder,
        candidateLength: c,
        referenceLength: r,
        unit: 'caller-supplied string',
        smoothing,
    };
    if (smoothing === 'floor') {
        base.smoothingEpsilon = smoothingEpsilon;
    }
    if (!c || maxOrder > longest) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'No candidate n-grams for at least one order',
            orders: null,
            brevityPenalty: null,
        };
    }
    const counts = (tokens, n) => {
        const map = new Map();
        for (let i = 0; i + n <= tokens.length; i++) {
            const key = JSON.stringify(tokens.slice(i, i + n));
            map.set(key, (map.get(key) ?? 0) + 1);
        }
        return map;
    };
    const orders = [];
    let invcnt = 1;
    let zeroPrecision = false;
    for (let n = 1; n <= maxOrder; n++) {
        let numerator = 0,
            denominator = 0;
        candidates.forEach((candidate, i) => {
            const cand = counts(candidate, n),
                maxima = new Map();
            for (const ref of references[i]) {
                for (const [key, count] of counts(ref, n)) {
                    maxima.set(key, Math.max(maxima.get(key) ?? 0, count));
                }
            }
            for (const [key, count] of cand) numerator += Math.min(count, maxima.get(key) ?? 0);
            denominator += Math.max(0, candidate.length - n + 1);
        });
        let precision;
        if (smoothing === 'none') {
            precision = numerator / denominator;
            if (numerator === 0) zeroPrecision = true;
        } else if (smoothing === 'floor') {
            precision = numerator === 0 ? smoothingEpsilon / denominator : numerator / denominator;
        } else if (smoothing === 'add-one') {
            if (n >= 2) {
                precision = (numerator + 1) / (denominator + 1);
            } else {
                precision = numerator / denominator;
                if (numerator === 0) zeroPrecision = true;
            }
        } else if (numerator === 0) {
            invcnt *= 2;
            precision = 1 / (invcnt * denominator);
        } else {
            precision = numerator / denominator;
        }
        orders.push({ n, numerator, denominator, precision });
    }
    const brevityPenalty = Math.exp(Math.min(0, 1 - r / c));
    const value = zeroPrecision
        ? 0
        : brevityPenalty *
          Math.exp(orders.reduce((a, x) => a + Math.log(x.precision), 0) / maxOrder);
    return { ...base, kind: 'observed', value, reason: null, orders, brevityPenalty };
}
export const corpus_bleu = corpusBleu;

/** Single-reference chrF for caller-supplied character units with optional smoothing. */
export function chrf(
    candidate,
    reference,
    maxOrder = 6,
    beta = 2,
    smoothing = 'none',
    smoothingEpsilon = 0.1,
) {
    if (!Number.isSafeInteger(maxOrder) || maxOrder <= 0) {
        throw new RangeError('maxOrder must be a positive safe integer');
    }
    if (typeof beta !== 'number' || !Number.isFinite(beta) || beta <= 0) {
        throw new RangeError('beta must be a positive finite number');
    }
    if (
        typeof smoothing !== 'string' ||
        !['none', 'floor', 'add-one', 'laplace'].includes(smoothing)
    ) {
        throw new RangeError("smoothing must be one of 'none', 'floor', 'add-one', 'laplace'");
    }
    if (
        typeof smoothingEpsilon !== 'number' ||
        !Number.isFinite(smoothingEpsilon) ||
        smoothingEpsilon <= 0 ||
        smoothingEpsilon > 1
    ) {
        throw new RangeError('smoothingEpsilon must be a finite number in (0, 1]');
    }
    rougeN(candidate, reference, 1);
    const base = {
        maxOrder,
        beta,
        unit: 'caller-supplied character unit',
        whitespace: 'as supplied',
        smoothing,
    };
    if (smoothing === 'floor') {
        base.smoothingEpsilon = smoothingEpsilon;
    }
    if (maxOrder > Math.min(candidate.length, reference.length)) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'An n-gram order is unavailable',
            orders: null,
            meanPrecision: null,
            meanRecall: null,
        };
    }
    const orders = [];
    for (let n = 1; n <= maxOrder; n++) {
        const score = rougeN(candidate, reference, n);
        const overlap = score.numerator,
            ct = score.candidateNgramCount,
            rt = score.denominator;
        let precision, recall;
        if (smoothing === 'floor' && overlap === 0) {
            precision = smoothingEpsilon / ct;
            recall = smoothingEpsilon / rt;
        } else if ((smoothing === 'add-one' && n >= 2) || smoothing === 'laplace') {
            precision = (overlap + 1) / (ct + 1);
            recall = (overlap + 1) / (rt + 1);
        } else {
            precision = overlap / ct;
            recall = overlap / rt;
        }
        orders.push({
            n,
            overlap,
            candidateCount: ct,
            referenceCount: rt,
            precision,
            recall,
        });
    }
    const p = orders.reduce((sum, x) => sum + x.precision, 0) / maxOrder;
    const r = orders.reduce((sum, x) => sum + x.recall, 0) / maxOrder;
    const inv = beta > 1 ? 1 / beta : beta,
        square = inv * inv;
    const weight = beta > 1 ? 1 / (1 + square) : square / (1 + square);
    const value = p && r ? (p * r) / (weight * p + (1 - weight) * r) : 0;
    return {
        ...base,
        kind: 'observed',
        value,
        reason: null,
        orders,
        meanPrecision: p,
        meanRecall: r,
    };
}

/** Mean leave-one-out segment BLEU on supplied token sequences. */
export function selfBleu(segments, maxOrder = 4, smoothing = 'none', smoothingEpsilon = 0.1) {
    corpusBleu([], [], maxOrder, smoothing, smoothingEpsilon);
    if (
        !Array.isArray(segments) ||
        Array.from(segments).some(
            (s) => !Array.isArray(s) || Array.from(s).some((x) => typeof x !== 'string'),
        )
    ) {
        throw new TypeError('Expected an array of token arrays');
    }
    const base = {
        maxOrder,
        unit: 'caller-supplied string',
        smoothing,
        segmentCount: segments.length,
        referencePolicy: 'leave-one-out',
    };
    if (smoothing === 'floor') {
        base.smoothingEpsilon = smoothingEpsilon;
    }
    if (segments.length < 2) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'At least two segments required',
            scores: [],
            evaluatedCount: 0,
        };
    }
    const scores = segments.map((s, i) =>
        corpusBleu(
            [s],
            [[...segments.slice(0, i), ...segments.slice(i + 1)]],
            maxOrder,
            smoothing,
            smoothingEpsilon,
        ),
    );
    const evaluatedCount = scores.filter((x) => x.kind === 'observed').length;
    const value =
        evaluatedCount === scores.length
            ? scores.reduce((sum, x) => sum + x.value, 0) / scores.length
            : null;
    return {
        ...base,
        kind: value === null ? 'unavailable' : 'observed',
        value,
        reason: value === null ? 'At least one segment score is unavailable' : null,
        scores,
        evaluatedCount,
    };
}
export const self_bleu = selfBleu;

function fBetaFromPr(precision, recall, beta) {
    if (precision <= 0 || recall <= 0) return 0;
    const inv = beta > 1 ? 1 / beta : beta;
    const square = inv * inv;
    const weight = beta > 1 ? 1 / (1 + square) : square / (1 + square);
    return (precision * recall) / (weight * precision + (1 - weight) * recall);
}

/** Single-reference LCS-based ROUGE-L precision, recall, and F-beta (Lin 2004). */
export function rougeL(candidate, reference, beta = 1) {
    if (
        !Array.isArray(candidate) ||
        !Array.isArray(reference) ||
        Array.from(candidate).some((x) => typeof x !== 'string') ||
        Array.from(reference).some((x) => typeof x !== 'string')
    ) {
        throw new TypeError('Expected two arrays of strings');
    }
    if (typeof beta !== 'number' || !Number.isFinite(beta) || beta <= 0) {
        throw new RangeError('beta must be a positive finite number');
    }
    const c = candidate.length;
    const r = reference.length;
    const base = {
        beta,
        candidateLength: c,
        referenceLength: r,
        unit: 'caller-supplied string',
        formulaVersion: '1.0',
    };
    if (r === 0 || c === 0) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: r === 0 ? 'No reference tokens available' : 'No candidate tokens available',
            lcsLength: 0,
            precision: null,
            recall: null,
            fBeta: null,
        };
    }
    const a = c >= r ? candidate : reference;
    const b = c >= r ? reference : candidate;
    const dp = Array(b.length + 1).fill(0);
    for (let i = 0; i < a.length; i += 1) {
        let prev = 0;
        const tokA = a[i];
        for (let j = 1; j <= b.length; j += 1) {
            const temp = dp[j];
            if (tokA === b[j - 1]) {
                dp[j] = prev + 1;
            } else if (dp[j - 1] > dp[j]) {
                dp[j] = dp[j - 1];
            }
            prev = temp;
        }
    }
    const lcs = dp[b.length];
    const precision = lcs / c;
    const recall = lcs / r;
    const fBeta = lcs ? fBetaFromPr(precision, recall, beta) : 0;
    return {
        ...base,
        kind: 'observed',
        value: fBeta,
        reason: null,
        lcsLength: lcs,
        precision,
        recall,
        fBeta,
    };
}
export const rouge_l = rougeL;

/** Best pairwise ROUGE-L F-beta; requires candidate and every reference to be evaluable. */
export function rougeLBestReference(candidate, references, beta = 1) {
    rougeL(candidate, [], beta);
    if (!Array.isArray(references)) {
        throw new TypeError('Expected an array of reference arrays');
    }
    const scores = references.map((ref) => rougeL(candidate, ref, beta));
    const evaluated = scores.filter((s) => s.kind === 'observed').length;
    let reason = null;
    if (!scores.length) reason = 'No references supplied';
    else if (evaluated < scores.length) reason = 'Pairwise ROUGE-L unavailable';
    const value = reason === null ? Math.max(...scores.map((s) => s.value)) : null;
    const indices =
        reason === null ? scores.flatMap((s, i) => (s.value === value ? [i] : [])) : null;
    return {
        kind: reason === null ? 'observed' : 'unavailable',
        value,
        reason,
        beta,
        unit: 'caller-supplied string',
        policy: 'maximum-pairwise-f-beta',
        formulaVersion: '1.0',
        referenceCount: scores.length,
        evaluatedReferenceCount: evaluated,
        bestReferenceIndices: indices,
        pairwise: scores,
    };
}
export const rouge_l_best_reference = rougeLBestReference;

/** Pooled-reference ROUGE-L recall (plus pooled precision and F-beta) across references. */
export function rougeLPooledRecall(candidate, references, beta = 1) {
    const base = rougeLBestReference(candidate, references, beta);
    const scores = base.pairwise;
    const numerator = scores.reduce((a, s) => a + s.lcsLength, 0);
    const denominator = scores.reduce((a, s) => a + s.referenceLength, 0);
    const candTotal = scores.reduce((a, s) => a + s.candidateLength, 0);
    let recall = null;
    let precision = null;
    let fBeta = null;
    if (base.kind === 'observed') {
        recall = numerator / denominator;
        precision = numerator / candTotal;
        fBeta = numerator ? fBetaFromPr(precision, recall, beta) : 0;
    }
    return {
        kind: base.kind,
        value: recall,
        reason: base.reason,
        beta: base.beta,
        unit: 'caller-supplied string',
        policy: 'pooled-reference-recall',
        formulaVersion: '1.0',
        numerator,
        denominator,
        pooledPrecision: precision,
        pooledFBeta: fBeta,
        referenceCount: base.referenceCount,
        evaluatedReferenceCount: base.evaluatedReferenceCount,
        pairwise: scores,
    };
}
export const rouge_l_pooled_recall = rougeLPooledRecall;

/** Mean of leave-one-reference-out best pairwise ROUGE-L F-beta (and recall). */
export function rougeLJackknife(candidate, references, beta = 1) {
    const base = rougeLBestReference(candidate, references, beta);
    const scores = base.pairwise;
    let reason = base.reason;
    if (reason === null && scores.length < 2) {
        reason = 'At least two references required';
    }
    let leaveOneOut = null;
    let leaveOneOutRecall = null;
    let value = null;
    let recallValue = null;
    if (reason === null) {
        const loo = (vals) => {
            let first = -1,
                second = -1,
                bestIdx = -1;
            for (let i = 0; i < vals.length; i += 1) {
                const x = vals[i];
                if (x >= first) {
                    second = first;
                    first = x;
                    bestIdx = i;
                } else if (x > second) {
                    second = x;
                }
            }
            const out = vals.map((_, i) => (i === bestIdx ? second : first));
            const total = out.reduce((a, b) => a + b, 0);
            return [out, total / vals.length];
        };
        [leaveOneOut, value] = loo(scores.map((s) => s.value));
        [leaveOneOutRecall, recallValue] = loo(scores.map((s) => s.recall));
    }
    return {
        kind: reason === null ? 'observed' : 'unavailable',
        value,
        recallValue,
        reason,
        beta: base.beta,
        unit: 'caller-supplied string',
        policy: 'jackknife-mean-best-pairwise-f-beta',
        formulaVersion: '1.0',
        referenceCount: base.referenceCount,
        evaluatedReferenceCount: base.evaluatedReferenceCount,
        leaveOneOutScores: leaveOneOut,
        leaveOneOutRecallScores: leaveOneOutRecall,
        pairwise: scores,
    };
}
export const rouge_l_jackknife = rougeLJackknife;
