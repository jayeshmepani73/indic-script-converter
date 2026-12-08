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
