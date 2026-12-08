import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
    aggregateFeatureUtilities,
    hindiHrs,
    hindiHrsFromCounts,
    hindi_hrs,
    hindi_hrs_from_counts,
    targetRangeUtility,
    target_range_utility,
} from '../src/index.js';

test('target range utility uses shared vectors and validates inputs', () => {
    const data = JSON.parse(
        readFileSync(new URL('./target-range-utility.json', import.meta.url), 'utf8'),
    );
    for (const c of data.cases) {
        const res = targetRangeUtility(c.input, c.target, c.tolerance, c.provenance);
        assert.deepEqual(res, c.expected, c.name);
        assert.deepEqual(
            target_range_utility(c.input, c.target, c.tolerance, c.provenance),
            c.expected,
        );
    }

    const agg = aggregateFeatureUtilities([
        { kind: 'observed', weight: 1, value: targetRangeUtility(525, 500, 100, 'cal-v1').value },
        { kind: 'observed', weight: 1, value: targetRangeUtility(500, 500, 100, 'cal-v1').value },
    ]);
    assert.equal(agg.kind, 'observed');
    assert.ok(Math.abs(agg.value - 0.875) <= 1e-14);

    for (const args of [
        [NaN, 0, 1],
        [0, Infinity, 1],
        [0, 0, -1],
        [true, 0, 1],
        [1, 0, 1, '   '],
        [1, 0, 1, 123],
    ]) {
        assert.throws(() => targetRangeUtility(...args), RangeError);
    }
});

test('reconciled Hindi HRS uses shared vectors and handles NFD and errors', () => {
    const data = JSON.parse(readFileSync(new URL('./hindi-hrs.json', import.meta.url), 'utf8'));
    for (const c of data.textCases) {
        assert.deepEqual(hindiHrs(c.text, c.language), c.expected, c.name);
        assert.deepEqual(hindi_hrs(c.text, c.language), c.expected, c.name);
    }
    for (const c of data.countCases) {
        assert.deepEqual(hindiHrsFromCounts(...c.inputs), c.expected, c.name);
        assert.deepEqual(hindi_hrs_from_counts(...c.inputs), c.expected, c.name);
    }

    const nfc = hindiHrs('केंद्र।', 'hindi');
    const nfd = hindiHrs('क\u0947\u0902द्र।', 'hindi');
    assert.equal(nfc.hrs.value, nfd.hrs.value);
    assert.equal(nfc.hgl.value, nfd.hgl.value);
    assert.equal(nfc.hci.value, nfd.hci.value);

    assert.equal(hindiHrs('\ud800').kind, 'unavailable');
    assert.throws(() => hindiHrs('यह सरल वाक्य है।', 'klingon'), RangeError);
    assert.throws(() => hindiHrsFromCounts(1, 1, 1, 0, 1, 2), RangeError);
    assert.throws(() => hindiHrsFromCounts(-1, 1, 1, 0, 0, 0), RangeError);
});
