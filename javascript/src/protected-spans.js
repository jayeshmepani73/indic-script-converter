/** Opt-in conversion preserving caller-designated protected spans verbatim. */

import {
    toCanonicalIastFromDevanagari,
    toCanonicalIastFromGujarati,
    toPlainEnglishFromDevanagari,
    toPlainEnglishFromGujarati,
} from './brahmic-to-latn-iast.js';
import {
    toCanonicalDevanagariFromGujarati,
    toCanonicalGujaratiFromDevanagari,
} from './deva-gujr-converter.js';
import { parseProtectedSpans } from './indic-inspection.js';
import { toDevanagariFromIast } from './latn-iast-to-deva.js';
import { toGujaratiFromIast } from './latn-iast-to-gujr.js';
import { inspectUnicodeScalars } from './text-inspection.js';

const CONVERSION_TARGETS = {
    deva_to_latn_iast: toCanonicalIastFromDevanagari,
    gujr_to_latn_iast: toCanonicalIastFromGujarati,
    deva_to_gujr: toCanonicalGujaratiFromDevanagari,
    gujr_to_deva: toCanonicalDevanagariFromGujarati,
    latn_iast_to_deva: toDevanagariFromIast,
    latn_iast_to_gujr: toGujaratiFromIast,
    deva_to_plain_english: toPlainEnglishFromDevanagari,
    gujr_to_plain_english: toPlainEnglishFromGujarati,
};

/** Convert non-protected spans while preserving protected spans verbatim with scalar alignment. */
export function convertWithProtectedSpans(text, target, options = {}) {
    if (typeof target !== 'string' || !Object.hasOwn(CONVERSION_TARGETS, target)) {
        throw new RangeError(`Unsupported conversion target: ${target}`);
    }
    const {
        protectedRanges = null,
        protected_ranges = protectedRanges,
        openDelimiter = '[[',
        open_delimiter = openDelimiter,
        closeDelimiter = ']]',
        close_delimiter = closeDelimiter,
        escape = '\\',
    } = options ?? {};

    const srcRes = inspectUnicodeScalars(text);
    const scalars = srcRes.scalars;
    if (scalars === null) {
        return {
            original: text,
            rendered: null,
            target,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            issueOffset: null,
            sourceScalarCount: null,
            renderedScalarCount: null,
            spans: null,
            scalarPartition: null,
        };
    }
    const n = scalars.length;
    const fromScalars = (arr) => arr.map((cp) => String.fromCodePoint(cp)).join('');
    let rawSegments = [];
    if (protected_ranges !== null) {
        if (!Array.isArray(protected_ranges)) {
            throw new TypeError('protectedRanges must be an array of [start, end] pairs or null');
        }
        let prevEnd = 0;
        for (const item of protected_ranges) {
            if (!Array.isArray(item) || item.length !== 2) {
                throw new RangeError('Each protected range must be a [start, end] pair');
            }
            const [start, end] = item;
            if (
                !Number.isSafeInteger(start) ||
                !Number.isSafeInteger(end) ||
                start < prevEnd ||
                end < start ||
                end > n
            ) {
                throw new RangeError(
                    'Protected ranges must be sorted, non-overlapping scalar intervals',
                );
            }
            if (start > prevEnd) {
                rawSegments.push({
                    kind: 'convertible',
                    text: fromScalars(scalars.slice(prevEnd, start)),
                    originalStart: prevEnd,
                    originalEnd: start,
                });
            }
            if (end > start) {
                rawSegments.push({
                    kind: 'protected',
                    text: fromScalars(scalars.slice(start, end)),
                    originalStart: start,
                    originalEnd: end,
                });
            }
            prevEnd = end;
        }
        if (prevEnd < n) {
            rawSegments.push({
                kind: 'convertible',
                text: fromScalars(scalars.slice(prevEnd, n)),
                originalStart: prevEnd,
                originalEnd: n,
            });
        }
    } else {
        const parsed = parseProtectedSpans(text, open_delimiter, close_delimiter, escape);
        if (parsed.status !== 'observed') {
            return {
                original: text,
                rendered: null,
                target,
                status: 'unavailable',
                reason: parsed.reason,
                issueOffset: parsed.issueOffset,
                sourceScalarCount: n,
                renderedScalarCount: null,
                spans: null,
                scalarPartition: null,
            };
        }
        rawSegments = parsed.spans;
    }

    const converter = CONVERSION_TARGETS[target];
    const renderedParts = [];
    const spans = [];
    const partition = [];
    let outCursor = 0;
    for (const seg of rawSegments) {
        const segText = seg.text;
        const outText = seg.kind === 'protected' ? segText : converter(segText);
        const outLen = Array.from(outText).length;
        spans.push({
            kind: seg.kind,
            sourceText: segText,
            renderedText: outText,
            originalStart: seg.originalStart,
            originalEnd: seg.originalEnd,
            renderedStart: outCursor,
            renderedEnd: outCursor + outLen,
        });
        if (seg.originalEnd > seg.originalStart || outLen > 0) {
            partition.push([seg.originalStart, seg.originalEnd, outCursor, outCursor + outLen]);
        }
        renderedParts.push(outText);
        outCursor += outLen;
    }
    return {
        original: text,
        rendered: renderedParts.join(''),
        target,
        status: 'observed',
        reason: null,
        issueOffset: null,
        sourceScalarCount: n,
        renderedScalarCount: outCursor,
        spans,
        scalarPartition: partition,
    };
}
export const convert_with_protected_spans = convertWithProtectedSpans;
