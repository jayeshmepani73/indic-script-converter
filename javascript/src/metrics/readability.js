import {
    inspectAksaras,
    inspectConjuncts,
    inspectMatras,
    inspectSyllables,
} from '../indic-inspection.js';
import { inspectNormalizationLayers, inspectTextCounts } from '../text-inspection.js';

const MAX_COUNT = 9007199254740991;

function validateCounts(...counts) {
    if (counts.some((c) => !Number.isSafeInteger(c) || c < 0 || c > MAX_COUNT)) {
        throw new RangeError('Counts must be nonnegative safe integers');
    }
}

/** Flesch-Kincaid Grade Level (0.39 * W/S + 11.8 * Sy/W - 15.59). */
export function fleschKincaidGrade(words, sentences, syllables) {
    validateCounts(words, sentences, syllables);
    const base = {
        formula: 'FKGL',
        formulaVersion: '1.0',
        language: 'en',
        words,
        sentences,
        syllables,
        unit: 'grade level',
    };
    if (!words || !sentences) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Words and sentences must be positive',
            wordsPerSentence: null,
            syllablesPerWord: null,
        };
    }
    const wps = words / sentences;
    const spw = syllables / words;
    return {
        ...base,
        kind: 'observed',
        value: 0.39 * wps + 11.8 * spw - 15.59,
        reason: null,
        wordsPerSentence: wps,
        syllablesPerWord: spw,
    };
}
export const flesch_kincaid_grade = fleschKincaidGrade;

/** Flesch Reading Ease (206.835 - 1.015 * W/S - 84.6 * Sy/W). */
export function fleschReadingEase(words, sentences, syllables) {
    validateCounts(words, sentences, syllables);
    const base = {
        formula: 'FRE',
        formulaVersion: '1.0',
        language: 'en',
        words,
        sentences,
        syllables,
        unit: 'ease score',
    };
    if (!words || !sentences) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Words and sentences must be positive',
            wordsPerSentence: null,
            syllablesPerWord: null,
        };
    }
    const wps = words / sentences;
    const spw = syllables / words;
    return {
        ...base,
        kind: 'observed',
        value: 206.835 - 1.015 * wps - 84.6 * spw,
        reason: null,
        wordsPerSentence: wps,
        syllablesPerWord: spw,
    };
}
export const flesch_reading_ease = fleschReadingEase;

/** Gunning Fog Index (0.4 * (W/S + 100 * C/W)). */
export function gunningFogIndex(words, sentences, complexWords) {
    validateCounts(words, sentences, complexWords);
    if (complexWords > words) {
        throw new RangeError('Complex word count cannot exceed word count');
    }
    const base = {
        formula: 'GFI',
        formulaVersion: '1.0',
        language: 'en',
        words,
        sentences,
        complexWords,
        unit: 'years of education',
    };
    if (!words || !sentences) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Words and sentences must be positive',
            wordsPerSentence: null,
            complexWordPercentage: null,
        };
    }
    const wps = words / sentences;
    const cwp = (100 * complexWords) / words;
    return {
        ...base,
        kind: 'observed',
        value: 0.4 * (wps + cwp),
        reason: null,
        wordsPerSentence: wps,
        complexWordPercentage: cwp,
    };
}
export const gunning_fog_index = gunningFogIndex;

/** Coleman-Liau Index (0.0588 * L - 0.296 * S - 15.8). */
export function colemanLiauIndex(words, sentences, letters) {
    validateCounts(words, sentences, letters);
    const base = {
        formula: 'CLI',
        formulaVersion: '1.0',
        language: 'en',
        words,
        sentences,
        letters,
        unit: 'grade level',
    };
    if (!words) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Word count must be positive',
            lettersPer100Words: null,
            sentencesPer100Words: null,
        };
    }
    const l100 = (100 * letters) / words;
    const s100 = (100 * sentences) / words;
    return {
        ...base,
        kind: 'observed',
        value: 0.0588 * l100 - 0.296 * s100 - 15.8,
        reason: null,
        lettersPer100Words: l100,
        sentencesPer100Words: s100,
    };
}
export const coleman_liau_index = colemanLiauIndex;

/** Automated Readability Index (4.71 * Ch/W + 0.5 * W/S - 21.43). */
export function automatedReadabilityIndex(words, sentences, characters) {
    validateCounts(words, sentences, characters);
    const base = {
        formula: 'ARI',
        formulaVersion: '1.0',
        language: 'en',
        words,
        sentences,
        characters,
        unit: 'grade level',
    };
    if (!words || !sentences) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Words and sentences must be positive',
            charactersPerWord: null,
            wordsPerSentence: null,
        };
    }
    const cpw = characters / words;
    const wps = words / sentences;
    return {
        ...base,
        kind: 'observed',
        value: 4.71 * cpw + 0.5 * wps - 21.43,
        reason: null,
        charactersPerWord: cpw,
        wordsPerSentence: wps,
    };
}
export const automated_readability_index = automatedReadabilityIndex;

/** SMOG Index (1.0430 * sqrt(P * 30 / S) + 3.1291 or simplified 3 + sqrt(P)). */
export function smogIndex(sentences, complexWords, simplified = false) {
    validateCounts(sentences, complexWords);
    if (typeof simplified !== 'boolean') {
        throw new TypeError('Simplified flag must be a boolean');
    }
    const base = {
        formula: 'SMOG',
        formulaVersion: '1.0',
        language: 'en',
        sentences,
        complexWords,
        simplified,
        unit: 'grade level',
    };
    if (!simplified && !sentences) {
        return {
            ...base,
            kind: 'unavailable',
            value: null,
            reason: 'Sentence count must be positive',
            normalizedPolysyllables: null,
        };
    }
    if (simplified) {
        return {
            ...base,
            kind: 'observed',
            value: 3 + Math.sqrt(complexWords),
            reason: null,
            normalizedPolysyllables: complexWords,
        };
    }
    const norm = (complexWords * 30) / sentences;
    return {
        ...base,
        kind: 'observed',
        value: 1.043 * Math.sqrt(norm) + 3.1291,
        reason: null,
        normalizedPolysyllables: norm,
    };
}
export const smog_index = smogIndex;

/** Compute Matra Complexity Index: 100 * heavy / classified (roadmap eq.). */
export function matraComplexityIndex(heavySyllables, classifiedSyllables, uncertainSyllables = 0) {
    validateCounts(heavySyllables, classifiedSyllables, uncertainSyllables);
    if (heavySyllables > classifiedSyllables) {
        throw new RangeError('heavySyllables cannot exceed classifiedSyllables');
    }
    const base = {
        formula: 'MCI',
        formulaVersion: '1.0',
        heavySyllables,
        classifiedSyllables,
        uncertainSyllables,
        numerator: heavySyllables,
        denominator: classifiedSyllables,
        unit: 'percentage',
    };
    if (!classifiedSyllables) {
        return { ...base, kind: 'unavailable', value: null, reason: 'No classified syllables' };
    }
    return {
        ...base,
        kind: 'observed',
        value: (100 * heavySyllables) / classifiedSyllables,
        reason: null,
    };
}
export const matra_complexity_index = matraComplexityIndex;

/** Compute Sinha et al. (COLING 2012) Hindi readability RH1, RH2, AWL, PSW, JUK. */
export function hindiReadabilityFromCounts(
    visualUnits,
    words,
    polysyllabicWords,
    conjunctBonds,
    sentences,
) {
    validateCounts(visualUnits, words, polysyllabicWords, conjunctBonds, sentences);
    if (polysyllabicWords > words) {
        throw new RangeError('polysyllabicWords cannot exceed words');
    }
    const awl = words ? visualUnits / words : null;
    const juk = sentences ? (50 * conjunctBonds) / sentences : null;
    const rh1 = awl !== null ? -2.34 + 2.14 * awl + 0.01 * polysyllabicWords : null;
    const rh2 = awl !== null && juk !== null ? 0.211 + 1.37 * awl + 0.005 * juk : null;
    return {
        formula: 'Sinha-2012-Hindi',
        formulaVersion: '1.0',
        language: 'hi',
        calibratedWordRange: [400, 1000],
        rmse: { rh1: 1.04, rh2: 0.81 },
        shortTextWarning: words < 400 || words > 1000,
        visualUnits,
        words,
        polysyllabicWords,
        conjunctBonds,
        sentences,
        awl: {
            kind: awl !== null ? 'observed' : 'unavailable',
            value: awl,
            numerator: visualUnits,
            denominator: words,
            reason: awl !== null ? null : 'No words supplied',
        },
        psw: { kind: 'observed', value: polysyllabicWords, unit: 'words' },
        juk: {
            kind: juk !== null ? 'observed' : 'unavailable',
            value: juk,
            numerator: conjunctBonds * 50,
            denominator: sentences,
            reason: juk !== null ? null : 'No sentences supplied',
        },
        rh1: {
            kind: rh1 !== null ? 'observed' : 'unavailable',
            value: rh1,
            reason: rh1 !== null ? null : 'No words supplied',
        },
        rh2: {
            kind: rh2 !== null ? 'observed' : 'unavailable',
            value: rh2,
            reason: rh2 !== null ? null : words ? 'No sentences supplied' : 'No words supplied',
        },
    };
}
export const hindi_readability_from_counts = hindiReadabilityFromCounts;

const SYLLABLE_LANGUAGES = new Set(['sanskrit', 'hindi', 'gujarati', 'awadhi', 'braj', 'prakrit']);

function polysyllabicWhitespaceWords(aksUnits, sylList) {
    const wordRanges = [];
    let curStart = null;
    let curEnd = 0;
    let hasAksara = false;
    for (const u of aksUnits) {
        if (u.category === 'whitespace') {
            if (curStart !== null && hasAksara) {
                wordRanges.push([curStart, curEnd]);
            }
            curStart = null;
            hasAksara = false;
        } else {
            if (curStart === null) {
                curStart = u.start;
            }
            curEnd = u.end;
            if (u.isAksara) {
                hasAksara = true;
            }
        }
    }
    if (curStart !== null && hasAksara) {
        wordRanges.push([curStart, curEnd]);
    }
    const classified = sylList.filter((s) => s.classified);
    let count = 0;
    let sIdx = 0;
    for (const [wStart, wEnd] of wordRanges) {
        while (sIdx < classified.length && classified[sIdx].start < wStart) {
            sIdx += 1;
        }
        let sylInWord = 0;
        let j = sIdx;
        while (j < classified.length && classified[j].start < wEnd) {
            sylInWord += 1;
            j += 1;
        }
        sIdx = j;
        if (sylInWord > 2) {
            count += 1;
        }
    }
    return count;
}

/** Compute structural readability metrics from original Brahmic text (Hindi RH1/RH2 strictly gated). */
export function indicReadability(text, language = 'hindi') {
    if (typeof language !== 'string' || !SYLLABLE_LANGUAGES.has(language)) {
        throw new RangeError(`Unsupported syllable language profile: ${language}`);
    }
    const aks = inspectAksaras(text);
    if (aks.status !== 'observed') {
        return {
            original: text,
            language,
            kind: 'unavailable',
            reason: 'Invalid Unicode scalar input',
        };
    }
    const conj = inspectConjuncts(text);
    const syl = inspectSyllables(text, language);
    const mat = inspectMatras(text, language);
    const counts = inspectTextCounts(text);
    const mci = matraComplexityIndex(
        mat.guruCount,
        mat.classifiedSyllableCount,
        mat.uncertainSyllableCount,
    );
    const visualUnits = aks.count;
    const words = conj.wordCount;
    const sentences = counts.sentenceCount;
    const polysyllabic = polysyllabicWhitespaceWords(aks.units, syl.syllables);
    const conjunctBonds = conj.conjunctBondCount;
    if (language === 'hindi') {
        return {
            original: text,
            language,
            kind: 'observed',
            mci,
            ...hindiReadabilityFromCounts(
                visualUnits,
                words,
                polysyllabic,
                conjunctBonds,
                sentences,
            ),
        };
    }
    const awl = words ? visualUnits / words : null;
    const juk = sentences ? (50 * conjunctBonds) / sentences : null;
    const naReason = `Hindi readability coefficients are not validated for ${language}`;
    return {
        original: text,
        language,
        kind: 'observed',
        formula: 'Indic-Structural-Unvalidated-RH',
        formulaVersion: '1.0',
        visualUnits,
        words,
        polysyllabicWords: polysyllabic,
        conjunctBonds,
        sentences,
        mci,
        awl: {
            kind: awl !== null ? 'observed' : 'unavailable',
            value: awl,
            numerator: visualUnits,
            denominator: words,
            reason: awl !== null ? null : 'No words supplied',
        },
        psw: { kind: 'observed', value: polysyllabic, unit: 'words' },
        juk: {
            kind: juk !== null ? 'observed' : 'unavailable',
            value: juk,
            numerator: conjunctBonds * 50,
            denominator: sentences,
            reason: juk !== null ? null : 'No sentences supplied',
        },
        rh1: { kind: 'N/A', value: null, reason: naReason },
        rh2: { kind: 'N/A', value: null, reason: naReason },
    };
}
export const indic_readability = indicReadability;

const HRS_LONG_MATRAS = new Set([0x093e, 0x0940, 0x0942, 0x0947, 0x0948, 0x094b, 0x094c]);
const HRS_SENTENCE_TERMINATORS = new Set([0x0964, 0x0965, 0x2e, 0x21, 0x3f]);
const HRS_WHITESPACE = new Set([
    0x09, 0x0a, 0x0b, 0x0c, 0x0d, 0x20, 0x85, 0xa0, 0x1680, 0x2028, 0x2029, 0x202f, 0x205f, 0x3000,
]);

function isHrsWs(cp) {
    return HRS_WHITESPACE.has(cp) || (cp >= 0x2000 && cp <= 0x200a);
}

function isHrsIndVowel(cp) {
    return cp >= 0x0904 && cp <= 0x0914;
}

function isHrsConsonant(cp) {
    return (cp >= 0x0915 && cp <= 0x0939) || (cp >= 0x0958 && cp <= 0x095f);
}

function isHrsMatra(cp) {
    return (
        (cp >= 0x093e && cp <= 0x094c) ||
        cp === 0x094e ||
        cp === 0x094f ||
        (cp >= 0x0955 && cp <= 0x0957)
    );
}

function roundHalfUp(value, factor) {
    const rounded = Math.floor(value * factor + 0.5) / factor;
    return rounded === 0 ? 0 : rounded;
}

const HRS_SOURCES =
    'Chaudhary et al. (2026) IJCRM 5(3):702-705 (Zenodo 20522230) and ' +
    'hindi-readability v0.3.0 executable formulas.py/script.py';
const HRS_WARNING =
    'Validated by original authors on a 49-sentence corpus (Pearson r=0.81, MAE=1.67 grades); ' +
    'not independent proof of broad generalization; matraComplexity is long-vowel sign ratio, ' +
    'distinct from heavy-syllable MCI';

/** Compute reconciled Hindi Readability Score (HRS), HGL, and HCI from Devanagari counts. */
export function hindiHrsFromCounts(
    words,
    sentences,
    orthographicSyllables,
    conjunctBonds,
    totalMatras,
    longMatras,
) {
    validateCounts(words, sentences, orthographicSyllables, conjunctBonds, totalMatras, longMatras);
    if (longMatras > totalMatras) {
        throw new RangeError('Long matra count cannot exceed total matra count');
    }

    const base = {
        formula: 'Hindi-Readability-Score-HRS',
        formulaVersion: 'hindi-readability-v0.3.0',
        language: 'hi',
        reconciledSources: HRS_SOURCES,
        calibrationWarning: HRS_WARNING,
        words,
        sentences,
        orthographicSyllables,
        conjunctBonds,
        totalMatras,
        longMatras,
        matraComplexityZeroFallback: totalMatras === 0,
    };
    let unavailableReason = null;
    if (!words) unavailableReason = 'No words supplied';
    else if (!sentences) unavailableReason = 'No sentences supplied';
    else if (!orthographicSyllables) unavailableReason = 'No Devanagari syllable nuclei supplied';

    if (unavailableReason !== null) {
        const naSub = () => ({ kind: 'unavailable', value: null, reason: unavailableReason });
        return {
            ...base,
            kind: 'unavailable',
            reason: unavailableReason,
            avgSyllablesPerWord: null,
            avgWordsPerSentence: null,
            conjunctsPerWord: null,
            conjunctsPer100Words: null,
            matraComplexity: null,
            rawHrs: null,
            clippedToBounds: null,
            hrs: naSub(),
            hgl: naSub(),
            hci: naSub(),
        };
    }

    const asw = orthographicSyllables / words;
    const aws = words / sentences;
    const cpw = conjunctBonds / words;
    const cp100 = (conjunctBonds * 100) / words;
    const mc = totalMatras > 0 ? longMatras / totalMatras : 0;
    const rawHrs = 206.0 - 60.0 * asw - 1.8 * aws - 70.0 * cpw - 8.0 * mc;
    const clipped = Math.max(0, Math.min(100, rawHrs));
    const hrsVal = roundHalfUp(clipped, 100);
    const rawHgl = 10.083 - 0.1088 * hrsVal;
    const grade = Math.max(1, Math.min(13, rawHgl >= 0 ? Math.floor(rawHgl + 0.5) : 1));
    const rawHci =
        0.4 * (Math.min(asw, 5) / 5) +
        0.2 * (Math.min(aws, 30) / 30) +
        0.25 * Math.min(cpw, 1) +
        0.15 * mc;
    const hciVal = roundHalfUp(rawHci, 10000);

    return {
        ...base,
        kind: 'observed',
        reason: null,
        avgSyllablesPerWord: asw,
        avgWordsPerSentence: aws,
        conjunctsPerWord: cpw,
        conjunctsPer100Words: cp100,
        matraComplexity: mc,
        rawHrs,
        clippedToBounds: rawHrs < 0 || rawHrs > 100,
        hrs: {
            kind: 'observed',
            value: hrsVal,
            rawValue: rawHrs,
            unit: 'ease score (0-100)',
            reason: null,
        },
        hgl: {
            kind: 'observed',
            value: grade,
            rawValue: rawHgl,
            unit: 'CBSE grade (1-13)',
            reason: null,
        },
        hci: {
            kind: 'observed',
            value: hciVal,
            rawValue: rawHci,
            unit: 'complexity index (0-1)',
            reason: null,
        },
    };
}
export const hindi_hrs_from_counts = hindiHrsFromCounts;

/** Compute opt-in reconciled Hindi-only HRS, HGL, and HCI from Devanagari text. */
export function hindiHrs(text, language = 'hindi') {
    if (typeof language !== 'string' || !SYLLABLE_LANGUAGES.has(language)) {
        throw new RangeError(`Unsupported syllable language profile: ${language}`);
    }
    if (language !== 'hindi') {
        const naReason = `HRS is calibrated for Hindi Devanagari only and does not apply to ${language}`;
        const naSub = () => ({ kind: 'N/A', value: null, reason: naReason });
        return {
            original: text,
            profile: language,
            normalization: 'NFC',
            kind: 'N/A',
            reason: naReason,
            formula: 'Hindi-Readability-Score-HRS',
            formulaVersion: 'hindi-readability-v0.3.0',
            language: 'hi',
            reconciledSources: HRS_SOURCES,
            calibrationWarning: HRS_WARNING,
            hrs: naSub(),
            hgl: naSub(),
            hci: naSub(),
        };
    }

    const layer = inspectNormalizationLayers(text, 'NFC');
    if (layer.status !== 'observed') {
        const unavailReason = 'Invalid Unicode scalar input';
        const naSub = () => ({ kind: 'unavailable', value: null, reason: unavailReason });
        return {
            original: text,
            profile: language,
            normalization: 'NFC',
            kind: 'unavailable',
            reason: unavailReason,
            formula: 'Hindi-Readability-Score-HRS',
            formulaVersion: 'hindi-readability-v0.3.0',
            language: 'hi',
            reconciledSources: HRS_SOURCES,
            calibrationWarning: HRS_WARNING,
            hrs: naSub(),
            hgl: naSub(),
            hci: naSub(),
        };
    }

    const cps = Array.from(layer.normalized, (ch) => ch.codePointAt(0));
    const n = cps.length;
    let words = 0;
    let inWord = false;
    let sentences = 0;
    let inSentence = false;
    let orthSyl = 0;
    let conjuncts = 0;
    let totalMatras = 0;
    let longMatras = 0;
    for (let i = 0; i < n; i += 1) {
        const cp = cps[i];
        const ws = isHrsWs(cp);
        if (ws) {
            inWord = false;
        } else if (!inWord) {
            words += 1;
            inWord = true;
        }
        if (HRS_SENTENCE_TERMINATORS.has(cp)) {
            if (inSentence) {
                sentences += 1;
                inSentence = false;
            }
        } else if (!ws) {
            inSentence = true;
        }

        if (isHrsIndVowel(cp)) {
            orthSyl += 1;
        } else if (isHrsConsonant(cp)) {
            if (!(i + 1 < n && cps[i + 1] === 0x094d)) {
                orthSyl += 1;
            }
        } else if (isHrsMatra(cp)) {
            totalMatras += 1;
            if (HRS_LONG_MATRAS.has(cp)) {
                longMatras += 1;
            }
        } else if (cp === 0x094d && i + 1 < n && isHrsConsonant(cps[i + 1])) {
            conjuncts += 1;
        }
    }
    if (inSentence) {
        sentences += 1;
    }

    return {
        original: text,
        profile: language,
        normalization: 'NFC',
        ...hindiHrsFromCounts(words, sentences, orthSyl, conjuncts, totalMatras, longMatras),
    };
}
export const hindi_hrs = hindiHrs;
