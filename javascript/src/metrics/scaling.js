import { inspectUnicodeScalars } from '../text-inspection.js';

const M1 = 2147483563;
const A1 = 40014;
const Q1 = 53668;
const R1 = 12211;

const M2 = 2147483399;
const A2 = 40692;
const Q2 = 52774;
const R2 = 3791;

const Z_MAX = 2147483562;
const MAX_SAFE = 9007199254740991;

class LecuyerRng {
    constructor(seed) {
        this.s1 = seed;
        this.s2 = (seed % (M2 - 1)) + 1;
    }

    nextInt() {
        const k1 = Math.trunc(this.s1 / Q1);
        this.s1 = A1 * (this.s1 - k1 * Q1) - k1 * R1;
        if (this.s1 < 0) this.s1 += M1;
        const k2 = Math.trunc(this.s2 / Q2);
        this.s2 = A2 * (this.s2 - k2 * Q2) - k2 * R2;
        if (this.s2 < 0) this.s2 += M2;
        let z = this.s1 - this.s2;
        if (z < 1) z += Z_MAX;
        return z - 1;
    }

    nextBelow(bound) {
        const limit = Z_MAX - (Z_MAX % bound);
        while (true) {
            const value = this.nextInt();
            if (value < limit) return value % bound;
        }
    }
}

function olsLogFit(xs, ys) {
    const n = xs.length;
    const meanX = xs.reduce((a, b) => a + b, 0) / n;
    const meanY = ys.reduce((a, b) => a + b, 0) / n;
    const sxx = xs.reduce((a, x) => a + (x - meanX) ** 2, 0);
    if (sxx === 0) return null;
    let sxy = 0;
    for (let i = 0; i < n; i += 1) {
        sxy += (xs[i] - meanX) * (ys[i] - meanY);
    }
    const slope = sxy / sxx;
    const intercept = meanY - slope * meanX;
    const residuals = xs.map((x, i) => ys[i] - (intercept + slope * x));
    const sse = residuals.reduce((a, r) => a + r * r, 0);
    const sst = ys.reduce((a, y) => a + (y - meanY) ** 2, 0);
    const rSquared = sst === 0 ? null : Math.max(0, Math.min(1, 1 - sse / sst));
    return { slope, intercept, residuals, rSquared, rmse: Math.sqrt(sse / n) };
}

/** Zipf log-log rank-frequency OLS fit ln(f) = ln(C) - s * ln(r). */
export function zipfLawFit(frequencies) {
    if (!Array.isArray(frequencies)) {
        throw new TypeError('Expected an array of positive integer frequencies');
    }
    if (frequencies.some((f) => !Number.isSafeInteger(f) || f < 1 || f > MAX_SAFE)) {
        throw new RangeError('Frequencies must be positive safe integers');
    }
    const ordered = [...frequencies].sort((a, b) => b - a);
    const v = ordered.length;
    const tokenCount = ordered.reduce((a, b) => a + b, 0);
    const base = {
        typeCount: v,
        tokenCount,
        unit: 'rank-frequency',
    };
    if (v < 2) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'At least two distinct frequency ranks are required',
            exponentS: null,
            constantC: null,
            slope: null,
            intercept: null,
            rSquared: null,
            rmse: null,
            residuals: [],
        };
    }
    const xs = ordered.map((_, idx) => Math.log(idx + 1));
    const ys = ordered.map((f) => Math.log(f));
    const fit = olsLogFit(xs, ys);
    const exponentS = -fit.slope;
    return {
        ...base,
        kind: 'observed',
        value: exponentS,
        reason: null,
        exponentS,
        constantC: Math.exp(fit.intercept),
        slope: fit.slope,
        intercept: fit.intercept,
        rSquared: fit.rSquared,
        rmse: fit.rmse,
        residuals: fit.residuals,
    };
}
export const zipf_law_fit = zipfLawFit;

/** Heaps log-log vocabulary growth OLS fit ln(V) = ln(K) + beta * ln(N). */
export function heapsLawFit(tokenCounts, typeCounts) {
    if (!Array.isArray(tokenCounts) || !Array.isArray(typeCounts)) {
        throw new TypeError('Expected two arrays of positive safe integers');
    }
    if (tokenCounts.length !== typeCounts.length) {
        throw new RangeError('Token and type count arrays must have equal length');
    }
    for (let i = 0; i < tokenCounts.length; i += 1) {
        const nVal = tokenCounts[i];
        const vVal = typeCounts[i];
        if (
            !Number.isSafeInteger(nVal) ||
            !Number.isSafeInteger(vVal) ||
            nVal < 1 ||
            vVal < 1 ||
            vVal > nVal ||
            nVal > MAX_SAFE
        ) {
            throw new RangeError('Counts must be positive safe integers with V <= N');
        }
    }
    const m = tokenCounts.length;
    const base = { pointCount: m, unit: 'vocabulary-growth' };
    if (m < 2) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'At least two distinct corpus sizes are required',
            beta: null,
            constantK: null,
            slope: null,
            intercept: null,
            rSquared: null,
            rmse: null,
            residuals: [],
        };
    }
    const xs = tokenCounts.map((nVal) => Math.log(nVal));
    const ys = typeCounts.map((vVal) => Math.log(vVal));
    const fit = olsLogFit(xs, ys);
    if (!fit) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Token counts must contain at least two distinct values',
            beta: null,
            constantK: null,
            slope: null,
            intercept: null,
            rSquared: null,
            rmse: null,
            residuals: [],
        };
    }
    return {
        ...base,
        kind: 'observed',
        value: fit.slope,
        reason: null,
        beta: fit.slope,
        constantK: Math.exp(fit.intercept),
        slope: fit.slope,
        intercept: fit.intercept,
        rSquared: fit.rSquared,
        rmse: fit.rmse,
        residuals: fit.residuals,
    };
}
export const heaps_law_fit = heapsLawFit;

function vocdTtr(d, n) {
    return (d / n) * (Math.sqrt(1 + (2 * n) / d) - 1);
}

function vocdSse(logD, sampleSizes, meanTtrs) {
    const d = Math.exp(logD);
    let total = 0;
    for (let i = 0; i < sampleSizes.length; i += 1) {
        const diff = vocdTtr(d, sampleSizes[i]) - meanTtrs[i];
        total += diff * diff;
    }
    return total;
}

function vocdDeriv(logD, sampleSizes, meanTtrs) {
    const d = Math.exp(logD);
    let total = 0;
    for (let i = 0; i < sampleSizes.length; i += 1) {
        const n = sampleSizes[i];
        const r = n / d;
        const s = Math.sqrt(1 + 2 * r);
        const dg = r / (s * (1 + r + s));
        total += (vocdTtr(d, n) - meanTtrs[i]) * dg;
    }
    return total;
}

/** Deterministic subsampling voc-D estimator. */
export function vocD(tokens, seed = 1, trials = 100, sampleSizes = null) {
    if (!Array.isArray(tokens) || tokens.some((t) => typeof t !== 'string')) {
        throw new TypeError('Expected an array of string tokens');
    }
    if (!Number.isSafeInteger(seed) || seed < 1 || seed > Z_MAX) {
        throw new RangeError('Seed must be an integer in [1, 2147483562]');
    }
    if (!Number.isSafeInteger(trials) || trials < 1 || trials > 1000) {
        throw new RangeError('Trials must be an integer in [1, 1000]');
    }
    const sizes = sampleSizes === null ? Array.from({ length: 16 }, (_, i) => 35 + i) : sampleSizes;
    if (
        !Array.isArray(sizes) ||
        !sizes.length ||
        sizes.some((s) => !Number.isSafeInteger(s) || s < 2 || s > MAX_SAFE)
    ) {
        throw new RangeError('Sample sizes must be a nonempty array of integers >= 2');
    }
    const nTokens = tokens.length;
    const nTypes = new Set(tokens).size;
    const base = {
        tokenCount: nTokens,
        typeCount: nTypes,
        sampleSizes: [...sizes],
        trials,
        seed,
        protocol: 'lecuyer-1988-subsampling',
        unit: 'D',
    };
    const maxSize = Math.max(...sizes);
    if (nTokens < maxSize) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Token count is smaller than the largest sample size',
            meanTtrs: [],
            sse: null,
            rmse: null,
        };
    }
    if (nTypes < 2) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'At least two distinct token types are required',
            meanTtrs: [],
            sse: null,
            rmse: null,
        };
    }
    const tokenIds = new Map();
    const encoded = tokens.map((t) => {
        let tid = tokenIds.get(t);
        if (tid === undefined) {
            tid = tokenIds.size;
            tokenIds.set(t, tid);
        }
        return tid;
    });
    const rng = new LecuyerRng(seed);
    const indices = Array.from({ length: nTokens }, (_, i) => i);
    const meanTtrs = [];
    for (const size of sizes) {
        let ttrSum = 0;
        for (let tr = 0; tr < trials; tr += 1) {
            const seen = new Set();
            for (let i = 0; i < size; i += 1) {
                const j = i + rng.nextBelow(nTokens - i);
                const tmp = indices[i];
                indices[i] = indices[j];
                indices[j] = tmp;
                seen.add(encoded[indices[i]]);
            }
            ttrSum += seen.size / size;
        }
        meanTtrs.push(ttrSum / trials);
    }
    if (meanTtrs.every((t) => t >= 1 - 1e-12)) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Sample TTR is identically 1.0; D is unbounded',
            meanTtrs,
            sse: null,
            rmse: null,
        };
    }
    const loGrid = -14;
    const hiGrid = 16;
    const steps = 60;
    const grid = Array.from(
        { length: steps + 1 },
        (_, i) => loGrid + ((hiGrid - loGrid) * i) / steps,
    );
    const vals = grid.map((x) => vocdSse(x, sizes, meanTtrs));
    let bestI = 0;
    for (let i = 1; i < vals.length; i += 1) {
        if (vals[i] < vals[bestI]) bestI = i;
    }
    let a = grid[Math.max(0, bestI - 1)];
    let b = grid[Math.min(steps, bestI + 1)];
    if (vocdDeriv(a, sizes, meanTtrs) <= 0 && vocdDeriv(b, sizes, meanTtrs) >= 0) {
        for (let step = 0; step < 80; step += 1) {
            const mid = (a + b) / 2;
            if (vocdDeriv(mid, sizes, meanTtrs) < 0) a = mid;
            else b = mid;
        }
    } else {
        const phi = (Math.sqrt(5) - 1) / 2;
        let c = b - phi * (b - a);
        let dPt = a + phi * (b - a);
        let fc = vocdSse(c, sizes, meanTtrs);
        let fd = vocdSse(dPt, sizes, meanTtrs);
        for (let step = 0; step < 80; step += 1) {
            if (fc < fd) {
                b = dPt;
                dPt = c;
                fd = fc;
                c = b - phi * (b - a);
                fc = vocdSse(c, sizes, meanTtrs);
            } else {
                a = c;
                c = dPt;
                fc = fd;
                dPt = a + phi * (b - a);
                fd = vocdSse(dPt, sizes, meanTtrs);
            }
        }
    }
    const bestLogD = (a + b) / 2;
    const dValue = Math.exp(bestLogD);
    const sse = vocdSse(bestLogD, sizes, meanTtrs);
    return {
        ...base,
        kind: 'observed',
        value: dValue,
        reason: null,
        meanTtrs,
        sse,
        rmse: Math.sqrt(sse / sizes.length),
    };
}
export const voc_d = vocD;

/** Compute Ure's lexical density (proportion and percentage) from token counts. */
export function lexicalDensity(lexicalCount, totalCount) {
    if (
        !Number.isSafeInteger(lexicalCount) ||
        !Number.isSafeInteger(totalCount) ||
        lexicalCount < 0 ||
        totalCount < 0 ||
        lexicalCount > totalCount
    ) {
        throw new RangeError(
            'Counts must be nonnegative safe integers with lexicalCount <= totalCount',
        );
    }
    const base = {
        lexicalCount,
        totalCount,
        numerator: lexicalCount,
        denominator: totalCount,
        unit: 'ratio',
        formulaVersion: '1.0',
    };
    if (totalCount === 0) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            proportion: null,
            percentage: null,
            reason: 'No tokens supplied',
        };
    }
    const proportion = lexicalCount / totalCount;
    return {
        ...base,
        kind: 'observed',
        value: proportion,
        proportion,
        percentage: proportion * 100,
        reason: null,
    };
}
export const lexical_density = lexicalDensity;

/** Compute cross-port deterministic LZ77 UTF-8 byte compression ratio (raw / compressed). */
export function compressionRatio(text) {
    const scalarRes = inspectUnicodeScalars(text);
    if (scalarRes.scalars === null) {
        return {
            original: text,
            kind: 'unavailable',
            value: null,
            inverseRatio: null,
            uncompressedBytes: null,
            compressedBytes: null,
            encoding: 'utf-8',
            algorithm: 'deterministic-lz77-utf8-v1',
            reason: 'Invalid Unicode scalar input',
        };
    }
    const raw = [];
    for (const cp of scalarRes.scalars) {
        if (cp <= 0x7f) {
            raw.push(cp);
        } else if (cp <= 0x7ff) {
            raw.push(0xc0 | (cp >> 6), 0x80 | (cp & 0x3f));
        } else if (cp <= 0xffff) {
            raw.push(0xe0 | (cp >> 12), 0x80 | ((cp >> 6) & 0x3f), 0x80 | (cp & 0x3f));
        } else {
            raw.push(
                0xf0 | (cp >> 18),
                0x80 | ((cp >> 12) & 0x3f),
                0x80 | ((cp >> 6) & 0x3f),
                0x80 | (cp & 0x3f),
            );
        }
    }
    const n = raw.length;
    if (!n) {
        return {
            original: text,
            kind: 'unavailable',
            value: null,
            inverseRatio: null,
            uncompressedBytes: 0,
            compressedBytes: 0,
            encoding: 'utf-8',
            algorithm: 'deterministic-lz77-utf8-v1',
            reason: 'Empty input has zero UTF-8 bytes',
        };
    }
    let compressedBytes = 0;
    let pos = 0;
    while (pos < n) {
        let bestLen = 0;
        const windowStart = Math.max(0, pos - 255);
        const maxLen = Math.min(255, n - pos);
        if (maxLen >= 3) {
            for (let cand = windowStart; cand < pos; cand += 1) {
                let length = 0;
                while (length < maxLen && raw[cand + length] === raw[pos + length]) {
                    length += 1;
                }
                if (length > bestLen) bestLen = length;
            }
        }
        if (bestLen >= 3) {
            compressedBytes += 3;
            pos += bestLen;
        } else {
            compressedBytes += 2;
            pos += 1;
        }
    }
    return {
        original: text,
        kind: 'observed',
        value: n / compressedBytes,
        inverseRatio: compressedBytes / n,
        uncompressedBytes: n,
        compressedBytes,
        encoding: 'utf-8',
        algorithm: 'deterministic-lz77-utf8-v1',
        reason: null,
    };
}
export const compression_ratio = compressionRatio;

function type7Quantile(sortedVals, p) {
    const h = (sortedVals.length - 1) * p;
    const lo = Math.floor(h);
    const hi = Math.ceil(h);
    const fraction = h - lo;
    if (sortedVals[lo] === sortedVals[hi]) {
        return sortedVals[lo];
    }
    if (Math.max(Math.abs(sortedVals[lo]), Math.abs(sortedVals[hi])) < 2.2250738585072014e-308) {
        const scale = 4503599627370496;
        return (
            (sortedVals[lo] * scale * (1 - fraction) + sortedVals[hi] * scale * fraction) / scale
        );
    }
    return sortedVals[lo] * (1 - fraction) + sortedVals[hi] * fraction;
}

function isPlainMapObject(value) {
    return value !== null && typeof value === 'object' && !Array.isArray(value);
}

/** Compute reference-corpus lexical sophistication, coverage, OOV rate, rare share, and AoA. */
export function lexicalSophistication(tokens, referenceFrequencies, options = {}) {
    if (!Array.isArray(tokens) || tokens.some((t) => typeof t !== 'string')) {
        throw new TypeError('Expected a list of string tokens');
    }
    if (!isPlainMapObject(referenceFrequencies)) {
        throw new RangeError(
            'reference_frequencies must be a nonempty mapping of token to positive frequency',
        );
    }
    const refEntries = Object.entries(referenceFrequencies);
    if (refEntries.length === 0) {
        throw new RangeError(
            'reference_frequencies must be a nonempty mapping of token to positive frequency',
        );
    }
    const refFreqs = new Map();
    for (const [key, val] of refEntries) {
        if (typeof key !== 'string' || !key) {
            throw new RangeError('reference_frequencies keys must be nonempty strings');
        }
        if (typeof val !== 'number' || !Number.isFinite(val) || val <= 0) {
            throw new RangeError('reference_frequencies values must be positive finite numbers');
        }
        refFreqs.set(key, val);
    }

    if (!isPlainMapObject(options)) {
        throw new TypeError('Options must be an object');
    }
    const {
        referenceTotal = null,
        thresholdPercentile = null,
        frequencyThreshold = null,
        ageOfAcquisition = null,
        provenance = null,
    } = options;

    let refTotalVal = null;
    if (referenceTotal !== null && referenceTotal !== undefined) {
        if (
            typeof referenceTotal !== 'number' ||
            !Number.isFinite(referenceTotal) ||
            referenceTotal <= 0
        ) {
            throw new RangeError('reference_total must be a positive finite number');
        }
        refTotalVal = referenceTotal;
    }

    const hasPct = thresholdPercentile !== null && thresholdPercentile !== undefined;
    const hasFreqThresh = frequencyThreshold !== null && frequencyThreshold !== undefined;
    if (hasPct && hasFreqThresh) {
        throw new RangeError(
            'Specify either threshold_percentile or frequency_threshold, not both',
        );
    }
    let threshPct = null;
    if (hasPct) {
        if (
            typeof thresholdPercentile !== 'number' ||
            !Number.isFinite(thresholdPercentile) ||
            thresholdPercentile <= 0 ||
            thresholdPercentile >= 1
        ) {
            throw new RangeError('threshold_percentile must be in (0, 1)');
        }
        threshPct = thresholdPercentile;
    }
    let freqThresh = null;
    if (hasFreqThresh) {
        if (
            typeof frequencyThreshold !== 'number' ||
            !Number.isFinite(frequencyThreshold) ||
            frequencyThreshold <= 0
        ) {
            throw new RangeError('frequency_threshold must be a positive finite number');
        }
        freqThresh = frequencyThreshold;
    }

    let aoaMap = null;
    if (ageOfAcquisition !== null && ageOfAcquisition !== undefined) {
        if (!isPlainMapObject(ageOfAcquisition)) {
            throw new TypeError('age_of_acquisition must be a mapping or null');
        }
        aoaMap = new Map();
        for (const [key, val] of Object.entries(ageOfAcquisition)) {
            if (typeof key !== 'string' || !key) {
                throw new RangeError('age_of_acquisition keys must be nonempty strings');
            }
            if (typeof val !== 'number' || !Number.isFinite(val) || val < 0) {
                throw new RangeError(
                    'age_of_acquisition values must be nonnegative finite numbers',
                );
            }
            aoaMap.set(key, val);
        }
    }

    let cleanProvenance = null;
    if (provenance !== null && provenance !== undefined) {
        if (typeof provenance !== 'string' || provenance.trim() === '') {
            throw new RangeError('provenance must be a nonempty string when provided');
        }
        cleanProvenance = provenance.trim();
    }

    const nTokens = tokens.length;
    const uniqueTokens = new Set(tokens);
    const nTypes = uniqueTokens.size;

    const coveredFreqs = [];
    for (const t of tokens) {
        if (refFreqs.has(t)) {
            coveredFreqs.push(refFreqs.get(t));
        }
    }
    const coveredTokens = coveredFreqs.length;
    const oovTokens = nTokens - coveredTokens;
    let coveredTypes = 0;
    for (const t of uniqueTokens) {
        if (refFreqs.has(t)) {
            coveredTypes += 1;
        }
    }
    const oovTypes = nTypes - coveredTypes;

    const aoaVals = [];
    if (aoaMap !== null) {
        for (const t of tokens) {
            if (aoaMap.has(t)) {
                aoaVals.push(aoaMap.get(t));
            }
        }
    }

    const aoaSub = (reasonEmpty) => {
        if (aoaMap === null) {
            return {
                kind: 'N/A',
                value: null,
                coveredTokenCount: null,
                tokenCoverage: null,
                reason: 'ageOfAcquisition ratings not supplied',
            };
        }
        if (nTokens === 0) {
            return {
                kind: 'unavailable',
                value: null,
                coveredTokenCount: 0,
                tokenCoverage: null,
                reason: reasonEmpty,
            };
        }
        if (aoaVals.length === 0) {
            return {
                kind: 'unavailable',
                value: null,
                coveredTokenCount: 0,
                tokenCoverage: 0,
                reason: 'No tokens covered by age-of-acquisition ratings',
            };
        }
        return {
            kind: 'observed',
            value: aoaVals.reduce((acc, v) => acc + v, 0) / aoaVals.length,
            coveredTokenCount: aoaVals.length,
            tokenCoverage: aoaVals.length / nTokens,
            reason: null,
        };
    };

    const base = {
        tokenCount: nTokens,
        typeCount: nTypes,
        coveredTokenCount: coveredTokens,
        oovTokenCount: oovTokens,
        coveredTypeCount: coveredTypes,
        oovTypeCount: oovTypes,
        numerator: coveredTokens,
        denominator: nTokens,
        unit: 'mean log10 frequency',
        requiresMatchedReferenceCorpus: true,
        provenance: cleanProvenance,
        formulaVersion: '1.0',
    };

    if (nTokens === 0) {
        const unavailReason = 'No tokens supplied';
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: unavailReason,
            coverage: null,
            tokenCoverage: null,
            oovRate: null,
            typeCoverage: null,
            meanLog10Frequency: null,
            meanLnFrequency: null,
            meanZipfFrequency:
                refTotalVal === null
                    ? { kind: 'N/A', value: null, reason: 'referenceTotal not supplied' }
                    : { kind: 'unavailable', value: null, reason: unavailReason },
            shareBelowThreshold:
                threshPct === null && freqThresh === null
                    ? {
                          kind: 'N/A',
                          value: null,
                          reason: 'No reference threshold or percentile supplied',
                      }
                    : { kind: 'unavailable', value: null, reason: unavailReason },
            meanAgeOfAcquisition: aoaSub(unavailReason),
        };
    }

    const tokCov = coveredTokens / nTokens;
    const oovRate = oovTokens / nTokens;
    const typCov = coveredTypes / nTypes;

    if (coveredTokens === 0) {
        const unavailReason = 'No tokens covered by reference frequencies';
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: unavailReason,
            coverage: tokCov,
            tokenCoverage: tokCov,
            oovRate,
            typeCoverage: typCov,
            meanLog10Frequency: null,
            meanLnFrequency: null,
            meanZipfFrequency:
                refTotalVal === null
                    ? { kind: 'N/A', value: null, reason: 'referenceTotal not supplied' }
                    : { kind: 'unavailable', value: null, reason: unavailReason },
            shareBelowThreshold:
                threshPct === null && freqThresh === null
                    ? {
                          kind: 'N/A',
                          value: null,
                          reason: 'No reference threshold or percentile supplied',
                      }
                    : { kind: 'unavailable', value: null, reason: unavailReason },
            meanAgeOfAcquisition: aoaSub(unavailReason),
        };
    }

    const meanLog10 = coveredFreqs.reduce((acc, f) => acc + Math.log10(f), 0) / coveredTokens;
    const meanLn = coveredFreqs.reduce((acc, f) => acc + Math.log(f), 0) / coveredTokens;

    let zipfSub;
    if (refTotalVal === null) {
        zipfSub = { kind: 'N/A', value: null, reason: 'referenceTotal not supplied' };
    } else {
        const log10Total = Math.log10(refTotalVal);
        const meanZipf =
            coveredFreqs.reduce((acc, f) => acc + (Math.log10(f) - log10Total + 9), 0) /
            coveredTokens;
        zipfSub = {
            kind: 'observed',
            value: meanZipf,
            unit: 'Zipf scale (log10 per billion)',
            referenceTotal: refTotalVal,
            reason: null,
        };
    }

    let threshSub;
    if (threshPct !== null) {
        const sortedRef = Array.from(refFreqs.values()).sort((a, b) => a - b);
        const cutoff = type7Quantile(sortedRef, threshPct);
        const below = coveredFreqs.filter((f) => f < cutoff).length;
        threshSub = {
            kind: 'observed',
            value: below / coveredTokens,
            threshold: cutoff,
            thresholdType: 'reference-percentile',
            thresholdPercentile: threshPct,
            belowCount: below,
            denominator: coveredTokens,
            reason: null,
        };
    } else if (freqThresh !== null) {
        const below = coveredFreqs.filter((f) => f < freqThresh).length;
        threshSub = {
            kind: 'observed',
            value: below / coveredTokens,
            threshold: freqThresh,
            thresholdType: 'frequency-threshold',
            thresholdPercentile: null,
            belowCount: below,
            denominator: coveredTokens,
            reason: null,
        };
    } else {
        threshSub = {
            kind: 'N/A',
            value: null,
            reason: 'No reference threshold or percentile supplied',
        };
    }

    return {
        ...base,
        kind: 'observed',
        value: meanLog10,
        reason: null,
        coverage: tokCov,
        tokenCoverage: tokCov,
        oovRate,
        typeCoverage: typCov,
        meanLog10Frequency: meanLog10,
        meanLnFrequency: meanLn,
        meanZipfFrequency: zipfSub,
        shareBelowThreshold: threshSub,
        meanAgeOfAcquisition: aoaSub('No tokens supplied'),
    };
}
export const lexical_sophistication = lexicalSophistication;

function summarizeDictionDimension(labels) {
    const counts = new Map();
    let classified = 0;
    let ambiguous = 0;
    let unclassified = 0;
    for (const label of labels) {
        if (label === null) {
            unclassified += 1;
        } else if (label === 'ambiguous') {
            ambiguous += 1;
        } else {
            classified += 1;
            counts.set(label, (counts.get(label) ?? 0) + 1);
        }
    }
    const orderedCounts = {};
    const fractions = {};
    for (const key of Array.from(counts.keys()).sort()) {
        const count = counts.get(key);
        orderedCounts[key] = count;
        fractions[key] = count / classified;
    }
    return {
        counts: orderedCounts,
        fractions,
        classifiedCount: classified,
        ambiguousCount: ambiguous,
        unclassifiedCount: unclassified,
    };
}

/** Summarize lexical stratum (etymology) and register/era/concreteness diction annotations. */
export function dictionProfile(tokens, options = {}) {
    if (!Array.isArray(tokens)) {
        throw new TypeError('Expected a list of token dictionaries');
    }
    if (!isPlainMapObject(options)) {
        throw new TypeError('Options must be an object');
    }
    const { provenance = null } = options;
    let cleanProvenance = null;
    if (provenance !== null && provenance !== undefined) {
        if (typeof provenance !== 'string' || provenance.trim() === '') {
            throw new RangeError('provenance must be a nonempty string when provided');
        }
        cleanProvenance = provenance.trim();
    }

    const stratumTokCounts = new Map();
    let classifiedTok = 0;
    let ambiguousTok = 0;
    let unclassifiedTok = 0;

    const typeStrata = new Map();
    const typeAmbiguous = new Map();
    const registers = [];
    const eras = [];
    const concretenessVals = [];

    for (const item of tokens) {
        if (!isPlainMapObject(item)) {
            throw new TypeError('Each token entry must be a dictionary');
        }
        const tok = item.token;
        if (typeof tok !== 'string' || !tok) {
            throw new RangeError('Each token entry requires a nonempty string token');
        }
        const ambiguous = item.ambiguous === undefined ? false : item.ambiguous;
        if (typeof ambiguous !== 'boolean') {
            throw new TypeError('Token ambiguous flag must be a boolean');
        }

        const optLabel = (field) => {
            const val = item[field];
            if (val === undefined || val === null) {
                return null;
            }
            if (typeof val !== 'string' || val.trim() === '') {
                throw new RangeError(`Token ${field} must be a nonempty string or null`);
            }
            return val.trim();
        };

        const stratum = optLabel('stratum');
        registers.push(optLabel('register'));
        eras.push(optLabel('era'));
        concretenessVals.push(optLabel('concreteness'));

        if (!typeStrata.has(tok)) {
            typeStrata.set(tok, new Set());
            typeAmbiguous.set(tok, false);
        }

        if (ambiguous || stratum === 'ambiguous') {
            ambiguousTok += 1;
            typeAmbiguous.set(tok, true);
        } else if (stratum !== null) {
            classifiedTok += 1;
            stratumTokCounts.set(stratum, (stratumTokCounts.get(stratum) ?? 0) + 1);
            typeStrata.get(tok).add(stratum);
        } else {
            unclassifiedTok += 1;
        }
    }

    const stratumTypCounts = new Map();
    let classifiedTyp = 0;
    let ambiguousTyp = 0;
    let unclassifiedTyp = 0;
    for (const [tok, strata] of typeStrata.entries()) {
        if (typeAmbiguous.get(tok) || strata.size > 1) {
            ambiguousTyp += 1;
        } else if (strata.size === 1) {
            classifiedTyp += 1;
            const [label] = strata;
            stratumTypCounts.set(label, (stratumTypCounts.get(label) ?? 0) + 1);
        } else {
            unclassifiedTyp += 1;
        }
    }

    const nTokens = tokens.length;
    const nTypes = typeStrata.size;
    const ordTokCounts = {};
    const tokFractions = {};
    for (const key of Array.from(stratumTokCounts.keys()).sort()) {
        const count = stratumTokCounts.get(key);
        ordTokCounts[key] = count;
        tokFractions[key] = count / classifiedTok;
    }
    const ordTypCounts = {};
    const typFractions = {};
    for (const key of Array.from(stratumTypCounts.keys()).sort()) {
        const count = stratumTypCounts.get(key);
        ordTypCounts[key] = count;
        typFractions[key] = count / classifiedTyp;
    }
    const tokCov = nTokens > 0 ? classifiedTok / nTokens : null;
    const typCov = nTypes > 0 ? classifiedTyp / nTypes : null;

    let kind;
    let value;
    let reason;
    if (classifiedTok === 0) {
        kind = 'unavailable';
        value = null;
        reason =
            nTokens === 0 ? 'No tokens supplied' : 'No non-ambiguous stratum-classified tokens';
    } else {
        kind = 'observed';
        value = tokFractions;
        reason = null;
    }

    return {
        kind,
        value,
        reason,
        tokenCount: nTokens,
        typeCount: nTypes,
        classifiedTokenCount: classifiedTok,
        ambiguousTokenCount: ambiguousTok,
        unclassifiedTokenCount: unclassifiedTok,
        classifiedTypeCount: classifiedTyp,
        ambiguousTypeCount: ambiguousTyp,
        unclassifiedTypeCount: unclassifiedTyp,
        tokenCoverage: tokCov,
        typeCoverage: typCov,
        coverage: tokCov,
        numerator: classifiedTok,
        denominator: nTokens,
        unit: 'stratum-fraction',
        stratumTokenCounts: ordTokCounts,
        stratumTokenFractions: tokFractions,
        stratumTypeCounts: ordTypCounts,
        stratumTypeFractions: typFractions,
        registerSummary: summarizeDictionDimension(registers),
        eraSummary: summarizeDictionDimension(eras),
        concretenessSummary: summarizeDictionDimension(concretenessVals),
        ambiguousPreservedSeparately: true,
        provenance: cleanProvenance,
        formulaVersion: '1.0',
    };
}
export const diction_profile = dictionProfile;
