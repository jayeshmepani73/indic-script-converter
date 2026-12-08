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
