import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
    automatedReadabilityIndex,
    clusterBootstrap,
    codeSwitchRate,
    colemanLiauIndex,
    fleschKincaidGrade,
    fleschReadingEase,
    gunningFogIndex,
    heapsLawFit,
    intraclassCorrelation,
    lexicalDensity,
    logRatio,
    multiclassClassificationMetrics,
    pairedPermutationTest,
    probabilityCalibration,
    rougeL,
    smogIndex,
    vocD,
    zipfLawFit,
} from '../src/index.js';

function load(name) {
    return JSON.parse(readFileSync(new URL(`./${name}`, import.meta.url), 'utf8'));
}

function approx(actual, expected, tol = 1e-12) {
    if (expected === null) {
        assert.equal(actual, null);
    } else {
        assert.ok(Math.abs(actual - expected) <= tol, `${actual} !== ${expected}`);
    }
}

test('ICC shared cases', () => {
    for (const c of load('intraclass-correlation.json')) {
        const r = intraclassCorrelation(c.ratings, c.form);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.reason, e.reason);
        assert.equal(r.targetCount, e.targetCount);
        assert.equal(r.raterCount, e.raterCount);
        for (const k of ['value', 'msb', 'msw', 'msj', 'mse']) approx(r[k], e[k]);
    }
    assert.throws(() =>
        intraclassCorrelation(
            [
                [1, 2],
                [3, 4],
            ],
            'bad',
        ),
    );
    assert.throws(() => intraclassCorrelation([[1, 2], [3]], 'icc2_1'));
});

test('Probability calibration shared cases', () => {
    for (const c of load('probability-calibration.json')) {
        const r = probabilityCalibration(c.expected, c.probabilities, c.numBins);
        const e = c.result;
        assert.equal(r.kind, e.kind);
        assert.equal(r.reason, e.reason);
        assert.equal(r.evaluatedItems, e.evaluatedItems);
        for (const k of [
            'value',
            'ece',
            'mce',
            'brierScore',
            'meanProbability',
            'empiricalRate',
            'calibrationInTheLarge',
        ]) {
            approx(r[k], e[k]);
        }
        assert.equal(r.bins.length, e.bins.length);
        for (let i = 0; i < r.bins.length; i += 1) {
            assert.equal(r.bins[i].count, e.bins[i].count);
            approx(r.bins[i].meanProbability, e.bins[i].meanProbability);
            approx(r.bins[i].empiricalRate, e.bins[i].empiricalRate);
            approx(r.bins[i].gap, e.bins[i].gap);
        }
    }
    assert.throws(() => probabilityCalibration([true], [1.5]));
    assert.throws(() => probabilityCalibration([true], [0.5], 0));
});

test('Inference resampling shared cases', () => {
    const data = load('inference-resampling.json');
    for (const c of data.pairedPermutation) {
        const r = pairedPermutationTest(c.differences, c.iterations, c.seed, c.alternative);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.extremeCount, e.extremeCount);
        approx(r.value, e.value);
        approx(r.observedSum, e.observedSum);
    }
    for (const c of data.clusterBootstrap) {
        const r = clusterBootstrap(c.clusters, c.iterations, c.seed, c.confidenceLevel);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.clusterCount, e.clusterCount);
        assert.equal(r.observationCount, e.observationCount);
        for (const k of ['value', 'lower', 'upper', 'standardError']) approx(r[k], e[k]);
    }
    assert.throws(() => pairedPermutationTest([], 10, 1, 'bad'));
    assert.throws(() => clusterBootstrap([[]]));
});

test('Latin readability shared cases', () => {
    const fnMap = {
        flesch_kincaid_grade: fleschKincaidGrade,
        flesch_reading_ease: fleschReadingEase,
        gunning_fog_index: gunningFogIndex,
        coleman_liau_index: colemanLiauIndex,
        automated_readability_index: automatedReadabilityIndex,
        smog_index: smogIndex,
    };
    for (const c of load('latin-readability.json')) {
        const r = fnMap[c.fn](...c.args);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.reason, e.reason);
        approx(r.value, e.value);
    }
    assert.throws(() => gunningFogIndex(5, 1, 6));
    assert.throws(() => fleschKincaidGrade(-1, 1, 1));
});

test('Log ratio shared cases', () => {
    for (const c of load('log-ratio.json')) {
        const r = logRatio(c.countA, c.totalA, c.countB, c.totalB, c.smoothing);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.reason, e.reason);
        approx(r.value, e.value);
    }
    assert.throws(() => logRatio(5, 4, 1, 2));
});

test('Lexical scaling shared cases', () => {
    const data = load('lexical-scaling.json');
    for (const c of data.zipf) {
        const r = zipfLawFit(c.frequencies);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        for (const k of ['value', 'exponentS', 'constantC', 'rSquared', 'rmse']) approx(r[k], e[k]);
    }
    for (const c of data.heaps) {
        const r = heapsLawFit(c.tokenCounts, c.typeCounts);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        for (const k of ['value', 'beta', 'constantK', 'rSquared', 'rmse']) approx(r[k], e[k]);
    }
    for (const c of data.vocD) {
        const r = vocD(c.tokens, c.seed, c.trials, c.sampleSizes);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.reason, e.reason);
        approx(r.value, e.value, 1e-9);
        approx(r.sse, e.sse, 1e-11);
    }
    assert.throws(() => zipfLawFit([0, 2]));
    assert.throws(() => heapsLawFit([10, 20], [11, 15]));
    assert.throws(() => vocD(['a', 'b'], 0));
});

test('Code switching shared cases', () => {
    for (const c of load('code-switching.json')) {
        const r = codeSwitchRate(c.tokens);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.languageSwitches, e.languageSwitches);
        assert.equal(r.scriptTransitions, e.scriptTransitions);
        approx(r.value, e.value);
        approx(r.scriptTransitionRate, e.scriptTransitionRate);
    }
    assert.throws(() => codeSwitchRate([{ language: '', script: 'Deva' }]));
});

test('Lexical density shared cases', () => {
    for (const c of load('lexical-density.json')) {
        const r = lexicalDensity(c.lexicalCount, c.totalCount);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.reason, e.reason);
        assert.equal(r.numerator, e.numerator);
        assert.equal(r.denominator, e.denominator);
        for (const k of ['value', 'proportion', 'percentage']) approx(r[k], e[k]);
    }
    assert.throws(() => lexicalDensity(5, 4));
});

test('Multiclass classification shared cases', () => {
    for (const c of load('multiclass-classification.json')) {
        const r = multiclassClassificationMetrics(c.expected, c.predicted, c.labels);
        const e = c.result;
        assert.deepEqual(r.matrix, e.matrix);
        assert.equal(r.classCount, e.classCount);
        assert.equal(r.totalCount, e.totalCount);
        assert.equal(r.correctCount, e.correctCount);
        assert.equal(r.totalItems, e.totalItems);
        assert.equal(r.evaluatedItems, e.evaluatedItems);
        assert.equal(r.excludedItems, e.excludedItems);
        approx(r.coverage, e.coverage);
        assert.equal(r.microF1.kind, e.microF1Kind);
        approx(r.microF1.value, e.microF1);
        assert.equal(r.macroF1.kind, e.macroF1Kind);
        approx(r.macroF1.value, e.macroF1);
    }
    assert.throws(() => multiclassClassificationMetrics(['c'], ['a'], ['a', 'b']));
});

test('ROUGE-L shared cases', () => {
    for (const c of load('rouge-l.json')) {
        const r = rougeL(c.candidate, c.reference, c.beta);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.reason, e.reason);
        assert.equal(r.lcsLength, e.lcsLength);
        for (const k of ['value', 'precision', 'recall', 'fBeta']) approx(r[k], e[k]);
    }
    assert.throws(() => rougeL(['a'], ['a'], 0));
});
