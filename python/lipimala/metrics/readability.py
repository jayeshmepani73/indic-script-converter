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


def matra_complexity_index(
    heavy_syllables: int, classified_syllables: int, uncertain_syllables: int = 0
) -> dict:
    """Compute Matra Complexity Index: 100 * heavy / classified (roadmap eq.)."""
    _validate_counts(heavy_syllables, classified_syllables, uncertain_syllables)
    if heavy_syllables > classified_syllables:
        raise ValueError('heavy_syllables cannot exceed classified_syllables')
    base = {
        'formula': 'MCI',
        'formulaVersion': '1.0',
        'heavySyllables': heavy_syllables,
        'classifiedSyllables': classified_syllables,
        'uncertainSyllables': uncertain_syllables,
        'numerator': heavy_syllables,
        'denominator': classified_syllables,
        'unit': 'percentage',
    }
    if not classified_syllables:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'No classified syllables',
        }
    return {
        **base,
        'kind': 'observed',
        'value': 100.0 * heavy_syllables / classified_syllables,
        'reason': None,
    }


def hindi_readability_from_counts(
    visual_units: int,
    words: int,
    polysyllabic_words: int,
    conjunct_bonds: int,
    sentences: int,
) -> dict:
    """Compute Sinha et al. (COLING 2012) Hindi readability RH1, RH2, AWL, PSW, JUK."""
    _validate_counts(visual_units, words, polysyllabic_words, conjunct_bonds, sentences)
    if polysyllabic_words > words:
        raise ValueError('polysyllabic_words cannot exceed words')
    awl = visual_units / words if words else None
    juk = 50.0 * conjunct_bonds / sentences if sentences else None
    rh1 = -2.34 + 2.14 * awl + 0.01 * polysyllabic_words if awl is not None else None
    rh2 = 0.211 + 1.37 * awl + 0.005 * juk if (awl is not None and juk is not None) else None
    return {
        'formula': 'Sinha-2012-Hindi',
        'formulaVersion': '1.0',
        'language': 'hi',
        'calibratedWordRange': [400, 1000],
        'rmse': {'rh1': 1.04, 'rh2': 0.81},
        'shortTextWarning': words < 400 or words > 1000,
        'visualUnits': visual_units,
        'words': words,
        'polysyllabicWords': polysyllabic_words,
        'conjunctBonds': conjunct_bonds,
        'sentences': sentences,
        'awl': {
            'kind': 'observed' if awl is not None else 'unavailable',
            'value': awl,
            'numerator': visual_units,
            'denominator': words,
            'reason': None if awl is not None else 'No words supplied',
        },
        'psw': {'kind': 'observed', 'value': polysyllabic_words, 'unit': 'words'},
        'juk': {
            'kind': 'observed' if juk is not None else 'unavailable',
            'value': juk,
            'numerator': conjunct_bonds * 50,
            'denominator': sentences,
            'reason': None if juk is not None else 'No sentences supplied',
        },
        'rh1': {
            'kind': 'observed' if rh1 is not None else 'unavailable',
            'value': rh1,
            'reason': None if rh1 is not None else 'No words supplied',
        },
        'rh2': {
            'kind': 'observed' if rh2 is not None else 'unavailable',
            'value': rh2,
            'reason': None
            if rh2 is not None
            else ('No words supplied' if not words else 'No sentences supplied'),
        },
    }


def _polysyllabic_whitespace_words(aks_units: list[dict], syl_list: list[dict]) -> int:
    word_ranges: list[tuple[int, int]] = []
    cur_start: int | None = None
    cur_end = 0
    has_aksara = False
    for u in aks_units:
        if u['category'] == 'whitespace':
            if cur_start is not None and has_aksara:
                word_ranges.append((cur_start, cur_end))
            cur_start = None
            has_aksara = False
        else:
            if cur_start is None:
                cur_start = u['start']
            cur_end = u['end']
            if u['isAksara']:
                has_aksara = True
    if cur_start is not None and has_aksara:
        word_ranges.append((cur_start, cur_end))
    classified = [s for s in syl_list if s['classified']]
    count = 0
    s_idx = 0
    for w_start, w_end in word_ranges:
        while s_idx < len(classified) and classified[s_idx]['start'] < w_start:
            s_idx += 1
        syl_in_word = 0
        j = s_idx
        while j < len(classified) and classified[j]['start'] < w_end:
            syl_in_word += 1
            j += 1
        s_idx = j
        if syl_in_word > 2:
            count += 1
    return count


def indic_readability(text: str, language: str = 'hindi') -> dict:
    """Compute structural readability metrics from original Brahmic text (Hindi RH1/RH2 strictly gated)."""
    from ..indic_inspection import (
        inspect_aksaras,
        inspect_conjuncts,
        inspect_matras,
        inspect_syllables,
    )
    from ..text_inspection import inspect_text_counts

    if not isinstance(language, str) or language not in (
        'sanskrit',
        'hindi',
        'gujarati',
        'awadhi',
        'braj',
        'prakrit',
    ):
        raise ValueError(f'Unsupported syllable language profile: {language}')

    aks = inspect_aksaras(text)
    if aks['status'] != 'observed':
        return {
            'original': text,
            'language': language,
            'kind': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
        }
    conj = inspect_conjuncts(text)
    syl = inspect_syllables(text, language=language)
    mat = inspect_matras(text, language=language)
    counts = inspect_text_counts(text)
    mci = matra_complexity_index(
        mat['guruCount'],
        mat['classifiedSyllableCount'],
        mat['uncertainSyllableCount'],
    )
    visual_units = aks['count']
    words = conj['wordCount']
    sentences = counts['sentenceCount']
    polysyllabic = _polysyllabic_whitespace_words(aks['units'], syl['syllables'])
    conjunct_bonds = conj['conjunctBondCount']
    if language == 'hindi':
        hindi_scores = hindi_readability_from_counts(
            visual_units, words, polysyllabic, conjunct_bonds, sentences
        )
        return {
            'original': text,
            'language': language,
            'kind': 'observed',
            'mci': mci,
            **hindi_scores,
        }
    awl = visual_units / words if words else None
    juk = 50.0 * conjunct_bonds / sentences if sentences else None
    na_reason = f'Hindi readability coefficients are not validated for {language}'
    return {
        'original': text,
        'language': language,
        'kind': 'observed',
        'formula': 'Indic-Structural-Unvalidated-RH',
        'formulaVersion': '1.0',
        'visualUnits': visual_units,
        'words': words,
        'polysyllabicWords': polysyllabic,
        'conjunctBonds': conjunct_bonds,
        'sentences': sentences,
        'mci': mci,
        'awl': {
            'kind': 'observed' if awl is not None else 'unavailable',
            'value': awl,
            'numerator': visual_units,
            'denominator': words,
            'reason': None if awl is not None else 'No words supplied',
        },
        'psw': {'kind': 'observed', 'value': polysyllabic, 'unit': 'words'},
        'juk': {
            'kind': 'observed' if juk is not None else 'unavailable',
            'value': juk,
            'numerator': conjunct_bonds * 50,
            'denominator': sentences,
            'reason': None if juk is not None else 'No sentences supplied',
        },
        'rh1': {'kind': 'N/A', 'value': None, 'reason': na_reason},
        'rh2': {'kind': 'N/A', 'value': None, 'reason': na_reason},
    }
