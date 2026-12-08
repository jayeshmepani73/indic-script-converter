import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

import {
    blandAltman,
    brahmicToIpa,
    buildAnalysisEvidence,
    compare_phone_candidates,
    composeScalarSpans,
    constraintSatisfaction,
    convertWithProtectedSpans,
    getProfile,
    herdanC,
    indicReadability,
    inspectAccessibilityMetadata,
    inspectAksaras,
    inspectAtomicGroups,
    inspectIpa,
    inspectMatras,
    inspectMorphologyMarkers,
    inspectNormalizationLayers,
    inspectScriptTraps,
    inspectSonority,
    inspectSyllables,
    kendallExactIntegers,
    kendallTauB,
    listProfiles,
    pairedPermutationTest,
    parseProtectedSpans,
    resolveLatinCollision,
    spearmanExactIntegers,
    spearmanRho,
    splitSanskritSandhi,
    toAnalysisEvidence,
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

test('Evidence adapter, rank precision contract, and explicit schwa policies', () => {
    const evZero = toAnalysisEvidence(constraintSatisfaction(0, 4), {
        unit: 'constraint-ratio',
        formulaVersion: '1.0',
        provenance: 'caller',
    });
    assert.equal(evZero.kind, 'observed');
    assert.equal(evZero.value, 0);
    assert.equal(evZero.numerator, 0);
    assert.equal(evZero.denominator, 4);
    assert.equal(evZero.unit, 'constraint-ratio');
    assert.equal(evZero.formulaVersion, '1.0');

    const evHerdan = toAnalysisEvidence(herdanC(['a', 'b', 'a']), { unit: 'herdan-c' });
    assert.equal(evHerdan.kind, 'observed');
    assert.equal(evHerdan.numerator, 2);
    assert.equal(evHerdan.denominator, 3);

    const evAks = toAnalysisEvidence(inspectAksaras('कमल'), { unit: 'aksara' });
    assert.equal(evAks.kind, 'observed');
    assert.equal(evAks.value, 3);

    const evUnavail = toAnalysisEvidence(herdanC(['a']));
    assert.equal(evUnavail.kind, 'unavailable');
    assert.equal(evUnavail.value, null);

    assert.throws(() => spearmanRho([9007199254740992, 9007199254740991], [1, 2]), RangeError);
    assert.throws(() => kendallTauB([9007199254740992, 9007199254740991], [1, 2]), RangeError);
    assert.ok(
        Math.abs(
            spearmanExactIntegers(['9007199254740992', '9007199254740993'], ['1', '2']).value - 1,
        ) <= 1e-12,
    );
    assert.equal(
        kendallExactIntegers(['9007199254740992', '9007199254740993'], ['1', '2']).value,
        1,
    );
    assert.equal(blandAltman([10000000000000000, 10000000000000002], [0, 0]).kind, 'observed');

    assert.equal(brahmicToIpa('कमल', 'hindi', 'none').ipa, '/kə.mə.lə/');
    assert.equal(brahmicToIpa('कमल', 'hindi', 'final').ipa, '/kə.məl/');
    assert.equal(inspectSyllables('कमल', 'hindi', 'none').count, 3);
    assert.equal(inspectMatras('कमल', 'hindi', true, 'none').pattern, 'LLL');

    assert.equal(brahmicToIpa('क्\u200d').ipa, '/k/');
    assert.equal(brahmicToIpa('કુ૽', 'gujarati').ipa, '/qu/');
    assert.ok(
        brahmicToIpa('કુ૽', 'gujarati').words[0].ambiguousReasons.includes(
            'khoja-arabic-convention-dependent',
        ),
    );
    const extG2p = brahmicToIpa('कऺ');
    assert.equal(extG2p.status, 'uncertain');
    assert.ok(extG2p.words[0].ambiguousReasons.includes('unmapped-extended-vowel'));

    assert.equal(inspectMatras('').status, 'unavailable');
    assert.equal(inspectMatras('').matraCount, null);
    assert.equal(inspectMatras('क्').status, 'uncertain');
    assert.equal(inspectMatras('क्').matraCount, null);
    assert.equal(inspectMatras('ॲ').status, 'uncertain');
    assert.equal(inspectMatras('ॲ').matraCount, null);
    assert.equal(inspectMatras('ॲ').uncertainSyllableCount, 1);

    const hyph = indicReadability('कमलाला-कमलाला', 'hindi');
    assert.equal(hyph.kind, 'observed');
    assert.equal(hyph.words, 1);
    assert.equal(hyph.polysyllabicWords, 1);
    assert.throws(() => indicReadability('\ud800', 'klingon'), RangeError);

    assert.equal(splitSanskritSandhi('કમલ').status, 'unavailable');
    assert.equal(splitSanskritSandhi('કમલ').inputScript, 'Gujarati');
    assert.equal(splitSanskritSandhi('123').inputScript, 'Other');

    assert.equal(inspectIpa('/p\u3000a/').status, 'observed');
    assert.equal(inspectIpa('/p\u3000a/').classifiedCount, 2);
    assert.equal(Object.is(inspectIpa('/p/').phonemeEntropyBits, 0), true);
    assert.equal(Object.is(pairedPermutationTest([-0.0], 10, 1).observedSum, 0), true);
    assert.equal(compare_phone_candidates([['a']], [['a']], 1, 1, [], 0).kind, 'observed');
});
