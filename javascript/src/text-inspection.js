import { GRAPHEME_DATA } from './grapheme-data.js';

let properties;

function property(value, ranges) {
    let low = 0;
    let high = ranges.length;
    while (low < high) {
        const middle = Math.floor((low + high) / 2);
        if (ranges[middle][0] <= value) low = middle + 1;
        else high = middle;
    }
    return low && value <= ranges[low - 1][1] ? ranges[low - 1][2] : null;
}

function graphemeBoundaries(scalars) {
    if (!scalars.length) return [0];
    properties ??= JSON.parse(GRAPHEME_DATA);
    const props = scalars.map((value) => property(value, properties.gcb) ?? 'Other');
    const indic = scalars.map((value) => property(value, properties.incb));
    const pict = scalars.map((value) => Boolean(property(value, properties.ep)));
    const boundaries = [0];
    let regionalRun = props[0] === 'Regional_Indicator' ? 1 : 0;
    for (let i = 1; i < scalars.length; i += 1) {
        const left = props[i - 1];
        const right = props[i];
        let join = false;
        if (left === 'CR' && right === 'LF') {
            join = true;
        } else if (
            ['Control', 'CR', 'LF'].includes(left) ||
            ['Control', 'CR', 'LF'].includes(right)
        ) {
            join = false;
        } else if (left === 'L' && ['L', 'V', 'LV', 'LVT'].includes(right)) {
            join = true;
        } else if (['LV', 'V'].includes(left) && ['V', 'T'].includes(right)) {
            join = true;
        } else if (['LVT', 'T'].includes(left) && right === 'T') {
            join = true;
        } else if (['Extend', 'ZWJ', 'SpacingMark'].includes(right) || left === 'Prepend') {
            join = true;
        } else if (indic[i] === 'Consonant') {
            let j = i - 1;
            while (j >= 0 && indic[j] === 'Extend') j -= 1;
            join = j >= 0 && indic[j] === 'Linker';
        }
        if (!join && pict[i] && left === 'ZWJ') {
            let j = i - 2;
            while (j >= 0 && props[j] === 'Extend') j -= 1;
            join = j >= 0 && pict[j];
        }
        if (!join && left === 'Regional_Indicator' && right === 'Regional_Indicator') {
            join = regionalRun % 2 === 1;
        }
        if (!join) boundaries.push(i);
        regionalRun = right === 'Regional_Indicator' ? regionalRun + 1 : 0;
    }
    boundaries.push(scalars.length);
    return boundaries;
}

/** Return the Unicode scalar values in the original text, in logical order. */
export function inspectUnicodeScalars(text) {
    if (typeof text !== 'string') throw new TypeError('Expected a string');
    const scalars = Array.from(text, (character) => character.codePointAt(0));
    if (scalars.some((value) => value >= 0xd800 && value <= 0xdfff)) {
        return { original: text, scalarStatus: 'unavailable', scalarCount: null, scalars: null };
    }
    return { original: text, scalarStatus: 'observed', scalarCount: scalars.length, scalars };
}

export const inspect_unicode_scalars = inspectUnicodeScalars;

/** Count original Unicode scalar values in first-appearance order. */
export function inspectScalarFrequencies(text) {
    const { scalars } = inspectUnicodeScalars(text);
    if (scalars === null) {
        return { original: text, status: 'unavailable', scalarCount: null, frequencies: null };
    }
    const counts = new Map();
    for (const scalar of scalars) counts.set(scalar, (counts.get(scalar) ?? 0) + 1);
    return {
        original: text,
        status: 'observed',
        scalarCount: scalars.length,
        frequencies: Array.from(counts, ([scalar, count]) => ({ scalar, count })),
    };
}
export const inspect_scalar_frequencies = inspectScalarFrequencies;

/** Count fields separated by U+000A; preserve the final empty field. */
export function inspectLfLines(text) {
    const { scalars } = inspectUnicodeScalars(text);
    if (scalars === null) {
        return {
            original: text,
            status: 'unavailable',
            lineCount: null,
            lfCount: null,
            separator: 'U+000A',
        };
    }
    let lfCount = 0;
    for (const scalar of scalars) if (scalar === 10) lfCount += 1;
    return {
        original: text,
        status: 'observed',
        lineCount: lfCount + 1,
        lfCount,
        separator: 'U+000A',
    };
}
export const inspect_lf_lines = inspectLfLines;

/** Inspect Unicode 18.0 extended grapheme clusters in the original text. */
export function inspectGraphemes(text) {
    const { scalars } = inspectUnicodeScalars(text);
    if (scalars === null) {
        return {
            original: text,
            status: 'unavailable',
            count: null,
            boundaries: null,
            clusters: null,
        };
    }
    const boundaries = graphemeBoundaries(scalars);
    const chars = Array.from(text);
    const clusters = boundaries
        .slice(1)
        .map((end, index) => chars.slice(boundaries[index], end).join(''));
    return { original: text, status: 'observed', count: clusters.length, boundaries, clusters };
}

export const inspect_graphemes = inspectGraphemes;

/** Count original extended grapheme clusters in first-appearance order. */
export function inspectGraphemeFrequencies(text) {
    const { clusters } = inspectGraphemes(text);
    if (clusters === null) {
        return { original: text, status: 'unavailable', graphemeCount: null, frequencies: null };
    }
    const counts = new Map();
    for (const cluster of clusters) counts.set(cluster, (counts.get(cluster) ?? 0) + 1);
    return {
        original: text,
        status: 'observed',
        graphemeCount: clusters.length,
        frequencies: Array.from(counts, ([grapheme, count]) => ({ grapheme, count })),
    };
}
export const inspect_grapheme_frequencies = inspectGraphemeFrequencies;

// Range reduction followed by the atanh series gives the same operation order
// on each runtime. Inputs here are probabilities in (0, 1].
function deterministicLog2(probability) {
    let x = probability;
    let exponent = 0;
    while (x < 1) {
        x *= 2;
        exponent -= 1;
    }
    const y = (x - 1) / (x + 1);
    const square = y * y;
    let term = y;
    let series = 0;
    for (let i = 0; i < 32; i += 1) {
        series += term / (2 * i + 1);
        term *= square;
    }
    return exponent + 2 * series * 1.4426950408889634;
}

/** Measure type-token ratio and unigram entropy over caller-supplied tokens. */
export function inspectTokenStatistics(tokens) {
    if (!Array.isArray(tokens) || Array.from(tokens).some((token) => typeof token !== 'string')) {
        throw new TypeError('Expected an array of strings');
    }
    const original = [...tokens];
    const frequencies = new Map();
    for (const token of original) frequencies.set(token, (frequencies.get(token) ?? 0) + 1);
    const tokenCount = original.length;
    const typeCount = frequencies.size;
    if (tokenCount === 0) {
        return {
            original,
            tokenCount,
            typeCount,
            status: 'unavailable',
            typeTokenRatio: null,
            entropyBits: null,
            hapaxCount: 0,
            dislegomenaCount: 0,
            hapaxTypeRatio: null,
            hapaxTokenRatio: null,
            dislegomenaTypeRatio: null,
            yuleK: null,
            simpsonConcentration: null,
            simpsonDiversity: null,
        };
    }
    let entropyBits = 0;
    let hapaxCount = 0;
    let dislegomenaCount = 0;
    let frequencySquares = 0;
    for (const frequency of frequencies.values()) {
        const probability = frequency / tokenCount;
        entropyBits -= probability * deterministicLog2(probability);
        if (frequency === 1) hapaxCount += 1;
        if (frequency === 2) dislegomenaCount += 1;
        frequencySquares += frequency * frequency;
    }
    const concentration =
        tokenCount > 1 ? (frequencySquares - tokenCount) / (tokenCount * (tokenCount - 1)) : null;
    return {
        original,
        tokenCount,
        typeCount,
        status: 'observed',
        typeTokenRatio: typeCount / tokenCount,
        entropyBits,
        hapaxCount,
        dislegomenaCount,
        hapaxTypeRatio: hapaxCount / typeCount,
        hapaxTokenRatio: hapaxCount / tokenCount,
        dislegomenaTypeRatio: dislegomenaCount / typeCount,
        yuleK: (10000 * (frequencySquares - tokenCount)) / (tokenCount * tokenCount),
        simpsonConcentration: concentration,
        simpsonDiversity: concentration === null ? null : 1 - concentration,
    };
}

export const inspect_token_statistics = inspectTokenStatistics;

/** Moving-average type-token ratio for an explicit window size. */
export function inspectMovingAverageTtr(tokens, windowSize) {
    if (!Array.isArray(tokens) || Array.from(tokens).some((token) => typeof token !== 'string')) {
        throw new TypeError('Expected an array of strings');
    }
    if (!Number.isSafeInteger(windowSize) || windowSize <= 0) {
        throw new RangeError('Window size must be a positive integer');
    }
    const original = [...tokens];
    if (original.length < windowSize) {
        return {
            original,
            windowSize,
            windowCount: 0,
            status: 'unavailable',
            movingAverageTtr: null,
        };
    }
    const counts = new Map();
    const add = (token) => counts.set(token, (counts.get(token) ?? 0) + 1);
    for (let i = 0; i < windowSize; i += 1) add(original[i]);
    let sum = counts.size / windowSize;
    const windowCount = original.length - windowSize + 1;
    for (let i = windowSize; i < original.length; i += 1) {
        const outgoing = original[i - windowSize];
        const remaining = counts.get(outgoing) - 1;
        if (remaining === 0) counts.delete(outgoing);
        else counts.set(outgoing, remaining);
        add(original[i]);
        sum += counts.size / windowSize;
    }
    return {
        original,
        windowSize,
        windowCount,
        status: 'observed',
        movingAverageTtr: sum / windowCount,
    };
}

export const inspect_moving_average_ttr = inspectMovingAverageTtr;

/** Validate a caller-supplied visible monotonic scalar-interval partition. */
export function validateScalarSpanPartition(source, target, spans) {
    if (!Array.isArray(spans)) throw new TypeError('Expected an array of four-offset spans');
    for (const span of Array.from(spans)) {
        if (!Array.isArray(span) || span.length !== 4) {
            throw new RangeError('Each span must contain four offsets');
        }
        if (Array.from(span).some((x) => !Number.isSafeInteger(x) || x < 0)) {
            throw new RangeError('Offsets must be nonnegative safe integers');
        }
    }
    const s = inspectUnicodeScalars(source).scalarCount,
        t = inspectUnicodeScalars(target).scalarCount;
    const base = {
        source,
        target,
        sourceScalarCount: s,
        targetScalarCount: t,
        spanCount: spans.length,
        coordinateUnit: 'Unicode scalar',
        interval: 'half-open',
    };
    if (s === null || t === null) {
        return {
            ...base,
            kind: 'unavailable',
            valid: null,
            issue: { code: 'invalid-scalar-input', index: null },
        };
    }
    let sourcePos = 0,
        targetPos = 0,
        issue = null;
    for (let i = 0; i < spans.length; i++) {
        const [ss, se, ts, te] = spans[i];
        const code =
            ss !== sourcePos || ts !== targetPos
                ? 'noncontiguous'
                : se < ss || te < ts
                  ? 'reversed'
                  : se > s || te > t
                    ? 'out-of-bounds'
                    : ss === se && ts === te
                      ? 'empty-span'
                      : null;
        if (code !== null) {
            issue = { code, index: i };
            break;
        }
        sourcePos = se;
        targetPos = te;
    }
    if (issue === null && (sourcePos !== s || targetPos !== t)) {
        issue = { code: 'incomplete', index: null };
    }
    return { ...base, kind: 'observed', valid: issue === null, issue };
}
export const validate_scalar_span_partition = validateScalarSpanPartition;

/** Conservatively project a nonempty scalar interval through supplied groups. */
export function projectScalarSpan(source, target, spans, start, end, direction = 'forward') {
    if (!['forward', 'reverse'].includes(direction)) {
        throw new RangeError('Unknown projection direction');
    }
    if (!Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start < 0 || end <= start) {
        throw new RangeError('Expected a nonempty nonnegative safe-integer interval');
    }
    const partition = validateScalarSpanPartition(source, target, spans);
    const base = {
        direction,
        inputInterval: [start, end],
        coordinateUnit: 'Unicode scalar',
        interval: 'half-open',
        boundaryPolicy: 'exclude boundary insertions',
    };
    if (partition.kind !== 'observed' || !partition.valid) {
        return {
            ...base,
            kind: 'unavailable',
            reason: 'Partition is unavailable or invalid',
            issue: partition.issue,
            outputInterval: null,
            spanIndices: null,
        };
    }
    const count =
        direction === 'forward' ? partition.sourceScalarCount : partition.targetScalarCount;
    if (end > count) throw new RangeError('Interval exceeds input scalar count');
    const groups =
        direction === 'forward' ? spans : spans.map(([ss, se, ts, te]) => [ts, te, ss, se]);
    const selected = [];
    groups.forEach(([a, b], i) => {
        if (a < end && b > start && a < b) selected.push(i);
    });
    const first = selected[0],
        last = selected[selected.length - 1];
    const partial = start > groups[first][0] || end < groups[last][1];
    return {
        ...base,
        kind: partial ? 'uncertain' : 'observed',
        reason: partial ? 'Input interval cuts through a supplied span' : null,
        issue: null,
        outputInterval: [groups[first][2], groups[last][3]],
        spanIndices: Array.from({ length: last - first + 1 }, (_, i) => first + i),
    };
}
export const project_scalar_span = projectScalarSpan;

/** Count words, sentences, LF lines, graphemes, and Unicode scalars deterministically. */
export function inspectTextCounts(text) {
    const scalarRes = inspectUnicodeScalars(text);
    if (scalarRes.scalars === null) {
        return {
            original: text,
            status: 'unavailable',
            scalarCount: null,
            graphemeCount: null,
            wordCount: null,
            sentenceCount: null,
            lineCount: null,
            nonEmptyLineCount: null,
            wordBoundaryPolicy: 'whitespace-delimited-nonempty',
            sentenceTerminatorPolicy: 'ascii-and-indic-danda-terminators',
        };
    }
    const graphemeRes = inspectGraphemes(text);
    const lfRes = inspectLfLines(text);
    const trimmed = text.trim();
    const words = trimmed ? trimmed.split(/\s+/u) : [];
    const terminators = new Set(['.', '!', '?', '।', '॥']);
    let sentences = 0;
    let inSentence = false;
    for (const ch of text) {
        if (terminators.has(ch)) {
            if (inSentence) {
                sentences += 1;
                inSentence = false;
            }
        } else if (!/\s/u.test(ch)) {
            inSentence = true;
        }
    }
    if (inSentence) sentences += 1;
    const nonEmptyLines = text.split('\n').filter((line) => line.trim().length > 0).length;
    return {
        original: text,
        status: 'observed',
        scalarCount: scalarRes.scalarCount,
        graphemeCount: graphemeRes.count,
        wordCount: words.length,
        sentenceCount: sentences,
        lineCount: lfRes.lineCount,
        nonEmptyLineCount: nonEmptyLines,
        wordBoundaryPolicy: 'whitespace-delimited-nonempty',
        sentenceTerminatorPolicy: 'ascii-and-indic-danda-terminators',
    };
}
export const inspect_text_counts = inspectTextCounts;

/** Associatively compose two valid monotonic scalar-span partitions (A->B and B->C). */
export function composeScalarSpans(
    firstSource,
    firstTarget,
    firstSpans,
    secondTarget,
    secondSpans,
) {
    const first = validateScalarSpanPartition(firstSource, firstTarget, firstSpans);
    const second = validateScalarSpanPartition(firstTarget, secondTarget, secondSpans);
    const base = {
        source: firstSource,
        intermediate: firstTarget,
        target: secondTarget,
        sourceScalarCount: first.sourceScalarCount,
        targetScalarCount: second.targetScalarCount,
        coordinateUnit: 'Unicode scalar',
        interval: 'half-open',
    };
    if (first.kind !== 'observed' || !first.valid) {
        return {
            ...base,
            kind: 'unavailable',
            reason: 'First partition is unavailable or invalid',
            issue: first.issue,
            spanCount: null,
            spans: null,
        };
    }
    if (second.kind !== 'observed' || !second.valid) {
        return {
            ...base,
            kind: 'unavailable',
            reason: 'Second partition is unavailable or invalid',
            issue: second.issue,
            spanCount: null,
            spans: null,
        };
    }
    const composed = [];
    let i = 0;
    let j = 0;
    const n1 = firstSpans.length;
    const n2 = secondSpans.length;
    let aPos = 0;
    let cPos = 0;
    while (i < n1 || j < n2) {
        if (i < n1 && firstSpans[i][2] === firstSpans[i][3]) {
            const [a0, a1] = firstSpans[i];
            composed.push([a0, a1, cPos, cPos]);
            aPos = a1;
            i += 1;
            continue;
        }
        if (j < n2 && secondSpans[j][0] === secondSpans[j][1]) {
            const [, , c0, c1] = secondSpans[j];
            composed.push([aPos, aPos, c0, c1]);
            cPos = c1;
            j += 1;
            continue;
        }
        const [a0] = firstSpans[i];
        let a1 = firstSpans[i][1];
        let b1End = firstSpans[i][3];
        let b2End = secondSpans[j][1];
        const c0 = secondSpans[j][2];
        let c1 = secondSpans[j][3];
        i += 1;
        j += 1;
        while (b1End !== b2End) {
            if (b1End < b2End) {
                a1 = firstSpans[i][1];
                b1End = firstSpans[i][3];
                i += 1;
            } else {
                b2End = secondSpans[j][1];
                c1 = secondSpans[j][3];
                j += 1;
            }
        }
        composed.push([a0, a1, c0, c1]);
        aPos = a1;
        cPos = c1;
    }
    return {
        ...base,
        kind: 'observed',
        reason: null,
        issue: null,
        spanCount: composed.length,
        spans: composed,
    };
}
export const compose_scalar_spans = composeScalarSpans;

const DEVANAGARI_NUQTA_EXCLUSIONS = new Set([
    0x0929, 0x0931, 0x0934, 0x0958, 0x0959, 0x095a, 0x095b, 0x095c, 0x095d, 0x095e, 0x095f,
]);

/** Retain original diplomatic text alongside canonical UAX #15 form and scalar spans. */
export function inspectNormalizationLayers(text, form = 'NFC') {
    if (typeof form !== 'string') throw new TypeError('Normalization form must be a string');
    const normForm = form.toUpperCase();
    if (normForm !== 'NFC' && normForm !== 'NFD') {
        throw new RangeError("Normalization form must be 'NFC' or 'NFD'");
    }
    const scalarRes = inspectUnicodeScalars(text);
    if (scalarRes.scalars === null) {
        return {
            original: text,
            normalized: null,
            form: normForm,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            unicodeVersion: '18.0.0',
            changed: null,
            isCompatibilityForm: false,
            hasDevanagariNuqtaExclusion: null,
            sourceScalarCount: null,
            normalizedScalarCount: null,
            spans: null,
        };
    }
    const normalized = text.normalize(normForm);
    const origScalars = scalarRes.scalars;
    const normScalars = Array.from(normalized, (ch) => ch.codePointAt(0));
    const nfdOf = (arr) =>
        arr
            .map((cp) => String.fromCodePoint(cp))
            .join('')
            .normalize('NFD');
    const scalarLen = (s) => Array.from(s).length;
    const spans = [];
    let i = 0;
    let j = 0;
    const nOrig = origScalars.length;
    const nNorm = normScalars.length;
    while (i < nOrig && j < nNorm) {
        if (origScalars[i] === normScalars[j]) {
            spans.push([i, i + 1, j, j + 1]);
            i += 1;
            j += 1;
            continue;
        }
        let ie = i + 1;
        let je = j + 1;
        let no = nfdOf(origScalars.slice(i, ie));
        let nn = nfdOf(normScalars.slice(j, je));
        while (no !== nn) {
            const lo = scalarLen(no);
            const ln = scalarLen(nn);
            if (lo <= ln && ie < nOrig) {
                ie += 1;
                no = nfdOf(origScalars.slice(i, ie));
            } else if (ln <= lo && je < nNorm) {
                je += 1;
                nn = nfdOf(normScalars.slice(j, je));
            } else if (ie < nOrig) {
                ie += 1;
                no = nfdOf(origScalars.slice(i, ie));
            } else if (je < nNorm) {
                je += 1;
                nn = nfdOf(normScalars.slice(j, je));
            } else {
                break;
            }
        }
        spans.push([i, ie, j, je]);
        i = ie;
        j = je;
    }
    if (i < nOrig || j < nNorm) {
        spans.push([i, nOrig, j, nNorm]);
    }
    return {
        original: text,
        normalized,
        form: normForm,
        status: 'observed',
        reason: null,
        unicodeVersion: '18.0.0',
        changed: text !== normalized,
        isCompatibilityForm: false,
        hasDevanagariNuqtaExclusion: origScalars.some((cp) => DEVANAGARI_NUQTA_EXCLUSIONS.has(cp)),
        sourceScalarCount: nOrig,
        normalizedScalarCount: nNorm,
        spans,
    };
}
export const inspect_normalization_layers = inspectNormalizationLayers;
