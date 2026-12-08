import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

import {
    classifyOffsetDivergence,
    compressionRatio,
    detectLatinSchemes,
    hindiReadabilityFromCounts,
    indicReadability,
    inspectAksaras,
    inspectConjuncts,
    inspectConversionLoss,
    inspectMatras,
    inspectScriptSpans,
    inspectSyllables,
    inspectTextCounts,
    matraComplexityIndex,
} from '../src/index.js';

const data = JSON.parse(readFileSync(new URL('./indic-inspection.json', import.meta.url), 'utf8'));

test('Indic inspection shared cases', () => {
    for (const c of data.aksaras) {
        const r = inspectAksaras(c.text);
        assert.equal(r.status, 'observed');
        assert.equal(r.count, c.count);
        assert.equal(r.unitCount, c.unitCount);
        assert.deepEqual(r.boundaries, c.boundaries);
        assert.deepEqual(r.aksaras, c.aksaras);
        assert.equal(r.units.map((u) => u.text).join(''), c.text);
    }
    for (const c of data.conjuncts) {
        const r = inspectConjuncts(c.text);
        assert.equal(r.status, 'observed');
        for (const k of [
            'rawViramaCount',
            'conjunctBondCount',
            'conjunctClusterCount',
            'terminalViramaCount',
            'zwnjBrokenViramaCount',
            'malformedViramaCount',
            'aksaraCount',
            'wordCount',
        ]) {
            assert.equal(r[k], c[k]);
        }
        assert.equal(r.conjunctBondsPerWord.value, c.conjunctBondsPerWord);
        assert.equal(r.conjunctBondsPer100Words.value, c.conjunctBondsPer100Words);
    }
    for (const c of data.scriptSpans) {
        const r = inspectScriptSpans(c.text);
        assert.equal(r.status, 'observed');
        assert.deepEqual(r.spans, c.spans);
        assert.equal(r.scriptedSpanCount, c.scriptedSpanCount);
        assert.equal(r.scriptTransitions, c.scriptTransitions);
        assert.equal(r.scriptTransitionRate.value, c.scriptTransitionRate);
    }
    for (const c of data.latinSchemes) {
        const r = detectLatinSchemes(c.text);
        assert.equal(r.kind, c.kind);
        assert.equal(r.ambiguous, c.ambiguous);
        assert.equal(r.bestCandidate, c.bestCandidate);
        assert.deepEqual(r.compatibleSchemes, c.compatibleSchemes);
    }
});

test('Indic inspection unavailable on lone surrogate', () => {
    const bad = '\ud800';
    assert.equal(inspectAksaras(bad).status, 'unavailable');
    assert.equal(inspectConjuncts(bad).status, 'unavailable');
    assert.equal(inspectScriptSpans(bad).status, 'unavailable');
    assert.equal(detectLatinSchemes(bad).kind, 'unavailable');
    assert.equal(inspectSyllables(bad).status, 'unavailable');
    assert.equal(inspectMatras(bad).status, 'unavailable');
    assert.equal(inspectTextCounts(bad).status, 'unavailable');
    assert.equal(compressionRatio(bad).kind, 'unavailable');
});

test('Indic prosody, readability, compression, and diagnostics shared cases', () => {
    const pData = JSON.parse(
        readFileSync(new URL('./indic-prosody-readability.json', import.meta.url), 'utf8'),
    );
    for (const c of pData.syllablesAndMatras) {
        const s = inspectSyllables(c.text, c.language);
        const m = inspectMatras(c.text, c.language, c.anusvaraAddsWeight);
        assert.equal(s.count, c.syllableCount);
        assert.deepEqual(
            s.syllables.map((x) => x.text),
            c.syllables,
        );
        assert.equal(s.wordCount, c.wordCount);
        assert.equal(s.polysyllabicWordCount, c.polysyllabicWordCount);
        assert.equal(m.matraCount, c.matraCount);
        assert.equal(m.pattern, c.pattern);
    }

    const hc = pData.hindiCountsCase;
    const hr = hindiReadabilityFromCounts(...hc.inputs);
    assert.ok(Math.abs(hr.awl.value - hc.awl) <= 1e-12);
    assert.ok(Math.abs(hr.juk.value - hc.juk) <= 1e-12);
    assert.ok(Math.abs(hr.rh1.value - hc.rh1) <= 1e-12);
    assert.ok(Math.abs(hr.rh2.value - hc.rh2) <= 1e-12);

    for (const c of pData.mciCases) {
        const r = matraComplexityIndex(c.heavy, c.classified);
        assert.equal(r.kind, c.kind);
        if (c.value === null) assert.equal(r.value, null);
        else assert.ok(Math.abs(r.value - c.value) <= 1e-12);
    }

    for (const c of pData.indicReadability) {
        const r = indicReadability(c.text, c.language);
        assert.equal(r.rh1.kind, c.rh1Kind);
        assert.equal(r.rh2.kind, c.rh2Kind);
        if (c.rh1Value !== null) assert.ok(Math.abs(r.rh1.value - c.rh1Value) <= 1e-12);
        if (c.rh2Value !== null) assert.ok(Math.abs(r.rh2.value - c.rh2Value) <= 1e-12);
        assert.ok(Math.abs(r.mci.value - c.mciValue) <= 1e-12);
    }

    for (const c of pData.textCounts) {
        assert.deepEqual(inspectTextCounts(c.original), c);
    }

    for (const c of pData.compression) {
        const r = compressionRatio(c.original);
        assert.equal(r.kind, c.kind);
        assert.equal(r.uncompressedBytes, c.uncompressedBytes);
        assert.equal(r.compressedBytes, c.compressedBytes);
        if (c.value === null) assert.equal(r.value, null);
        else assert.ok(Math.abs(r.value - c.value) <= 1e-12);
    }

    const d = pData.offsetDivergence;
    assert.deepEqual(classifyOffsetDivergence(d.source, d.target), d);

    for (const c of pData.conversionLoss) {
        assert.deepEqual(inspectConversionLoss(c.source, c.rendered, c.profile, c.direction), c);
    }
});
