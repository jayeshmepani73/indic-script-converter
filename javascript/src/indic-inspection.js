import { INDIC_DATA } from './indic-data.js';
import { inspectGraphemes, inspectUnicodeScalars } from './text-inspection.js';

let indicProperties;

const WHITESPACE_SCALARS = new Set([
    0x0009, 0x000a, 0x000b, 0x000c, 0x000d, 0x0020, 0x0085, 0x00a0, 0x1680, 0x2000, 0x2001, 0x2002,
    0x2003, 0x2004, 0x2005, 0x2006, 0x2007, 0x2008, 0x2009, 0x200a, 0x2028, 0x2029, 0x202f, 0x205f,
    0x3000,
]);

const INDIC_PUNCTUATION_SCALARS = new Set([
    0x0964, 0x0965, 0x0970, 0x0971, 0x0af0, 0x0af1, 0x1cd3, 0x1ce9, 0x1cea, 0x1ceb, 0x1cec, 0x1cee,
    0x1cef, 0x1cf0, 0x1cf1, 0xa8f4, 0xa8f5, 0xa8f6, 0xa8f7, 0xa8f8, 0xa8f9, 0xa8fa, 0xa8fb, 0xa8fc,
    0x11b00, 0x11b01, 0x11b02, 0x11b03, 0x11b04, 0x11b05, 0x11b06, 0x11b07, 0x11b08, 0x11b09,
]);

const OM_SCALARS = new Set([0x0950, 0x0ad0, 0xa8fd]);
const VIRAMA_SCALARS = new Set([0x094d, 0x0acd]);
const LONG_INDEPENDENT_VOWELS = new Set([
    0x0906, 0x0908, 0x090a, 0x0960, 0x0961, 0x090d, 0x090f, 0x0910, 0x0911, 0x0913, 0x0914, 0x0972,
    0x0973, 0x0974, 0x0975, 0x0976, 0x0977, 0x0a86, 0x0a88, 0x0a8a, 0x0ae0, 0x0ae1, 0x0a8d, 0x0a8f,
    0x0a90, 0x0a91, 0x0a93, 0x0a94,
]);
const SHORT_DEPENDENT_SIGNS = new Set([
    0x093a, 0x093f, 0x0941, 0x0943, 0x0946, 0x094a, 0x094f, 0x0956, 0x0962, 0x0abf, 0x0ac1, 0x0ac3,
    0x0ae2,
]);
const LONG_DEPENDENT_SIGNS = new Set([
    0x093b, 0x093e, 0x0940, 0x0942, 0x0944, 0x0945, 0x0947, 0x0948, 0x0949, 0x094b, 0x094c, 0x094e,
    0x0955, 0x0957, 0x0963, 0x0abe, 0x0ac0, 0x0ac2, 0x0ac4, 0x0ac5, 0x0ac7, 0x0ac8, 0x0ac9, 0x0acb,
    0x0acc, 0x0ae3, 0xa8fe, 0xa8ff,
]);
const ANUSVARA_SCALARS = new Set([0x0902, 0x0a82]);
const VISARGA_SCALARS = new Set([0x0903, 0x0a83]);
const CANDRABINDU_SCALARS = new Set([0x0900, 0x0901, 0x0a81]);
const UNVERIFIED_VOWEL_SCALARS = new Set([
    0x0904, 0x090d, 0x090e, 0x0911, 0x0912, 0x093a, 0x093b, 0x0945, 0x0946, 0x0949, 0x094a, 0x094e,
    0x094f, 0x0955, 0x0956, 0x0957, 0x0972, 0x0973, 0x0974, 0x0975, 0x0976, 0x0977, 0x0a8d, 0x0a91,
    0x0ac5, 0x0ac9, 0x0afc, 0xa8fe, 0xa8ff,
]);
const SYLLABLE_LANGUAGES = new Set(['sanskrit', 'hindi', 'gujarati', 'awadhi', 'braj', 'prakrit']);
const SCHWA_DELETING_LANGUAGES = new Set(['hindi', 'gujarati']);
const VEDIC_ACCENT_SCALARS = new Set([
    0x0951, 0x0952, 0x0953, 0x0954, 0x1cda, 0x1cd0, 0x1cd1, 0x1cd2, 0x1cd4, 0x1cd5, 0x1cd6, 0x1cd7,
    0x1cd8, 0x1cd9, 0x1cda, 0x1cdb, 0x1cdc, 0x1cdd, 0x1cde, 0x1cdf, 0x1ce0, 0x1ce1, 0x1ce2, 0x1ce3,
    0x1ce4, 0x1ce5, 0x1ce6, 0x1ce7, 0x1ce8,
]);
const KHOJA_MARK_SCALARS = new Set([0x0afa, 0x0afb, 0x0afc, 0x0afd, 0x0afe, 0x0aff]);
const TAIL_MODIFIER_ISC = new Set([
    'Nukta',
    'Bindu',
    'Visarga',
    'Cantillation_Mark',
    'Gemination_Mark',
]);
const COMMON_NEUTRAL = new Set(
    Array.from(' \t\n\r0123456789.,;:!?"\'()[]{}-–—/\\@#&*+=<>|`“”‘’′।॥॰०१२३४५६७८९૦૧૨૩૪૫૬૭૮૯'),
);
const STRICT_IAST_CHARS = new Set(
    Array.from('abcdeghijklmnoprstuvyāīūṛṝḷḹṃḥṅñṭḍṇśṣABCDEGHIJKLMNOPRSTUVYĀĪŪṚṜḶḸṂḤṄÑṬḌṆŚṢ'),
);
const ISO_15919_CHARS = new Set(
    Array.from(
        'abcdefghijklmnopqrstuvwxyzāīūēōêôṛṝḷḹḻṁṃḥṅñṭḍṇśṣẏġṙṉẖḫḵẓṯḏṟABCDEFGHIJKLMNOPQRSTUVWXYZĀĪŪĒŌÊÔṚṜḶḸḺṀṂḤṄÑṬḌṆŚṢẎĠṘṈḪḴẒṮḎṞ\u0304\u0325\u0331',
    ),
);
const EXTENDED_INDIC_CHARS = new Set([
    ...ISO_15919_CHARS,
    ...Array.from('ĕŏæăǎžẑɗɓɠʄʔĔŎÆĂǍŽẐƊƁƓ\u0193\u0300\u0301\u0302\u0307\u030f\u0310\u0323\u0324'),
]);
const ASCII_LETTERS = new Set(Array.from('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'));
const HK_UPPER_TRIGGERS = new Set(Array.from('AIURTDNSMHGJ'));
const SCRIPTED_NAMES = new Set(['Devanagari', 'Gujarati', 'Latin', 'Other']);

function loadIndicProperties() {
    indicProperties ??= JSON.parse(INDIC_DATA);
    return indicProperties;
}

function lookupRange(value, ranges) {
    let low = 0;
    let high = ranges.length;
    while (low < high) {
        const middle = Math.floor((low + high) / 2);
        if (ranges[middle][0] <= value) low = middle + 1;
        else high = middle;
    }
    return low && value <= ranges[low - 1][1] ? ranges[low - 1][2] : null;
}

function isVariationOrCgj(cp) {
    return cp === 0x034f || (cp >= 0xfe00 && cp <= 0xfe0f) || (cp >= 0xe0100 && cp <= 0xe01ef);
}

function isIndicBlock(cp) {
    return (
        (cp >= 0x0900 && cp <= 0x097f) ||
        (cp >= 0x0a80 && cp <= 0x0aff) ||
        (cp >= 0x1cd0 && cp <= 0x1cff) ||
        (cp >= 0xa830 && cp <= 0xa839) ||
        (cp >= 0xa8e0 && cp <= 0xa8ff) ||
        (cp >= 0x11b00 && cp <= 0x11b5f)
    );
}

function isTailModifier(cp, iscCat, rawScript) {
    return TAIL_MODIFIER_ISC.has(iscCat) || rawScript === 'Inherited' || isVariationOrCgj(cp);
}

function unitScript(unitScripts) {
    for (const sc of unitScripts) {
        if (sc !== 'Inherited' && sc !== 'Common') return sc;
    }
    if (unitScripts.length && unitScripts.every((sc) => sc === 'Inherited')) return 'Inherited';
    return 'Common';
}

function ratioObj(numerator, denominator, unit, reason) {
    return {
        kind: denominator > 0 ? 'observed' : 'unavailable',
        value: denominator > 0 ? numerator / denominator : null,
        numerator,
        denominator,
        unit,
        reason: denominator > 0 ? null : reason,
    };
}

/** Segment text into Devanagari/Gujarati orthographic aksaras (Unicode 18.0.0). */
export function inspectAksaras(text) {
    const scalarRes = inspectUnicodeScalars(text);
    const scalars = scalarRes.scalars;
    if (scalars === null) {
        return {
            original: text,
            status: 'unavailable',
            policy: 'unicode-18.0-orthographic-aksara',
            unicodeVersion: '18.0.0',
            count: null,
            unitCount: null,
            boundaries: null,
            aksaras: null,
            units: null,
        };
    }
    const props = loadIndicProperties();
    const iscRanges = props.isc;
    const scriptRanges = props.scripts;
    const n = scalars.length;
    const isc = scalars.map((cp) => lookupRange(cp, iscRanges));
    const rawScripts = scalars.map((cp) => lookupRange(cp, scriptRanges) ?? 'Other');
    const gBounds = inspectGraphemes(text).boundaries;
    const graphemeEnd = Array(n).fill(0);
    for (let k = 0; k < gBounds.length - 1; k += 1) {
        const s = gBounds[k];
        const e = gBounds[k + 1];
        for (let pos = s; pos < e; pos += 1) graphemeEnd[pos] = e;
    }
    const chars = Array.from(text);

    const units = [];
    const boundaries = [0];
    let i = 0;
    while (i < n) {
        const cp = scalars[i];
        const cat = isc[i];
        if (cat === 'Consonant' || cat === 'Consonant_With_Stacker') {
            const start = i;
            i += 1;
            let viramaBonds = 0;
            let stackerBonds = 0;
            let terminalVirama = false;
            let zwnjBroken = false;
            for (;;) {
                while (i < n && (isc[i] === 'Nukta' || isVariationOrCgj(scalars[i]))) i += 1;
                if (i < n && isc[i] === 'Virama') {
                    let j = i + 1;
                    if (j < n && scalars[j] === 0x200c) {
                        i = j + 1;
                        if (
                            i < n &&
                            (isc[i] === 'Consonant' || isc[i] === 'Consonant_With_Stacker')
                        ) {
                            zwnjBroken = true;
                        }
                        terminalVirama = true;
                        break;
                    }
                    if (j < n && scalars[j] === 0x200d) j += 1;
                    if (j < n && (isc[j] === 'Consonant' || isc[j] === 'Consonant_With_Stacker')) {
                        viramaBonds += 1;
                        i = j + 1;
                        continue;
                    }
                    i += 1;
                    if (i < n && scalars[i] === 0x200d) i += 1;
                    terminalVirama = true;
                    break;
                }
                if (
                    isc[i - 1] === 'Consonant_With_Stacker' &&
                    i < n &&
                    (isc[i] === 'Consonant' || isc[i] === 'Consonant_With_Stacker')
                ) {
                    stackerBonds += 1;
                    i += 1;
                    continue;
                }
                break;
            }
            if (!terminalVirama) {
                while (
                    i < n &&
                    (isc[i] === 'Vowel_Dependent' ||
                        isc[i] === 'Nukta' ||
                        isVariationOrCgj(scalars[i]))
                ) {
                    i += 1;
                }
            }
            while (i < n && isTailModifier(scalars[i], isc[i], rawScripts[i])) i += 1;
            units.push({
                text: chars.slice(start, i).join(''),
                start,
                end: i,
                script: unitScript(rawScripts.slice(start, i)),
                category: 'aksara',
                isAksara: true,
                conjunctBonds: viramaBonds + stackerBonds,
                viramaBonds,
                hasTerminalVirama: terminalVirama,
                zwnjBrokenVirama: zwnjBroken,
            });
            boundaries.push(i);
            continue;
        }

        if (cat === 'Vowel_Independent' || OM_SCALARS.has(cp)) {
            const start = i;
            const unitCat = OM_SCALARS.has(cp) ? 'om' : 'aksara';
            i += 1;
            while (i < n && isTailModifier(scalars[i], isc[i], rawScripts[i])) i += 1;
            units.push({
                text: chars.slice(start, i).join(''),
                start,
                end: i,
                script: unitScript(rawScripts.slice(start, i)),
                category: unitCat,
                isAksara: true,
                conjunctBonds: 0,
                viramaBonds: 0,
                hasTerminalVirama: false,
                zwnjBrokenVirama: false,
            });
            boundaries.push(i);
            continue;
        }

        if (isIndicBlock(cp)) {
            const start = i;
            i += 1;
            while (i < n && (rawScripts[i] === 'Inherited' || isVariationOrCgj(scalars[i]))) i += 1;
            let unitCat = 'other';
            if (cat === 'Consonant_Dead' || cat === 'Consonant_Placeholder') {
                unitCat = 'vedic-sign';
            } else if (cat === 'Avagraha') {
                unitCat = 'avagraha';
            } else if (cat === 'Number' || (cp >= 0xa830 && cp <= 0xa839)) {
                unitCat = 'number';
            } else if (INDIC_PUNCTUATION_SCALARS.has(cp)) {
                unitCat = 'punctuation';
            }
            units.push({
                text: chars.slice(start, i).join(''),
                start,
                end: i,
                script: unitScript(rawScripts.slice(start, i)),
                category: unitCat,
                isAksara: false,
                conjunctBonds: 0,
                viramaBonds: 0,
                hasTerminalVirama: false,
                zwnjBrokenVirama: false,
            });
            boundaries.push(i);
            continue;
        }

        const start = i;
        i = graphemeEnd[start];
        let isWs = true;
        for (let pos = start; pos < i; pos += 1) {
            if (!WHITESPACE_SCALARS.has(scalars[pos])) {
                isWs = false;
                break;
            }
        }
        units.push({
            text: chars.slice(start, i).join(''),
            start,
            end: i,
            script: unitScript(rawScripts.slice(start, i)),
            category: isWs ? 'whitespace' : 'other',
            isAksara: false,
            conjunctBonds: 0,
            viramaBonds: 0,
            hasTerminalVirama: false,
            zwnjBrokenVirama: false,
        });
        boundaries.push(i);
    }

    const aksaras = units.filter((u) => u.isAksara).map((u) => u.text);
    return {
        original: text,
        status: 'observed',
        policy: 'unicode-18.0-orthographic-aksara',
        unicodeVersion: '18.0.0',
        count: aksaras.length,
        unitCount: units.length,
        boundaries,
        aksaras,
        units,
    };
}
export const inspect_aksaras = inspectAksaras;

/** Report raw virama counts separately from conjunct bonds and conjunct clusters. */
export function inspectConjuncts(text) {
    const aksaraRes = inspectAksaras(text);
    if (aksaraRes.status !== 'observed') {
        return {
            original: text,
            status: 'unavailable',
            policy: 'unicode-18.0-virama-conjunct-analysis',
            formulaVersion: '1.0',
            wordBoundaryPolicy: 'whitespace-delimited-aksara-tokens',
            rawViramaCount: null,
            conjunctBondCount: null,
            conjunctClusterCount: null,
            terminalViramaCount: null,
            zwnjBrokenViramaCount: null,
            malformedViramaCount: null,
            zwjCount: null,
            zwnjCount: null,
            aksaraCount: null,
            wordCount: null,
            whitespaceTokenCount: null,
            conjunctBondsPerWord: null,
            conjunctBondsPer100Words: null,
            conjunctClustersPerAksara: null,
            rawViramasPerAksara: null,
        };
    }
    const scalars = inspectUnicodeScalars(text).scalars;
    let rawVirama = 0;
    let zwjCount = 0;
    let zwnjCount = 0;
    for (const cp of scalars) {
        if (VIRAMA_SCALARS.has(cp)) rawVirama += 1;
        else if (cp === 0x200d) zwjCount += 1;
        else if (cp === 0x200c) zwnjCount += 1;
    }
    const units = aksaraRes.units;
    let viramaBonds = 0;
    let conjunctBonds = 0;
    let conjunctClusters = 0;
    let terminalViramas = 0;
    let zwnjBroken = 0;
    for (const u of units) {
        viramaBonds += u.viramaBonds;
        conjunctBonds += u.conjunctBonds;
        if (u.conjunctBonds > 0) conjunctClusters += 1;
        if (u.hasTerminalVirama) terminalViramas += 1;
        if (u.zwnjBrokenVirama) zwnjBroken += 1;
    }
    const malformedViramas = rawVirama - viramaBonds - terminalViramas;

    let whitespaceTokens = 0;
    let indicWords = 0;
    let inToken = false;
    let tokenHasAksara = false;
    for (const u of units) {
        if (u.category === 'whitespace') {
            if (inToken) {
                whitespaceTokens += 1;
                if (tokenHasAksara) indicWords += 1;
                inToken = false;
                tokenHasAksara = false;
            }
        } else {
            inToken = true;
            if (u.isAksara) tokenHasAksara = true;
        }
    }
    if (inToken) {
        whitespaceTokens += 1;
        if (tokenHasAksara) indicWords += 1;
    }

    const aksaraCount = aksaraRes.count;
    const per100 = ratioObj(
        conjunctBonds,
        indicWords,
        'conjunct-bonds-per-100-words',
        'No Indic words supplied',
    );
    if (per100.kind === 'observed') per100.value *= 100;
    return {
        original: text,
        status: 'observed',
        policy: 'unicode-18.0-virama-conjunct-analysis',
        formulaVersion: '1.0',
        wordBoundaryPolicy: 'whitespace-delimited-aksara-tokens',
        rawViramaCount: rawVirama,
        conjunctBondCount: conjunctBonds,
        conjunctClusterCount: conjunctClusters,
        terminalViramaCount: terminalViramas,
        zwnjBrokenViramaCount: zwnjBroken,
        malformedViramaCount: malformedViramas,
        zwjCount,
        zwnjCount,
        aksaraCount,
        wordCount: indicWords,
        whitespaceTokenCount: whitespaceTokens,
        conjunctBondsPerWord: ratioObj(
            conjunctBonds,
            indicWords,
            'conjunct-bonds-per-word',
            'No Indic words supplied',
        ),
        conjunctBondsPer100Words: per100,
        conjunctClustersPerAksara: ratioObj(
            conjunctClusters,
            aksaraCount,
            'conjunct-clusters-per-aksara',
            'No aksaras supplied',
        ),
        rawViramasPerAksara: ratioObj(
            rawVirama,
            aksaraCount,
            'raw-viramas-per-aksara',
            'No aksaras supplied',
        ),
    };
}
export const inspect_conjuncts = inspectConjuncts;

/** Segment text into Unicode 18.0.0 Script runs without inferring language. */
export function inspectScriptSpans(text) {
    const scalarRes = inspectUnicodeScalars(text);
    const scalars = scalarRes.scalars;
    if (scalars === null) {
        return {
            original: text,
            status: 'unavailable',
            unicodeVersion: '18.0.0',
            spans: null,
            spanCount: null,
            scriptedSpanCount: null,
            scriptTransitions: null,
            scriptTransitionRate: null,
            note: 'Script spans identify Unicode Script properties only, not language or dialect',
        };
    }
    const scriptRanges = loadIndicProperties().scripts;
    const resolved = [];
    let lastExplicit = null;
    for (const cp of scalars) {
        const sc = lookupRange(cp, scriptRanges) ?? 'Other';
        if (sc === 'Inherited') {
            resolved.push(lastExplicit ?? 'Inherited');
        } else {
            resolved.push(sc);
            if (sc !== 'Common') lastExplicit = sc;
        }
    }
    const chars = Array.from(text);
    const spans = [];
    let i = 0;
    const n = scalars.length;
    while (i < n) {
        const start = i;
        const sc = resolved[i];
        i += 1;
        while (i < n && resolved[i] === sc) i += 1;
        spans.push({ text: chars.slice(start, i).join(''), start, end: i, script: sc });
    }
    const scripted = spans.filter((s) => SCRIPTED_NAMES.has(s.script));
    let transitions = 0;
    for (let idx = 1; idx < scripted.length; idx += 1) {
        if (scripted[idx].script !== scripted[idx - 1].script) transitions += 1;
    }
    const pairCount = Math.max(0, scripted.length - 1);
    return {
        original: text,
        status: 'observed',
        unicodeVersion: '18.0.0',
        spans,
        spanCount: spans.length,
        scriptedSpanCount: scripted.length,
        scriptTransitions: transitions,
        scriptTransitionRate: ratioObj(
            transitions,
            pairCount,
            'transition-per-adjacent-scripted-span',
            'Fewer than two scripted spans',
        ),
        note: 'Script spans identify Unicode Script properties only, not language or dialect',
    };
}
export const inspect_script_spans = inspectScriptSpans;

/** Rule-based non-neural candidate identification over declared Latin transliteration schemes. */
export function detectLatinSchemes(text) {
    const scalarRes = inspectUnicodeScalars(text);
    if (scalarRes.scalars === null) {
        return {
            original: text,
            kind: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            ambiguous: null,
            bestCandidate: null,
            compatibleSchemes: [],
            eliminatedSchemes: {},
            evidence: [],
        };
    }
    const nfc = text.normalize('NFC');
    const scriptSpans = inspectScriptSpans(nfc).spans ?? [];
    const latinChars = [];
    const nonNeutralNonLatin = [];
    for (let idx = 0; idx < scriptSpans.length; idx += 1) {
        const span = scriptSpans[idx];
        const sc = span.script;
        if (sc === 'Latin') {
            for (const ch of span.text) {
                if (!COMMON_NEUTRAL.has(ch)) latinChars.push(ch);
            }
        } else if (sc === 'Common') {
            const prevLat = idx > 0 && scriptSpans[idx - 1].script === 'Latin';
            const nextLat = idx + 1 < scriptSpans.length && scriptSpans[idx + 1].script === 'Latin';
            for (const ch of span.text) {
                if ((ch === '~' || ch === '^') && (prevLat || nextLat)) {
                    latinChars.push(ch);
                } else if (!COMMON_NEUTRAL.has(ch)) {
                    nonNeutralNonLatin.push(ch);
                }
            }
        } else {
            for (const ch of span.text) {
                if (!COMMON_NEUTRAL.has(ch)) nonNeutralNonLatin.push(ch);
            }
        }
    }
    if (!latinChars.length) {
        return {
            original: text,
            kind: 'unavailable',
            reason: 'No Latin script characters supplied',
            ambiguous: null,
            bestCandidate: null,
            compatibleSchemes: [],
            eliminatedSchemes: {},
            evidence: [],
        };
    }

    const eliminated = {};
    const evidence = [];
    const checkRepertoire = (scheme, allowed, allowTildeCaret = false) => {
        const bad = [];
        for (const ch of latinChars) {
            if (allowed.has(ch)) continue;
            if (allowTildeCaret && (ch === '~' || ch === '^')) continue;
            if (!bad.includes(ch)) bad.push(ch);
        }
        if (bad.length) eliminated[scheme] = [`Unsupported character(s): ${bad.join(' ')}`];
    };

    checkRepertoire('strictIast', STRICT_IAST_CHARS);
    checkRepertoire('iso15919Core', ISO_15919_CHARS);
    checkRepertoire('extendedIndic', EXTENDED_INDIC_CHARS);
    checkRepertoire('harvardKyoto', ASCII_LETTERS);
    checkRepertoire('itrans', ASCII_LETTERS, true);
    checkRepertoire('plainAscii', ASCII_LETTERS);

    const chars = Array.from(nfc);
    for (let idx = 1; idx < chars.length; idx += 1) {
        if (chars[idx - 1] >= 'a' && chars[idx - 1] <= 'z' && HK_UPPER_TRIGGERS.has(chars[idx])) {
            evidence.push(`mid-word uppercase ${chars[idx - 1]}${chars[idx]}`);
            for (const nonHk of ['strictIast', 'iso15919Core', 'extendedIndic', 'plainAscii']) {
                eliminated[nonHk] ??= [];
                eliminated[nonHk].push(
                    `Mid-word Indic case marker: ${chars[idx - 1]}${chars[idx]}`,
                );
            }
            break;
        }
    }

    if (latinChars.some((ch) => ch.codePointAt(0) > 127)) {
        evidence.push('non-ASCII Latin diacritics present');
    }
    if (latinChars.some((ch) => ch === '~' || ch === '^')) {
        evidence.push('ITRANS tilde/caret marker present');
    }
    if (nonNeutralNonLatin.length) {
        evidence.push(`mixed non-Latin characters skipped: ${nonNeutralNonLatin.length}`);
    }

    const allSchemes = [
        'strictIast',
        'iso15919Core',
        'extendedIndic',
        'harvardKyoto',
        'itrans',
        'plainAscii',
    ];
    const compatible = allSchemes.filter((s) => !(s in eliminated));
    if (!compatible.length) {
        return {
            original: text,
            kind: 'unavailable',
            reason: 'No declared Latin transliteration scheme matches all characters',
            ambiguous: false,
            bestCandidate: null,
            compatibleSchemes: [],
            eliminatedSchemes: eliminated,
            evidence,
        };
    }
    if (compatible.length === 1) {
        return {
            original: text,
            kind: 'observed',
            reason: null,
            ambiguous: false,
            bestCandidate: compatible[0],
            compatibleSchemes: compatible,
            eliminatedSchemes: eliminated,
            evidence,
        };
    }
    return {
        original: text,
        kind: 'uncertain',
        reason: 'Multiple declared Latin schemes are compatible with the input characters',
        ambiguous: true,
        bestCandidate: null,
        compatibleSchemes: compatible,
        eliminatedSchemes: eliminated,
        evidence,
    };
}
export const detect_latin_schemes = detectLatinSchemes;

function analyzeAksaraPhonology(unit) {
    const cps = Array.from(unit.text, (ch) => ch.codePointAt(0));
    const hasAnusvara = cps.some((cp) => ANUSVARA_SCALARS.has(cp));
    const hasVisarga = cps.some((cp) => VISARGA_SCALARS.has(cp));
    const hasCandrabindu = cps.some((cp) => CANDRABINDU_SCALARS.has(cp));
    const hasSukun = cps.includes(0x0afa);
    const unverifiedVowel = cps.some((cp) => UNVERIFIED_VOWEL_SCALARS.has(cp));
    const iscRanges = loadIndicProperties().isc;
    let hasExplicitVowel = false;
    let baseWeight = 1;
    if (unit.category === 'om') {
        hasExplicitVowel = true;
        baseWeight = 2;
    } else if (cps.length && LONG_INDEPENDENT_VOWELS.has(cps[0])) {
        hasExplicitVowel = true;
        baseWeight = 2;
    } else if (cps.some((cp) => LONG_DEPENDENT_SIGNS.has(cp))) {
        hasExplicitVowel = true;
        baseWeight = 2;
    } else if (
        cps.some((cp) => SHORT_DEPENDENT_SIGNS.has(cp)) ||
        (cps.length && lookupRange(cps[0], iscRanges) === 'Vowel_Independent')
    ) {
        hasExplicitVowel = true;
        baseWeight = 1;
    }
    const inherentVowel =
        !unit.hasTerminalVirama && !hasSukun && !hasExplicitVowel && unit.category === 'aksara';
    return {
        hasAnusvara,
        hasVisarga,
        hasCandrabindu,
        hasSukun,
        hasExplicitVowel,
        unverifiedVowel,
        inherentVowel,
        baseVowelWeight: unit.hasTerminalVirama || hasSukun ? 0 : baseWeight,
    };
}

function computeSyllablesAndMatras(
    text,
    language = 'sanskrit',
    anusvaraAddsWeight = true,
    schwaPolicy = 'language',
) {
    if (!SYLLABLE_LANGUAGES.has(language)) {
        throw new RangeError(`Unsupported syllable language profile: ${language}`);
    }
    if (typeof anusvaraAddsWeight !== 'boolean') {
        throw new TypeError('anusvaraAddsWeight must be a boolean');
    }
    if (typeof schwaPolicy !== 'string') {
        throw new TypeError('schwaPolicy must be a string');
    }
    const pol = schwaPolicy.toLowerCase();
    if (pol !== 'language' && pol !== 'final' && pol !== 'none') {
        throw new RangeError(`Unsupported schwa policy: ${schwaPolicy}`);
    }
    const aksRes = inspectAksaras(text);
    if (aksRes.status !== 'observed') return [aksRes, [], []];
    const words = [];
    let curWord = [];
    for (const u of aksRes.units) {
        if (u.isAksara) {
            curWord.push(u);
        } else if (curWord.length) {
            words.push(curWord);
            curWord = [];
        }
    }
    if (curWord.length) words.push(curWord);

    const syllables = [];
    const wordSyllables = [];
    const delFinal =
        pol === 'final' || (pol === 'language' && SCHWA_DELETING_LANGUAGES.has(language));
    const delMedial = pol === 'language' && SCHWA_DELETING_LANGUAGES.has(language);
    for (const wUnits of words) {
        const meta = wUnits.map((u) => analyzeAksaraPhonology(u));
        const m = wUnits.length;
        const deleted = Array(m).fill(false);
        if (delFinal && m >= 2) {
            const lastM = meta[m - 1];
            if (
                lastM.inherentVowel &&
                wUnits[m - 1].conjunctBonds === 0 &&
                !lastM.hasAnusvara &&
                !lastM.hasVisarga &&
                !lastM.hasCandrabindu
            ) {
                deleted[m - 1] = true;
            }
        }
        if (delMedial && m >= 3) {
            for (let idx = 1; idx < m - 1; idx += 1) {
                const curM = meta[idx];
                const prevM = meta[idx - 1];
                const nextM = meta[idx + 1];
                if (
                    curM.inherentVowel &&
                    wUnits[idx].conjunctBonds === 0 &&
                    !curM.hasAnusvara &&
                    !curM.hasVisarga &&
                    !curM.hasCandrabindu &&
                    !deleted[idx - 1] &&
                    prevM.baseVowelWeight > 0 &&
                    nextM.hasExplicitVowel &&
                    !deleted[idx + 1]
                ) {
                    deleted[idx] = true;
                }
            }
        }
        const wSyls = [];
        for (let idx = 0; idx < m; idx += 1) {
            const u = wUnits[idx];
            const curM = meta[idx];
            const isDead = u.hasTerminalVirama || curM.hasSukun || deleted[idx];
            if (isDead) {
                if (wSyls.length) {
                    const prevS = wSyls[wSyls.length - 1];
                    prevS.text += u.text;
                    prevS.end = u.end;
                    prevS.closedByCoda = true;
                    if (prevS.classified) {
                        prevS.closureWeight = 1;
                        prevS.matra = Math.min(2, prevS.vowelWeight + 1);
                        prevS.weight = prevS.matra === 2 ? 'G' : 'L';
                    }
                } else {
                    wSyls.push({
                        text: u.text,
                        start: u.start,
                        end: u.end,
                        script: u.script,
                        classified: false,
                        vowelWeight: null,
                        closureWeight: null,
                        matra: null,
                        weight: null,
                        closedByCoda: true,
                    });
                }
                continue;
            }
            const vW = curM.baseVowelWeight;
            let cW = 0;
            if (curM.hasVisarga || (anusvaraAddsWeight && curM.hasAnusvara)) cW = 1;
            else if (idx + 1 < m && wUnits[idx + 1].conjunctBonds > 0) cW = 1;
            if (curM.unverifiedVowel) {
                wSyls.push({
                    text: u.text,
                    start: u.start,
                    end: u.end,
                    script: u.script,
                    classified: false,
                    vowelWeight: null,
                    closureWeight: null,
                    matra: null,
                    weight: null,
                    closedByCoda: cW > 0,
                });
                continue;
            }
            const matra = Math.min(2, vW + cW);
            wSyls.push({
                text: u.text,
                start: u.start,
                end: u.end,
                script: u.script,
                classified: true,
                vowelWeight: vW,
                closureWeight: cW,
                matra,
                weight: matra === 2 ? 'G' : 'L',
                closedByCoda: cW > 0,
            });
        }
        wordSyllables.push(wSyls);
        syllables.push(...wSyls);
    }
    return [aksRes, syllables, wordSyllables];
}

/** Segment Indic words into spoken/phonological syllables under a declared profile. */
export function inspectSyllables(text, language = 'sanskrit', schwaPolicy = 'language') {
    const [aksRes, syllables, wordSyllables] = computeSyllablesAndMatras(
        text,
        language,
        true,
        schwaPolicy,
    );
    if (aksRes.status !== 'observed') {
        return {
            original: text,
            status: 'unavailable',
            language,
            policy: `profile-syllabification-${language}`,
            count: null,
            wordCount: null,
            polysyllabicWordCount: null,
            syllables: null,
        };
    }
    const poly = wordSyllables.filter((ws) => ws.filter((s) => s.classified).length > 2).length;
    return {
        original: text,
        status: 'observed',
        language,
        policy: `profile-syllabification-${language}`,
        count: syllables.length,
        wordCount: wordSyllables.length,
        polysyllabicWordCount: poly,
        syllables: syllables.map((s) => ({
            text: s.text,
            start: s.start,
            end: s.end,
            script: s.script,
            classified: s.classified,
        })),
    };
}
export const inspect_syllables = inspectSyllables;

/** Compute Laghu/Guru syllable weights and quantitative matra total M(w). */
export function inspectMatras(
    text,
    language = 'sanskrit',
    anusvaraAddsWeight = true,
    schwaPolicy = 'language',
) {
    const [aksRes, syllables] = computeSyllablesAndMatras(
        text,
        language,
        anusvaraAddsWeight,
        schwaPolicy,
    );
    if (aksRes.status !== 'observed') {
        return {
            original: text,
            status: 'unavailable',
            language,
            anusvaraAddsWeight,
            policy: 'panini-pingala-matra-weight',
            formulaVersion: '1.0',
            matraCount: null,
            classifiedSyllableCount: null,
            uncertainSyllableCount: null,
            laghuCount: null,
            guruCount: null,
            pattern: null,
            syllables: null,
        };
    }
    const classified = syllables.filter((s) => s.classified);
    const uncertain = syllables.length - classified.length;
    const laghu = classified.filter((s) => s.weight === 'L').length;
    const guru = classified.filter((s) => s.weight === 'G').length;
    const matraTotal = classified.reduce((acc, s) => acc + s.matra, 0);
    let status = 'observed';
    let reportedTotal = matraTotal;
    if (!syllables.length) {
        status = 'unavailable';
        reportedTotal = null;
    } else if (uncertain > 0) {
        status = 'uncertain';
        reportedTotal = null;
    }
    return {
        original: text,
        status,
        language,
        anusvaraAddsWeight,
        policy: 'panini-pingala-matra-weight',
        formulaVersion: '1.0',
        matraCount: reportedTotal,
        classifiedSyllableCount: classified.length,
        uncertainSyllableCount: uncertain,
        laghuCount: laghu,
        guruCount: guru,
        pattern: syllables.map((s) => s.weight ?? '?').join(''),
        syllables,
    };
}
export const inspect_matras = inspectMatras;

/** Identify which roadmap offset-divergence causes occur between source and target. */
export function classifyOffsetDivergence(source, target) {
    const srcS = inspectUnicodeScalars(source).scalars;
    const tgtS = inspectUnicodeScalars(target).scalars;
    if (srcS === null || tgtS === null) {
        return {
            source,
            target,
            status: 'unavailable',
            sourceScalarCount: null,
            targetScalarCount: null,
            causes: [],
        };
    }
    const causes = [];
    if (srcS.length !== tgtS.length) causes.push('scalar-length-divergence');
    if (srcS.some((cp) => VIRAMA_SCALARS.has(cp)) || tgtS.some((cp) => VIRAMA_SCALARS.has(cp))) {
        causes.push('conjunct-expansion-contraction');
    }
    if (source.normalize('NFC') !== source || target.normalize('NFC') !== target) {
        causes.push('unicode-normalization-difference');
    }
    if (
        srcS.some((cp) => KHOJA_MARK_SCALARS.has(cp)) ||
        tgtS.some((cp) => KHOJA_MARK_SCALARS.has(cp))
    ) {
        causes.push('post-vowel-khoja-ordering');
    }
    if (
        srcS.some((cp) => VEDIC_ACCENT_SCALARS.has(cp)) ||
        tgtS.some((cp) => cp >= 0x0300 && cp <= 0x030f)
    ) {
        causes.push('vedic-accent-reattachment');
    }
    if (tgtS.some((cp) => cp >= 0xe0001 && cp <= 0xe007f)) {
        causes.push('embedded-exact-source-metadata');
    }
    if (
        source.includes('  ') ||
        target.includes('  ') ||
        source.trim() !== source ||
        target.trim() !== target
    ) {
        causes.push('whitespace-or-override-change');
    }
    const srcAks = inspectAksaras(source).count ?? 0;
    if (srcAks > 0 && Array.from(target).some((ch) => /[a-zA-Z]/.test(ch))) {
        causes.push('schwa-or-vowel-length-rewriting');
    }
    return {
        source,
        target,
        status: 'observed',
        sourceScalarCount: srcS.length,
        targetScalarCount: tgtS.length,
        causes,
    };
}
export const classify_offset_divergence = classifyOffsetDivergence;

/** Report declared conversion loss and exact-source recovery requirements. */
export function inspectConversionLoss(source, rendered, profile, direction = 'brahmic_to_latin') {
    const srcS = inspectUnicodeScalars(source).scalars;
    const tgtS = inspectUnicodeScalars(rendered).scalars;
    if (srcS === null || tgtS === null) {
        return {
            source,
            rendered,
            profile,
            direction,
            kind: 'unavailable',
            renderingIsInjective: null,
            hasEmbeddedMetadata: null,
            requiresEnvelopeForExactRecovery: null,
            collapsedDistinctions: [],
        };
    }
    const hasMeta = tgtS.some((cp) => cp >= 0xe0001 && cp <= 0xe007f);
    const collapsed = [];
    let injective = ['strictIast', 'iso15919Core', 'extendedIndic'].includes(profile);
    if (['hunterian', 'plainEnglish'].includes(profile)) {
        injective = false;
        collapsed.push('vowel-length-neutralization', 'diacritic-place-collapse', 'schwa-deletion');
    }
    if (direction === 'deva_to_gujr') {
        const fallbacks = [
            [0x0900, 'inverted-candrabindu-fallback'],
            [0x0904, 'awadhi-short-a-fallback'],
            [0x094e, 'prishthamatra-e-fallback'],
            [0x0978, 'marwari-dda-fallback'],
            [0x097d, 'glottal-stop-to-avagraha-fallback'],
            [0xa8fd, 'jain-om-fallback'],
        ];
        for (const [cp, label] of fallbacks) {
            if (srcS.includes(cp)) {
                injective = false;
                collapsed.push(label);
            }
        }
    } else if (direction === 'gujr_to_deva') {
        if (srcS.some((cp) => cp >= 0x0afb && cp <= 0x0aff)) {
            injective = false;
            collapsed.push('khoja-mark-fallback');
        }
    } else if (direction === 'brahmic_to_latin') {
        const shared = new Set([0x0900, 0xa8fd, 0x094e, 0x0953, 0x0954, 0x097d, 0x0abd]);
        if (srcS.some((cp) => shared.has(cp))) {
            injective = false;
            collapsed.push('shared-iast-token-overlap');
        }
        if (
            srcS.some((cp) => cp === 0x090b || cp === 0x090c || cp === 0x0933) &&
            profile === 'extendedIndic'
        ) {
            collapsed.push('vocalic-liquid-retroflex-overlap-unless-iso15919');
        }
    }
    return {
        source,
        rendered,
        profile,
        direction,
        kind: 'observed',
        renderingIsInjective: injective,
        hasEmbeddedMetadata: hasMeta,
        requiresEnvelopeForExactRecovery: !injective && !hasMeta,
        collapsedDistinctions: collapsed,
    };
}
export const inspect_conversion_loss = inspectConversionLoss;

/** Group Indic aksaras with Vedic/Khoja modifiers into atomic scalar intervals. */
export function inspectAtomicGroups(text) {
    const aksRes = inspectAksaras(text);
    if (aksRes.status !== 'observed') {
        return {
            original: text,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            groupCount: null,
            atomicGroupCount: null,
            vedicGroupCount: null,
            khojaGroupCount: null,
            groups: null,
            identityPartition: null,
        };
    }
    const groups = [];
    const identityPartition = [];
    let atomicCount = 0;
    let vedicCount = 0;
    let khojaCount = 0;
    for (const unit of aksRes.units) {
        const scalars = Array.from(unit.text, (ch) => ch.codePointAt(0));
        const hasVedic = scalars.some((cp) => VEDIC_ACCENT_SCALARS.has(cp));
        const hasKhoja = scalars.some((cp) => KHOJA_MARK_SCALARS.has(cp));
        const requiresAtomic = unit.end - unit.start > 1 || hasVedic || hasKhoja;
        if (requiresAtomic) atomicCount += 1;
        if (hasVedic) vedicCount += 1;
        if (hasKhoja) khojaCount += 1;
        let reason = null;
        if (hasVedic && hasKhoja) reason = 'vedic-and-khoja-reordering';
        else if (hasVedic) reason = 'vedic-accent-reattachment';
        else if (hasKhoja) reason = 'post-vowel-khoja-ordering';
        else if (unit.end - unit.start > 1) reason = 'multi-scalar-aksara-or-grapheme';
        groups.push({
            text: unit.text,
            start: unit.start,
            end: unit.end,
            script: unit.script,
            hasVedicMark: hasVedic,
            hasKhojaMark: hasKhoja,
            requiresAtomicGrouping: requiresAtomic,
            reason,
        });
        identityPartition.push([unit.start, unit.end, unit.start, unit.end]);
    }
    return {
        original: text,
        status: 'observed',
        reason: null,
        groupCount: groups.length,
        atomicGroupCount: atomicCount,
        vedicGroupCount: vedicCount,
        khojaGroupCount: khojaCount,
        groups,
        identityPartition,
    };
}
export const inspect_atomic_groups = inspectAtomicGroups;

/** Parse opt-in delimiter-marked protected spans with escaping and scalar alignment. */
export function parseProtectedSpans(
    text,
    openDelimiter = '[[',
    closeDelimiter = ']]',
    escape = '\\',
) {
    if (
        typeof openDelimiter !== 'string' ||
        typeof closeDelimiter !== 'string' ||
        typeof escape !== 'string'
    ) {
        throw new TypeError('Delimiters and escape must be strings');
    }
    if (!openDelimiter || !closeDelimiter || openDelimiter === closeDelimiter) {
        throw new RangeError('Open and close delimiters must be distinct non-empty strings');
    }
    if (escape && (escape === openDelimiter || escape === closeDelimiter)) {
        throw new RangeError('Escape token must differ from delimiters');
    }
    const srcRes = inspectUnicodeScalars(text);
    const openRes = inspectUnicodeScalars(openDelimiter);
    const closeRes = inspectUnicodeScalars(closeDelimiter);
    const escRes = inspectUnicodeScalars(escape);
    if (openRes.scalars === null || closeRes.scalars === null || escRes.scalars === null) {
        throw new RangeError('Delimiters and escape must be valid Unicode scalar strings');
    }
    const scalars = srcRes.scalars;
    if (scalars === null) {
        return {
            original: text,
            strippedText: null,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            issueOffset: null,
            openDelimiter,
            closeDelimiter,
            escape,
            spans: null,
            scalarPartition: null,
        };
    }
    const openS = openRes.scalars;
    const closeS = closeRes.scalars;
    const escS = escRes.scalars;
    const n = scalars.length;
    const oLen = openS.length;
    const cLen = closeS.length;
    const eLen = escS.length;
    const matches = (pos, seq) => {
        if (pos + seq.length > n) return false;
        for (let k = 0; k < seq.length; k += 1) {
            if (scalars[pos + k] !== seq[k]) return false;
        }
        return true;
    };
    const fromScalars = (arr) => arr.map((cp) => String.fromCodePoint(cp)).join('');
    const spans = [];
    const partition = [];
    const strippedScalars = [];
    let inProtected = false;
    let segOrigStart = 0;
    let segOutStart = 0;
    let segScalars = [];
    let pos = 0;
    while (pos < n) {
        if (eLen > 0 && matches(pos, escS)) {
            const after = pos + eLen;
            let tok = null;
            for (const cand of [escS, openS, closeS]) {
                if (matches(after, cand)) {
                    tok = cand;
                    break;
                }
            }
            if (tok !== null) {
                const outPos = strippedScalars.length;
                strippedScalars.push(...tok);
                segScalars.push(...tok);
                partition.push([pos, after + tok.length, outPos, outPos + tok.length]);
                pos = after + tok.length;
                continue;
            }
        }
        if (matches(pos, openS)) {
            if (inProtected) {
                return {
                    original: text,
                    strippedText: null,
                    status: 'unavailable',
                    reason: 'Nested protected delimiter',
                    issueOffset: pos,
                    openDelimiter,
                    closeDelimiter,
                    escape,
                    spans: null,
                    scalarPartition: null,
                };
            }
            if (segScalars.length > 0 || pos > segOrigStart) {
                spans.push({
                    kind: 'convertible',
                    text: fromScalars(segScalars),
                    originalStart: segOrigStart,
                    originalEnd: pos,
                    strippedStart: segOutStart,
                    strippedEnd: strippedScalars.length,
                });
            }
            const outPos = strippedScalars.length;
            partition.push([pos, pos + oLen, outPos, outPos]);
            inProtected = true;
            segOrigStart = pos;
            segOutStart = outPos;
            segScalars = [];
            pos += oLen;
            continue;
        }
        if (matches(pos, closeS)) {
            if (!inProtected) {
                return {
                    original: text,
                    strippedText: null,
                    status: 'unavailable',
                    reason: 'Unexpected closing protected delimiter',
                    issueOffset: pos,
                    openDelimiter,
                    closeDelimiter,
                    escape,
                    spans: null,
                    scalarPartition: null,
                };
            }
            const outPos = strippedScalars.length;
            spans.push({
                kind: 'protected',
                text: fromScalars(segScalars),
                originalStart: segOrigStart,
                originalEnd: pos + cLen,
                strippedStart: segOutStart,
                strippedEnd: outPos,
            });
            partition.push([pos, pos + cLen, outPos, outPos]);
            inProtected = false;
            segOrigStart = pos + cLen;
            segOutStart = outPos;
            segScalars = [];
            pos += cLen;
            continue;
        }
        const cp = scalars[pos];
        const outPos = strippedScalars.length;
        strippedScalars.push(cp);
        segScalars.push(cp);
        partition.push([pos, pos + 1, outPos, outPos + 1]);
        pos += 1;
    }
    if (inProtected) {
        return {
            original: text,
            strippedText: null,
            status: 'unavailable',
            reason: 'Unclosed protected delimiter',
            issueOffset: segOrigStart,
            openDelimiter,
            closeDelimiter,
            escape,
            spans: null,
            scalarPartition: null,
        };
    }
    if (segScalars.length > 0 || pos > segOrigStart) {
        spans.push({
            kind: 'convertible',
            text: fromScalars(segScalars),
            originalStart: segOrigStart,
            originalEnd: pos,
            strippedStart: segOutStart,
            strippedEnd: strippedScalars.length,
        });
    }
    return {
        original: text,
        strippedText: fromScalars(strippedScalars),
        status: 'observed',
        reason: null,
        issueOffset: null,
        openDelimiter,
        closeDelimiter,
        escape,
        spans,
        scalarPartition: partition,
    };
}
export const parse_protected_spans = parseProtectedSpans;

const ACCESSIBILITY_LANG_MAP = {
    auto: null,
    sanskrit: ['sa', 'Devanagari'],
    hindi: ['hi', 'Devanagari'],
    awadhi: ['awa', 'Devanagari'],
    braj: ['bra', 'Devanagari'],
    prakrit: ['pra', 'Devanagari'],
    gujarati: ['gu', 'Gujarati'],
    english: ['en', 'Latin'],
};

function isRtlScalar(cp) {
    return (
        (cp >= 0x0590 && cp <= 0x05ff) ||
        (cp >= 0x0600 && cp <= 0x06ff) ||
        (cp >= 0x0750 && cp <= 0x077f) ||
        (cp >= 0x08a0 && cp <= 0x08ff) ||
        (cp >= 0xfb50 && cp <= 0xfdff) ||
        (cp >= 0xfe70 && cp <= 0xfeff)
    );
}

/** Build logical reading-order runs with script/BCP-47 metadata without bidi reordering. */
export function inspectAccessibilityMetadata(text, language = 'auto') {
    if (typeof language !== 'string') throw new TypeError('language must be a string');
    const langKey = language.toLowerCase();
    if (!(langKey in ACCESSIBILITY_LANG_MAP)) {
        throw new RangeError(`Unsupported accessibility language declaration: ${language}`);
    }
    const scalarRes = inspectUnicodeScalars(text);
    if (scalarRes.scalars === null) {
        return {
            original: text,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            declaredLanguage: langKey,
            bidiReorderingApplied: false,
            hasMixedDirectionality: null,
            paragraphCount: null,
            lineCount: null,
            runs: null,
        };
    }
    const lines = text.split('\n');
    const runs = [];
    let paragraphIdx = 0;
    let inParagraph = false;
    let scalarCursor = 0;
    let readingIdx = 0;
    let hasLtr = false;
    let hasRtl = false;
    const langCfg = ACCESSIBILITY_LANG_MAP[langKey];
    for (let lineIdx = 0; lineIdx < lines.length; lineIdx += 1) {
        const line = lines[lineIdx];
        if (line.trim() === '') {
            if (inParagraph) {
                paragraphIdx += 1;
                inParagraph = false;
            }
        } else {
            inParagraph = true;
            const spanRes = inspectScriptSpans(line);
            for (const span of spanRes.spans) {
                const runScalars = Array.from(span.text, (ch) => ch.codePointAt(0));
                const hasRtlRun = runScalars.some((cp) => isRtlScalar(cp));
                const hasLtrRun = ['Devanagari', 'Gujarati', 'Latin'].includes(span.script);
                let directionality = 'neutral';
                if (hasRtlRun && !hasLtrRun) {
                    directionality = 'rtl';
                    hasRtl = true;
                } else if (hasLtrRun && !hasRtlRun) {
                    directionality = 'ltr';
                    hasLtr = true;
                } else if (hasLtrRun && hasRtlRun) {
                    directionality = 'mixed';
                    hasLtr = true;
                    hasRtl = true;
                }
                const bcp47 = langCfg !== null && span.script === langCfg[1] ? langCfg[0] : 'und';
                runs.push({
                    readingOrderIndex: readingIdx,
                    paragraphIndex: paragraphIdx,
                    lineIndex: lineIdx,
                    text: span.text,
                    start: scalarCursor + span.start,
                    end: scalarCursor + span.end,
                    script: span.script,
                    bcp47LanguageTag: bcp47,
                    directionality,
                });
                readingIdx += 1;
            }
        }
        scalarCursor += Array.from(line).length + (lineIdx + 1 < lines.length ? 1 : 0);
    }
    const paraCount = paragraphIdx + (inParagraph ? 1 : 0);
    return {
        original: text,
        status: 'observed',
        reason: null,
        declaredLanguage: langKey,
        bidiReorderingApplied: false,
        hasMixedDirectionality: hasLtr && hasRtl,
        paragraphCount: paraCount,
        lineCount: lines.length,
        runs,
    };
}
export const inspect_accessibility_metadata = inspectAccessibilityMetadata;
