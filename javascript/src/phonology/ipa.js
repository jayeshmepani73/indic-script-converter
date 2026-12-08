/** IPA phonemic/phonetic tokenizer, natural-class profile, and entropy analyzer. */

import { inspectUnicodeScalars } from '../text-inspection.js';

const VOWELS = new Set(Array.from('aeiouyøœɛɔæɑɒʌəɘɵɤɯɪʏʊɐɜɞɨʉɚɝ'));
const PLOSIVES = new Set(Array.from('pbtdʈɖcɟkɡgqɢʔɓɗʄɠʛ'));
const AFFRICATE_LIGATURES = new Set(Array.from('ʧʤʦʣʨʥ'));
const SIBILANTS = new Set(Array.from('szʃʒʂʐɕʑ'));
const FRICATIVES = new Set(Array.from('ɸβfvθðszʃʒʂʐɕʑçʝxɣχʁħʕhɦɬɮ'));
const NASALS = new Set(Array.from('mɱnɳɲŋɴ'));
const LIQUIDS = new Set(Array.from('rɾɽʀlɭʎʟ'));
const GLIDES = new Set(Array.from('jwʋɰɥɹɻ'));
const MODIFIER_LETTERS = new Set(Array.from('ʰʱʷʲˠˤːˑʼⁿˡ'));
const TIE_BARS = new Set([0x0361, 0x035c]);

function isCombiningMark(cp) {
    return (
        (cp >= 0x0300 && cp <= 0x036f) ||
        (cp >= 0x1ab0 && cp <= 0x1aff) ||
        (cp >= 0x1dc0 && cp <= 0x1dff)
    );
}

function isIpaBase(ch) {
    return (
        VOWELS.has(ch) ||
        PLOSIVES.has(ch) ||
        AFFRICATE_LIGATURES.has(ch) ||
        FRICATIVES.has(ch) ||
        NASALS.has(ch) ||
        LIQUIDS.has(ch) ||
        GLIDES.has(ch)
    );
}

function classifySegment(seg) {
    if (seg.includes('͡') || seg.includes('͜')) return 'affricate';
    const base = Array.from(seg)[0];
    if (AFFRICATE_LIGATURES.has(base)) return 'affricate';
    if (VOWELS.has(base)) return 'vowel';
    if (PLOSIVES.has(base)) return 'plosive';
    if (SIBILANTS.has(base)) return 'sibilant';
    if (FRICATIVES.has(base)) return 'fricative';
    if (NASALS.has(base)) return 'nasal';
    if (LIQUIDS.has(base)) return 'liquid';
    if (GLIDES.has(base)) return 'glide';
    return null;
}

/** Tokenize IPA (/phonemic/ or [phonetic]) text and compute natural-class and entropy stats. */
export function inspectIpa(ipaText) {
    const scalarRes = inspectUnicodeScalars(ipaText);
    if (scalarRes.scalars === null) {
        return {
            original: ipaText,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            notation: null,
            body: null,
            segments: null,
            unclassifiedTokens: null,
            segmentCount: null,
            classifiedCount: null,
            vowelCount: null,
            consonantCount: null,
            syllabicConsonantCount: null,
            vowelToConsonantRatio: null,
            naturalClassCounts: null,
            naturalClassDensities: null,
            phonemeEntropyBits: null,
            primaryStressCount: null,
            secondaryStressCount: null,
            syllableBoundaryCount: null,
            lengthMarkCount: null,
            provenance: 'International Phonetic Association (IPA) Chart',
        };
    }
    const trimmed = ipaText.trim();
    let notation = 'unspecified';
    let body = trimmed;
    if (trimmed.length >= 2 && trimmed.startsWith('/') && trimmed.endsWith('/')) {
        notation = 'phonemic';
        body = trimmed.slice(1, -1);
    } else if (trimmed.length >= 2 && trimmed.startsWith('[') && trimmed.endsWith(']')) {
        notation = 'phonetic';
        body = trimmed.slice(1, -1);
    }
    const chars = Array.from(body);
    const n = chars.length;
    let i = 0;
    const segments = [];
    const unclassified = [];
    let primaryStress = 0;
    let secondaryStress = 0;
    let syllableBreaks = 0;
    let lengthMarks = 0;
    let syllabicConsonants = 0;
    while (i < n) {
        const ch = chars[i];
        if (/\s/u.test(ch)) {
            i += 1;
            continue;
        }
        if (ch === 'ˈ') {
            primaryStress += 1;
            i += 1;
            continue;
        }
        if (ch === 'ˌ') {
            secondaryStress += 1;
            i += 1;
            continue;
        }
        if (ch === '.') {
            syllableBreaks += 1;
            i += 1;
            continue;
        }
        if (isIpaBase(ch)) {
            const start = i;
            i += 1;
            while (i < n && isCombiningMark(chars[i].codePointAt(0))) {
                if (TIE_BARS.has(chars[i].codePointAt(0))) {
                    i += 1;
                    if (i < n && isIpaBase(chars[i])) i += 1;
                } else {
                    i += 1;
                }
            }
            while (
                i < n &&
                (MODIFIER_LETTERS.has(chars[i]) || isCombiningMark(chars[i].codePointAt(0)))
            ) {
                if (chars[i] === 'ː' || chars[i] === 'ˑ') lengthMarks += 1;
                i += 1;
            }
            const seg = chars.slice(start, i).join('');
            const natClass = classifySegment(seg);
            const isSyllabicCons = seg.includes('\u0329') && natClass !== 'vowel';
            if (isSyllabicCons) syllabicConsonants += 1;
            segments.push({
                segment: seg,
                naturalClass: natClass,
                isVowel: natClass === 'vowel',
                isSyllabicConsonant: isSyllabicCons,
                hasLengthMark: seg.includes('ː') || seg.includes('ˑ'),
            });
            continue;
        }
        unclassified.push(ch);
        i += 1;
    }
    if (segments.length === 0 && unclassified.length === 0) {
        return {
            original: ipaText,
            status: 'unavailable',
            reason: 'No IPA segments present',
            notation,
            body,
            segments: [],
            unclassifiedTokens: [],
            segmentCount: 0,
            classifiedCount: 0,
            vowelCount: 0,
            consonantCount: 0,
            syllabicConsonantCount: 0,
            vowelToConsonantRatio: null,
            naturalClassCounts: null,
            naturalClassDensities: null,
            phonemeEntropyBits: null,
            primaryStressCount: primaryStress,
            secondaryStressCount: secondaryStress,
            syllableBoundaryCount: syllableBreaks,
            lengthMarkCount: lengthMarks,
            provenance: 'International Phonetic Association (IPA) Chart',
        };
    }
    const classCounts = {
        vowel: 0,
        plosive: 0,
        affricate: 0,
        sibilant: 0,
        fricative: 0,
        nasal: 0,
        liquid: 0,
        glide: 0,
    };
    const freq = new Map();
    for (const item of segments) {
        const nc = item.naturalClass;
        if (nc !== null) {
            classCounts[nc] += 1;
            if (nc === 'sibilant') classCounts.fricative += 1;
            freq.set(item.segment, (freq.get(item.segment) ?? 0) + 1);
        }
    }
    const classified = segments.length;
    const vowels = classCounts.vowel;
    const consonants = classified - vowels;
    const vcRatio = consonants > 0 ? vowels / consonants : null;
    const densities =
        classified > 0
            ? Object.fromEntries(Object.entries(classCounts).map(([k, v]) => [k, v / classified]))
            : null;
    let entropy = null;
    if (classified > 0) {
        entropy = 0;
        for (const count of freq.values()) {
            const p = count / classified;
            entropy -= p * Math.log2(p);
        }
    }
    const status = unclassified.length > 0 ? 'uncertain' : 'observed';
    const reason = unclassified.length > 0 ? 'Contains unclassified IPA symbols' : null;
    return {
        original: ipaText,
        status,
        reason,
        notation,
        body,
        segments,
        unclassifiedTokens: unclassified,
        segmentCount: segments.length + unclassified.length,
        classifiedCount: classified,
        vowelCount: vowels,
        consonantCount: consonants,
        syllabicConsonantCount: syllabicConsonants,
        vowelToConsonantRatio: vcRatio,
        naturalClassCounts: classCounts,
        naturalClassDensities: densities,
        phonemeEntropyBits: entropy,
        primaryStressCount: primaryStress,
        secondaryStressCount: secondaryStress,
        syllableBoundaryCount: syllableBreaks,
        lengthMarkCount: lengthMarks,
        provenance: 'International Phonetic Association (IPA) Chart',
    };
}
export const inspect_ipa = inspectIpa;
