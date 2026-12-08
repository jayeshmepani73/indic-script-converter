import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
    IastToDevanagariOptions,
    TransliterationResult,
    chrf,
    cooccurrenceLocalMove,
    cooccurrenceLouvain,
    cooccurrenceLouvainNullComparison,
    cooccurrenceModularity,
    corpusBleu,
    evaluateBoundaryArrangements,
    evaluateConstraintMatrix,
    hindiHrs,
    indicReadability,
    jensenShannonDivergenceFromProbabilities,
    ngramStatistics,
    probabilityCalibration,
    rougeL,
    rougeLBestReference,
    rougeLJackknife,
    rougeLPooledRecall,
    selfBleu,
    toAnalysisEvidence,
    toDevanagari,
    toGujarati,
    toHunterianFromGujaratiResult,
    toPlainEnglish,
    toPlainEnglishFromDevanagariResult,
    validateScalarSpanPartition,
} from '../src/index.js';

function assertCloseOrEq(actual, expected, label = '') {
    if (Array.isArray(expected)) {
        assert.ok(Array.isArray(actual) && actual.length === expected.length, label);
        expected.forEach((v, i) => assertCloseOrEq(actual[i], v, `${label}[${i}]`));
    } else if (expected !== null && typeof expected === 'object') {
        assert.ok(actual !== null && typeof actual === 'object' && !Array.isArray(actual), label);
        assert.deepEqual(Object.keys(actual).sort(), Object.keys(expected).sort(), label);
        for (const [k, v] of Object.entries(expected)) {
            assertCloseOrEq(actual[k], v, `${label}.${k}`);
        }
    } else if (typeof expected === 'number' && !Number.isInteger(expected)) {
        assert.equal(typeof actual, 'number', label);
        assert.ok(Math.abs(actual - expected) <= 1e-12, `${label}: ${actual} vs ${expected}`);
    } else {
        assert.equal(actual, expected, label);
    }
}

test('pure-code closures match shared vectors', () => {
    const data = JSON.parse(
        readFileSync(new URL('./pure-code-closures.json', import.meta.url), 'utf8'),
    );

    const rl = data.rougeLVariants;
    assertCloseOrEq(
        rougeLBestReference(rl.candidate, rl.references, rl.beta),
        rl.best,
        'rougeL.best',
    );
    assertCloseOrEq(
        rougeLPooledRecall(rl.candidate, rl.references, rl.beta),
        rl.pooled,
        'rougeL.pooled',
    );
    assertCloseOrEq(
        rougeLJackknife(rl.candidate, rl.references, rl.beta),
        rl.jackknife,
        'rougeL.jackknife',
    );
    assertCloseOrEq(
        rougeLJackknife(['a', 'b'], [['a', 'b']], 1),
        rl.singleRefUnavailable,
        'rougeL.singleRefUnavailable',
    );
    assertCloseOrEq(rougeLBestReference(['a', 'b'], [], 1), rl.emptyRefs, 'rougeL.emptyRefs');

    const sm = data.smoothing;
    assertCloseOrEq(
        corpusBleu([['a', 'b', 'c']], [[['a', 'd', 'c']]], 3, 'floor', 0.1),
        sm.bleuFloor,
        'smoothing.bleuFloor',
    );
    assertCloseOrEq(
        corpusBleu([['a', 'b', 'c']], [[['a', 'd', 'c']]], 3, 'add-one'),
        sm.bleuAddOne,
        'smoothing.bleuAddOne',
    );
    assertCloseOrEq(
        corpusBleu([['a', 'b', 'c']], [[['a', 'd', 'c']]], 3, 'exponential'),
        sm.bleuExponential,
        'smoothing.bleuExponential',
    );
    assertCloseOrEq(
        selfBleu(
            [
                ['a', 'b', 'c'],
                ['a', 'd', 'c'],
            ],
            3,
            'floor',
            0.2,
        ),
        sm.selfBleuFloor,
        'smoothing.selfBleuFloor',
    );
    assertCloseOrEq(
        chrf(['a', 'b', 'c'], ['a', 'd', 'c'], 3, 2, 'floor', 0.1),
        sm.chrfFloor,
        'smoothing.chrfFloor',
    );
    assertCloseOrEq(
        chrf(['a', 'b', 'c'], ['a', 'd', 'c'], 3, 2, 'add-one'),
        sm.chrfAddOne,
        'smoothing.chrfAddOne',
    );
    assertCloseOrEq(
        chrf(['a', 'b', 'c'], ['a', 'd', 'c'], 3, 2, 'laplace'),
        sm.chrfLaplace,
        'smoothing.chrfLaplace',
    );

    const jsd = data.jsdProbabilities;
    assertCloseOrEq(
        jensenShannonDivergenceFromProbabilities([0.25, 0.75], [0.25, 0.75]),
        jsd.identical,
        'jsd.identical',
    );
    assertCloseOrEq(
        jensenShannonDivergenceFromProbabilities([1, 0], [0, 1]),
        jsd.disjoint,
        'jsd.disjoint',
    );
    assertCloseOrEq(
        jensenShannonDivergenceFromProbabilities([0.7, 0.2, 0.1], [0.1, 0.4, 0.5]),
        jsd.asymmetric,
        'jsd.asymmetric',
    );
    assertCloseOrEq(jensenShannonDivergenceFromProbabilities([], []), jsd.empty, 'jsd.empty');

    const lv = data.louvainResolutionAndNull;
    const units = lv.units;
    assertCloseOrEq(
        cooccurrenceModularity(units, 1, [0, 0, 1, 1], 0.5),
        lv.modLowRes,
        'louvain.modLowRes',
    );
    assertCloseOrEq(
        cooccurrenceModularity(units, 1, [0, 0, 1, 1], 1.5),
        lv.modHighRes,
        'louvain.modHighRes',
    );
    assertCloseOrEq(
        cooccurrenceLocalMove(units, 1, 5, 1.5),
        lv.localMoveHighRes,
        'louvain.localMoveHighRes',
    );
    assertCloseOrEq(
        cooccurrenceLouvain(units, 1, 5, 3, 1.5),
        lv.louvainHighRes,
        'louvain.louvainHighRes',
    );
    assertCloseOrEq(
        cooccurrenceLouvainNullComparison(units, 1, 5, 3, 1, 15, 7, 'configuration-model'),
        lv.nullConfigModel,
        'louvain.nullConfigModel',
    );
    assertCloseOrEq(
        cooccurrenceLouvainNullComparison(units, 1, 5, 3, 1, 15, 7, 'sequence-permutation'),
        lv.nullSeqPerm,
        'louvain.nullSeqPerm',
    );
    assertCloseOrEq(
        cooccurrenceLouvainNullComparison(['a'], 1, 5, 3, 1, 5, 1),
        lv.nullUnavailable,
        'louvain.nullUnavailable',
    );

    const ca = data.constraintsArrangements;
    assertCloseOrEq(
        evaluateBoundaryArrangements(['a', 'b', 'c', 'd'], {
            minSegmentLength: 1,
            maxSegmentLength: 2,
            requiredBoundaries: [2],
            forbiddenBoundaries: [1],
            includeArrangements: true,
        }),
        ca.enumBoundary,
        'constraints.enumBoundary',
    );
    assertCloseOrEq(
        evaluateBoundaryArrangements(['k', 'a', 'm', 'a'], {
            allowedSegments: [
                ['k', 'a'],
                ['m', 'a'],
                ['k', 'a', 'm', 'a'],
            ],
            includeArrangements: true,
        }),
        ca.allowedSegments,
        'constraints.allowedSegments',
    );
    assertCloseOrEq(
        evaluateBoundaryArrangements(['a', 'b', 'c'], {
            requiredBoundaries: [1],
            forbiddenBoundaries: [1],
            includeArrangements: true,
        }),
        ca.infeasible,
        'constraints.infeasible',
    );
    assertCloseOrEq(evaluateBoundaryArrangements([]), ca.empty, 'constraints.empty');
    assertCloseOrEq(
        evaluateConstraintMatrix([
            [true, true],
            [true, false],
            [false, true],
            [true, true],
        ]),
        ca.matrix,
        'constraints.matrix',
    );
    assertCloseOrEq(evaluateConstraintMatrix([]), ca.matrixEmpty, 'constraints.matrixEmpty');
});

test('TransliterationResult scalarSpans and toAnalysisEvidence adaptation', () => {
    const envelopes = [
        toDevanagari('Kṛṣṇa ā́tman ḷa'),
        toDevanagari('Kṛṣṇa', {
            options: new IastToDevanagariOptions({ embedExactSourceMetadata: true }),
        }),
        toGujarati('Kṛṣṇa namaste'),
        toPlainEnglish('Kṛṣṇa namaste'),
        toPlainEnglishFromDevanagariResult('कमल खिलता है'),
        toHunterianFromGujaratiResult('નમસ્તે દુનિયા'),
        toDevanagari(''),
    ];
    for (const env of envelopes) {
        assert.ok(Array.isArray(env.scalarSpans));
        const part = validateScalarSpanPartition(env.original, env.rendered, env.scalarSpans);
        assert.equal(part.valid, true);
        const rt = TransliterationResult.fromJson(env.toJson());
        assert.deepEqual(rt.scalarSpans, env.scalarSpans);
    }

    assert.equal(envelopes[0].scalarSpans.length, 5);
    assert.equal(envelopes[1].scalarSpans.length, 2);
    assert.equal(envelopes[1].scalarSpans[1][0], envelopes[1].scalarSpans[1][1]);
    assert.deepEqual(envelopes[6].scalarSpans, []);

    const ng = toAnalysisEvidence(ngramStatistics(['a', 'b', 'a'], 1), { profile: 'test' });
    assert.equal(ng.kind, 'observed');
    assert.equal(ng.numerator, 2);
    assert.equal(ng.denominator, 3);

    const cal = toAnalysisEvidence(probabilityCalibration([true, false], [0.9, 0.1], 2));
    assert.equal(cal.kind, 'observed');
    assert.ok(Math.abs(cal.value - 0.1) <= 1e-12);

    assert.equal(
        toAnalysisEvidence(cooccurrenceLouvain(['a', 'b', 'a', 'b'], 1, 5, 3)).kind,
        'observed',
    );
    const hrsEv = toAnalysisEvidence(hindiHrs('यह सरल वाक्य है।', 'hindi'));
    assert.equal(hrsEv.kind, 'observed');
    assert.equal(hrsEv.profile, 'hindi');
    const irEv = toAnalysisEvidence(indicReadability('यह सरल वाक्य है।', 'hindi'));
    assert.equal(irEv.kind, 'observed');
    assert.equal(irEv.profile, 'hi');
    const rlEv = toAnalysisEvidence(rougeL(['a', 'b'], ['a', 'c']));
    assert.equal(rlEv.kind, 'observed');
    assert.ok(Math.abs(rlEv.value - 0.5) <= 1e-12);

    assert.throws(() => corpusBleu([['a']], [[['a']]], 1, 'bad'), RangeError);
    assert.throws(() => chrf(['a'], ['a'], 1, 2, 'exponential'), RangeError);
    assert.throws(
        () => jensenShannonDivergenceFromProbabilities([0.4, 0.4], [0.5, 0.5]),
        RangeError,
    );
    assert.throws(() => cooccurrenceLouvain(['a', 'b'], 1, 5, 3, 0), RangeError);
    assert.throws(
        () => cooccurrenceLouvainNullComparison(['a', 'b'], 1, 5, 3, 1, 5, 1, 'bad'),
        RangeError,
    );
    assert.throws(
        () => evaluateBoundaryArrangements(['a', 'b'], { requiredBoundaries: [2] }),
        RangeError,
    );
    assert.throws(() => evaluateConstraintMatrix([[true], [true, false]]), RangeError);
});
