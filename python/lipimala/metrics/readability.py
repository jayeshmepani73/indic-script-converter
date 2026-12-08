"""Latin-script readability baseline formulas on caller-supplied counts."""

import math

_MAX_COUNT = 9007199254740991


def _validate_counts(*counts: int) -> None:
    if any(type(c) is not int or c < 0 or c > _MAX_COUNT for c in counts):
        raise ValueError('Counts must be nonnegative safe integers')


def flesch_kincaid_grade(words: int, sentences: int, syllables: int) -> dict:
    """Compute Flesch-Kincaid Grade Level (0.39 * W/S + 11.8 * Sy/W - 15.59)."""
    _validate_counts(words, sentences, syllables)
    base = {
        'formula': 'FKGL',
        'formulaVersion': '1.0',
        'language': 'en',
        'words': words,
        'sentences': sentences,
        'syllables': syllables,
        'unit': 'grade level',
    }
    if not words or not sentences:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Words and sentences must be positive',
            'wordsPerSentence': None,
            'syllablesPerWord': None,
        }
    wps = words / sentences
    spw = syllables / words
    return {
        **base,
        'kind': 'observed',
        'value': 0.39 * wps + 11.8 * spw - 15.59,
        'reason': None,
        'wordsPerSentence': wps,
        'syllablesPerWord': spw,
    }


def flesch_reading_ease(words: int, sentences: int, syllables: int) -> dict:
    """Compute Flesch Reading Ease (206.835 - 1.015 * W/S - 84.6 * Sy/W)."""
    _validate_counts(words, sentences, syllables)
    base = {
        'formula': 'FRE',
        'formulaVersion': '1.0',
        'language': 'en',
        'words': words,
        'sentences': sentences,
        'syllables': syllables,
        'unit': 'ease score',
    }
    if not words or not sentences:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Words and sentences must be positive',
            'wordsPerSentence': None,
            'syllablesPerWord': None,
        }
    wps = words / sentences
    spw = syllables / words
    return {
        **base,
        'kind': 'observed',
        'value': 206.835 - 1.015 * wps - 84.6 * spw,
        'reason': None,
        'wordsPerSentence': wps,
        'syllablesPerWord': spw,
    }


def gunning_fog_index(words: int, sentences: int, complex_words: int) -> dict:
    """Compute Gunning Fog Index (0.4 * (W/S + 100 * C/W))."""
    _validate_counts(words, sentences, complex_words)
    if complex_words > words:
        raise ValueError('Complex word count cannot exceed word count')
    base = {
        'formula': 'GFI',
        'formulaVersion': '1.0',
        'language': 'en',
        'words': words,
        'sentences': sentences,
        'complexWords': complex_words,
        'unit': 'years of education',
    }
    if not words or not sentences:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Words and sentences must be positive',
            'wordsPerSentence': None,
            'complexWordPercentage': None,
        }
    wps = words / sentences
    cwp = 100.0 * complex_words / words
    return {
        **base,
        'kind': 'observed',
        'value': 0.4 * (wps + cwp),
        'reason': None,
        'wordsPerSentence': wps,
        'complexWordPercentage': cwp,
    }


def coleman_liau_index(words: int, sentences: int, letters: int) -> dict:
    """Compute Coleman-Liau Index (0.0588 * L - 0.296 * S - 15.8)."""
    _validate_counts(words, sentences, letters)
    base = {
        'formula': 'CLI',
        'formulaVersion': '1.0',
        'language': 'en',
        'words': words,
        'sentences': sentences,
        'letters': letters,
        'unit': 'grade level',
    }
    if not words:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Word count must be positive',
            'lettersPer100Words': None,
            'sentencesPer100Words': None,
        }
    l_100 = 100.0 * letters / words
    s_100 = 100.0 * sentences / words
    return {
        **base,
        'kind': 'observed',
        'value': 0.0588 * l_100 - 0.296 * s_100 - 15.8,
        'reason': None,
        'lettersPer100Words': l_100,
        'sentencesPer100Words': s_100,
    }


def automated_readability_index(words: int, sentences: int, characters: int) -> dict:
    """Compute Automated Readability Index (4.71 * Ch/W + 0.5 * W/S - 21.43)."""
    _validate_counts(words, sentences, characters)
    base = {
        'formula': 'ARI',
        'formulaVersion': '1.0',
        'language': 'en',
        'words': words,
        'sentences': sentences,
        'characters': characters,
        'unit': 'grade level',
    }
    if not words or not sentences:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Words and sentences must be positive',
            'charactersPerWord': None,
            'wordsPerSentence': None,
        }
    cpw = characters / words
    wps = words / sentences
    return {
        **base,
        'kind': 'observed',
        'value': 4.71 * cpw + 0.5 * wps - 21.43,
        'reason': None,
        'charactersPerWord': cpw,
        'wordsPerSentence': wps,
    }


def smog_index(sentences: int, complex_words: int, simplified: bool = False) -> dict:
    """Compute SMOG Index (1.0430 * sqrt(P * 30 / S) + 3.1291 or simplified 3 + sqrt(P))."""
    _validate_counts(sentences, complex_words)
    if type(simplified) is not bool:
        raise TypeError('Simplified flag must be a boolean')
    base = {
        'formula': 'SMOG',
        'formulaVersion': '1.0',
        'language': 'en',
        'sentences': sentences,
        'complexWords': complex_words,
        'simplified': simplified,
        'unit': 'grade level',
    }
    if not simplified and not sentences:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'Sentence count must be positive',
            'normalizedPolysyllables': None,
        }
    if simplified:
        return {
            **base,
            'kind': 'observed',
            'value': 3.0 + math.sqrt(complex_words),
            'reason': None,
            'normalizedPolysyllables': float(complex_words),
        }
    norm = complex_words * 30.0 / sentences
    return {
        **base,
        'kind': 'observed',
        'value': 1.0430 * math.sqrt(norm) + 3.1291,
        'reason': None,
        'normalizedPolysyllables': norm,
    }
