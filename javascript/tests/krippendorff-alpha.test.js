import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { krippendorffAlpha } from '../src/index.js';

test('Krippendorff alpha shared cases', () => {
    const cases = JSON.parse(
        readFileSync(new URL('./krippendorff-alpha.json', import.meta.url), 'utf8'),
    );
    for (const c of cases) {
        const r = krippendorffAlpha(c.ratings, c.metric);
        const e = c.expected;
        assert.equal(r.kind, e.kind);
        assert.equal(r.reason, e.reason);
        for (const k of [
            'unitCount',
            'evaluableUnitCount',
            'excludedUnitCount',
            'pairableRatingCount',
        ]) {
            assert.equal(r[k], e[k]);
        }
        for (const k of ['value', 'observedDisagreement', 'expectedDisagreement', 'rawAgreement']) {
            if (e[k] === null) assert.equal(r[k], null);
            else assert.ok(Math.abs(r[k] - e[k]) < 1e-12);
        }
    }
    assert.throws(() => krippendorffAlpha([['a', 'b']], 'unknown'));
    assert.throws(() => krippendorffAlpha([[1, 2]], 'nominal'));
    assert.throws(() => krippendorffAlpha([['a', 'b']], 'interval'));
    assert.throws(() => krippendorffAlpha([[-1, 2]], 'ratio'));
});
