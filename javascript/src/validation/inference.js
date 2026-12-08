const M1 = 2147483563;
const A1 = 40014;
const Q1 = 53668;
const R1 = 12211;

const M2 = 2147483399;
const A2 = 40692;
const Q2 = 52774;
const R2 = 3791;

const Z_MAX = 2147483562;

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

    nextBit() {
        return this.nextInt() & 1;
    }
}

const LABELS = {
    'two-sided': 'two-sided absolute sum',
    greater: 'greater signed sum',
    less: 'less signed sum',
};

/** Deterministic Monte Carlo paired sign-flip permutation test. */
export function pairedPermutationTest(
    differences,
    iterations = 10000,
    seed = 1,
    alternative = 'two-sided',
) {
    if (!Object.hasOwn(LABELS, alternative)) {
        throw new RangeError('Unknown alternative');
    }
    if (!Array.isArray(differences)) {
        throw new TypeError('Expected an array of finite numeric paired differences');
    }
    if (differences.some((d) => typeof d !== 'number' || !Number.isFinite(d))) {
        throw new RangeError('Differences must be finite numbers');
    }
    if (!Number.isSafeInteger(iterations) || iterations < 1 || iterations > 1000000) {
        throw new RangeError('Iterations must be an integer in [1, 1000000]');
    }
    if (!Number.isSafeInteger(seed) || seed < 1 || seed > Z_MAX) {
        throw new RangeError('Seed must be an integer in [1, 2147483562]');
    }
    const n = differences.length;
    const base = {
        pairCount: n,
        iterations,
        seed,
        alternative: LABELS[alternative],
        method: 'monte carlo paired sign flips',
        pValueFormula: '(extremeCount + 1) / (iterations + 1)',
    };
    if (!n) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'No paired differences',
            observedSum: null,
            extremeCount: 0,
        };
    }
    const vals = differences.map((d) => (d === 0 ? 0 : d));
    let observed = 0;
    for (const d of vals) observed += d;
    if (!Number.isFinite(observed)) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Paired difference sum exceeds finite numeric range',
            observedSum: null,
            extremeCount: 0,
        };
    }
    const rng = new LecuyerRng(seed);
    let extreme = 0;
    for (let it = 0; it < iterations; it += 1) {
        let total = 0;
        for (let i = 0; i < n; i += 1) {
            total += rng.nextBit() ? vals[i] : -vals[i];
        }
        if (!Number.isFinite(total)) {
            return {
                ...base,
                kind: 'unavailable',
                value: null,
                reason: 'Permuted sum exceeds finite numeric range',
                observedSum: observed,
                extremeCount: 0,
            };
        }
        if (alternative === 'two-sided') {
            if (Math.abs(total) >= Math.abs(observed)) extreme += 1;
        } else if (alternative === 'greater') {
            if (total >= observed) extreme += 1;
        } else if (total <= observed) {
            extreme += 1;
        }
    }
    return {
        ...base,
        kind: 'observed',
        value: (extreme + 1) / (iterations + 1),
        reason: null,
        observedSum: observed,
        extremeCount: extreme,
    };
}
export const paired_permutation_test = pairedPermutationTest;

function quantile(sortedValues, p) {
    const h = (sortedValues.length - 1) * p;
    const lo = Math.floor(h);
    const hi = Math.ceil(h);
    const frac = h - lo;
    const a = sortedValues[lo];
    const b = sortedValues[hi];
    if (a === b) return a;
    return a * (1 - frac) + b * frac;
}

/** Cluster-level percentile bootstrap confidence interval for the grand mean. */
export function clusterBootstrap(clusters, iterations = 2000, seed = 1, confidenceLevel = 0.95) {
    if (!Array.isArray(clusters)) {
        throw new TypeError('Clusters must be an array of observation arrays');
    }
    for (const cluster of clusters) {
        if (!Array.isArray(cluster)) {
            throw new TypeError('Each cluster must be an array of finite numbers');
        }
        if (!cluster.length) {
            throw new RangeError('Clusters must be nonempty');
        }
        if (cluster.some((x) => typeof x !== 'number' || !Number.isFinite(x))) {
            throw new RangeError('Observations must be finite numbers');
        }
    }
    if (!Number.isSafeInteger(iterations) || iterations < 1 || iterations > 100000) {
        throw new RangeError('Iterations must be an integer in [1, 100000]');
    }
    if (!Number.isSafeInteger(seed) || seed < 1 || seed > Z_MAX) {
        throw new RangeError('Seed must be an integer in [1, 2147483562]');
    }
    if (
        typeof confidenceLevel !== 'number' ||
        !Number.isFinite(confidenceLevel) ||
        confidenceLevel <= 0 ||
        confidenceLevel >= 1
    ) {
        throw new RangeError('Confidence level must be a finite number strictly in (0, 1)');
    }
    const cCount = clusters.length;
    const obsCount = clusters.reduce((sum, c) => sum + c.length, 0);
    const base = {
        clusterCount: cCount,
        observationCount: obsCount,
        iterations,
        seed,
        confidenceLevel,
        method: 'cluster percentile bootstrap',
        unit: 'observation',
    };
    if (cCount < 2) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'At least two clusters are required',
            lower: null,
            upper: null,
            standardError: null,
        };
    }
    const origin = clusters[0][0];
    const clusterSums = [];
    const clusterLens = [];
    let totalShifted = 0;
    for (const cluster of clusters) {
        let s = 0;
        for (const x of cluster) s += x - origin;
        if (!Number.isFinite(s)) {
            return {
                ...base,
                kind: 'unavailable',
                value: null,
                reason: 'Observations exceed finite arithmetic range',
                lower: null,
                upper: null,
                standardError: null,
            };
        }
        clusterSums.push(s);
        clusterLens.push(cluster.length);
        totalShifted += s;
    }
    const pointEstimate = origin + totalShifted / obsCount;
    if (!Number.isFinite(pointEstimate)) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Mean exceeds finite numeric range',
            lower: null,
            upper: null,
            standardError: null,
        };
    }
    const rng = new LecuyerRng(seed);
    const replicates = [];
    for (let it = 0; it < iterations; it += 1) {
        let bootSum = 0;
        let bootN = 0;
        for (let c = 0; c < cCount; c += 1) {
            const idx = rng.nextBelow(cCount);
            bootSum += clusterSums[idx];
            bootN += clusterLens[idx];
        }
        const rep = origin + bootSum / bootN;
        if (!Number.isFinite(rep)) {
            return {
                ...base,
                kind: 'unavailable',
                value: null,
                reason: 'Bootstrap replicate exceeds finite numeric range',
                lower: null,
                upper: null,
                standardError: null,
            };
        }
        replicates.push(rep);
    }
    replicates.sort((a, b) => a - b);
    const alpha = 1 - confidenceLevel;
    const lower = quantile(replicates, alpha / 2);
    const upper = quantile(replicates, 1 - alpha / 2);
    let se = 0;
    if (iterations > 1) {
        const repOrigin = replicates[0];
        const repMeanShift = replicates.reduce((acc, r) => acc + (r - repOrigin), 0) / iterations;
        const ss = replicates.reduce((acc, r) => acc + (r - repOrigin - repMeanShift) ** 2, 0);
        se = Math.sqrt(ss / (iterations - 1));
    }
    return {
        ...base,
        kind: 'observed',
        value: pointEstimate,
        reason: null,
        lower,
        upper,
        standardError: se,
    };
}
export const cluster_bootstrap = clusterBootstrap;
