import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
    dictionProfile,
    diction_profile,
    lexicalSophistication,
    lexical_sophistication,
    toAnalysisEvidence,
} from '../src/index.js';

function assertCloseOrEq(actual, expected, label = '') {
    if (expected !== null && typeof expected === 'object' && !Array.isArray(expected)) {
        assert.ok(actual !== null && typeof actual === 'object' && !Array.isArray(actual), label);
        assert.deepEqual(Object.keys(actual).sort(), Object.keys(expected).sort(), label);
        for (const k of Object.keys(expected)) {
            assertCloseOrEq(actual[k], expected[k], `${label}.${k}`);
        }
    } else if (Array.isArray(expected)) {
        assert.ok(Array.isArray(actual) && actual.length === expected.length, label);
        for (let i = 0; i < expected.length; i += 1) {
            assertCloseOrEq(actual[i], expected[i], `${label}[${i}]`);
        }
    } else if (typeof expected === 'number') {
        assert.equal(typeof actual, 'number', label);
        assert.ok(Math.abs(actual - expected) <= 1e-14, `${label}: ${actual} vs ${expected}`);
    } else {
        assert.equal(actual, expected, label);
    }
}

test('lexicalSophistication matches shared vectors and validates inputs', () => {
    const data = JSON.parse(
        readFileSync(new URL('./lexical-sophistication-and-diction.json', import.meta.url), 'utf8'),
    );
    for (const c of data.sophisticationCases) {
        const res = lexicalSophistication(c.tokens, c.referenceFrequencies, {
            referenceTotal: c.referenceTotal,
            thresholdPercentile: c.thresholdPercentile,
            frequencyThreshold: c.frequencyThreshold,
            ageOfAcquisition: c.ageOfAcquisition,
            provenance: c.provenance,
        });
        assertCloseOrEq(res, c.expected, c.name);
        const aliasRes = lexical_sophistication(c.tokens, c.referenceFrequencies, {
            referenceTotal: c.referenceTotal,
            thresholdPercentile: c.thresholdPercentile,
            frequencyThreshold: c.frequencyThreshold,
            ageOfAcquisition: c.ageOfAcquisition,
            provenance: c.provenance,
        });
        assert.equal(aliasRes.kind, c.expected.kind);
    }

    const protoCheck = lexicalSophistication(['toString', 'constructor'], {
        toString: 10,
    });
    assert.equal(protoCheck.coveredTokenCount, 1);
    assert.equal(protoCheck.oovTokenCount, 1);

    const ev = toAnalysisEvidence(
        lexicalSophistication(
            ['अग्नि', 'unknown'],
            { अग्नि: 100 },
            { provenance: 'matched-corpus' },
        ),
    );
    assert.equal(ev.kind, 'observed');
    assert.equal(ev.coverage, 0.5);

    assert.throws(() => lexicalSophistication('not-a-list', { a: 1 }), TypeError);
    assert.throws(() => lexicalSophistication(['a'], {}), RangeError);
    assert.throws(() => lexicalSophistication(['a'], { a: 0 }), RangeError);
    assert.throws(
        () =>
            lexicalSophistication(
                ['a'],
                { a: 10 },
                { thresholdPercentile: 0.5, frequencyThreshold: 5 },
            ),
        RangeError,
    );
    assert.throws(() => lexicalSophistication(['a'], { a: 10 }, { provenance: '   ' }), RangeError);
});

test('dictionProfile matches shared vectors and validates inputs', () => {
    const data = JSON.parse(
        readFileSync(new URL('./lexical-sophistication-and-diction.json', import.meta.url), 'utf8'),
    );
    for (const c of data.dictionCases) {
        const res = dictionProfile(c.tokens, { provenance: c.provenance });
        assertCloseOrEq(res, c.expected, c.name);
        assert.equal(diction_profile(c.tokens, { provenance: c.provenance }).kind, c.expected.kind);
    }

    const ev = toAnalysisEvidence(
        dictionProfile([{ token: 'अग्नि', stratum: 'tatsama' }, { token: 'x' }], {
            provenance: 'lexicon-v1',
        }),
    );
    assert.equal(ev.kind, 'observed');
    assert.equal(ev.coverage, 0.5);

    assert.throws(() => dictionProfile('bad'), TypeError);
    assert.throws(() => dictionProfile([{ token: '' }]), RangeError);
    assert.throws(() => dictionProfile([{ token: 'a', ambiguous: 'yes' }]), TypeError);
    assert.throws(() => dictionProfile([{ token: 'a', stratum: '   ' }]), RangeError);
    assert.throws(() => dictionProfile([], { provenance: '  ' }), RangeError);
});
