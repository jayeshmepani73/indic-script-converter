import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

import {
    brahmicToIpa,
    buildAnalysisEvidence,
    composeScalarSpans,
    convertWithProtectedSpans,
    getProfile,
    inspectAccessibilityMetadata,
    inspectAtomicGroups,
    inspectIpa,
    inspectMorphologyMarkers,
    inspectNormalizationLayers,
    inspectScriptTraps,
    inspectSonority,
    listProfiles,
    parseProtectedSpans,
    resolveLatinCollision,
    splitSanskritSandhi,
} from '../src/index.js';

const data = JSON.parse(
    readFileSync(new URL('./phonology-and-catalog.json', import.meta.url), 'utf8'),
);

test('Phonology, span composition, protection, accessibility, and catalog shared cases', () => {
    assert.deepEqual(
        buildAnalysisEvidence({
            kind: 'observed',
            value: 0.875,
            unit: 'matra-ratio',
            numerator: 7,
            denominator: 8,
            coverage: 1,
            profile: 'sanskrit',
            formulaVersion: '1.0',
            provenance: 'Pingala / Paninian',
        }),
        data.evidence[0],
    );
    assert.deepEqual(
        buildAnalysisEvidence({
            kind: 'unavailable',
            value: null,
            reason: 'No dictionary evidence',
            unit: 'item',
            coverage: 0,
        }),
        data.evidence[1],
    );

    assert.deepEqual(
        composeScalarSpans(
            'abc',
            'axby',
            [
                [0, 1, 0, 2],
                [1, 2, 2, 3],
                [2, 3, 3, 4],
            ],
            'AXBYZ',
            [
                [0, 2, 0, 2],
                [2, 3, 2, 3],
                [3, 4, 3, 5],
            ],
        ),
        data.composeSpans[0],
    );
    assert.deepEqual(
        composeScalarSpans(
            'abc',
            'ac',
            [
                [0, 1, 0, 1],
                [1, 2, 1, 1],
                [2, 3, 1, 2],
            ],
            'aZc',
            [
                [0, 1, 0, 1],
                [1, 1, 1, 2],
                [1, 2, 2, 3],
            ],
        ),
        data.composeSpans[1],
    );

    for (const c of data.normalizationLayers) {
        assert.deepEqual(inspectNormalizationLayers(c.original, c.form), c);
    }

    for (const c of data.atomicGroups) {
        assert.deepEqual(inspectAtomicGroups(c.original), c);
    }

    assert.deepEqual(parseProtectedSpans(data.protectedSpans[0].original), data.protectedSpans[0]);
    assert.deepEqual(parseProtectedSpans(data.protectedSpans[1].original), data.protectedSpans[1]);
    assert.deepEqual(
        convertWithProtectedSpans(data.protectedSpans[2].original, 'deva_to_latn_iast'),
        data.protectedSpans[2],
    );
    assert.deepEqual(
        convertWithProtectedSpans(data.protectedSpans[3].original, 'deva_to_latn_iast', {
            protectedRanges: [[7, 11]],
        }),
        data.protectedSpans[3],
    );

    for (const c of data.accessibility) {
        assert.deepEqual(inspectAccessibilityMetadata(c.original, c.declaredLanguage), c);
    }

    for (const c of data.ipa) {
        const r = inspectIpa(c.original);
        assert.equal(r.status, c.status);
        assert.equal(r.notation, c.notation);
        assert.deepEqual(r.segments, c.segments);
        assert.equal(r.vowelToConsonantRatio, c.vowelToConsonantRatio);
        if (c.phonemeEntropyBits === null) assert.equal(r.phonemeEntropyBits, null);
        else assert.ok(Math.abs(r.phonemeEntropyBits - c.phonemeEntropyBits) <= 1e-12);
    }

    assert.deepEqual(
        inspectSonority([
            ['p', 'ɾ', 'eː', 'm'],
            ['k', 'ə'],
            ['m', 'ə', 'l'],
        ]),
        data.sonority[0],
    );
    assert.deepEqual(
        inspectSonority([
            ['s', 't', 'a'],
            ['k', '?'],
        ]),
        data.sonority[1],
    );

    for (const c of data.g2p) {
        assert.deepEqual(brahmicToIpa(c.original, c.language, c.schwaPolicy), c);
    }

    const lp = listProfiles();
    assert.equal(lp.profileCount, data.profiles.summary.profileCount);
    assert.equal(lp.curatedCount, data.profiles.summary.curatedCount);
    assert.equal(lp.uncuratedCount, data.profiles.summary.uncuratedCount);
    for (const c of data.profiles.lookup) {
        assert.deepEqual(getProfile(c.id), c);
    }

    for (const c of data.scriptTraps) {
        assert.deepEqual(inspectScriptTraps(c.original), c);
    }

    for (const c of data.latinCollisions) {
        assert.deepEqual(resolveLatinCollision(c.token, c.scheme), c);
    }

    for (const c of data.sandhi) {
        assert.deepEqual(splitSanskritSandhi(c.original), c);
    }

    for (const c of data.morphology) {
        assert.deepEqual(inspectMorphologyMarkers(c.original, c.language), c);
    }
});

test('Phonology and catalog unavailable/validation edges', () => {
    const bad = '\ud800';
    assert.equal(inspectNormalizationLayers(bad).status, 'unavailable');
    assert.equal(inspectAtomicGroups(bad).status, 'unavailable');
    assert.equal(parseProtectedSpans(bad).status, 'unavailable');
    assert.equal(convertWithProtectedSpans(bad, 'deva_to_latn_iast').status, 'unavailable');
    assert.equal(inspectAccessibilityMetadata(bad).status, 'unavailable');
    assert.equal(inspectIpa(bad).status, 'unavailable');
    assert.equal(brahmicToIpa(bad).status, 'unavailable');
    assert.equal(inspectScriptTraps(bad).status, 'unavailable');
    assert.equal(splitSanskritSandhi(bad).status, 'unavailable');
    assert.equal(inspectMorphologyMarkers(bad).status, 'unavailable');
    assert.throws(() => inspectNormalizationLayers('abc', 'NFKC'), RangeError);
    assert.throws(() => buildAnalysisEvidence({ kind: 'observed', value: null }), RangeError);
    assert.throws(() => convertWithProtectedSpans('abc', 'unknown_target'), RangeError);
    assert.throws(() => brahmicToIpa('क', 'klingon'), RangeError);
    assert.throws(() => resolveLatinCollision('ṛ', 'unknownScheme'), RangeError);
});
