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


_HRS_LONG_MATRAS = frozenset({0x093E, 0x0940, 0x0942, 0x0947, 0x0948, 0x094B, 0x094C})
_HRS_SENTENCE_TERMINATORS = frozenset({0x0964, 0x0965, 0x2E, 0x21, 0x3F})
_HRS_WHITESPACE = frozenset(
    {
        0x09,
        0x0A,
        0x0B,
        0x0C,
        0x0D,
        0x20,
        0x85,
        0xA0,
        0x1680,
        0x2028,
        0x2029,
        0x202F,
        0x205F,
        0x3000,
    }
)


def _is_hrs_ws(cp: int) -> bool:
    return cp in _HRS_WHITESPACE or 0x2000 <= cp <= 0x200A


def _is_hrs_ind_vowel(cp: int) -> bool:
    return 0x0904 <= cp <= 0x0914


def _is_hrs_consonant(cp: int) -> bool:
    return (0x0915 <= cp <= 0x0939) or (0x0958 <= cp <= 0x095F)


def _is_hrs_matra(cp: int) -> bool:
    return (0x093E <= cp <= 0x094C) or cp in (0x094E, 0x094F) or (0x0955 <= cp <= 0x0957)


def _round_half_up(value: float, factor: float) -> float:
    rounded = math.floor(value * factor + 0.5) / factor
    return 0.0 if rounded == 0.0 else rounded


_HRS_SOURCES = (
    'Chaudhary et al. (2026) IJCRM 5(3):702-705 (Zenodo 20522230) and '
    'hindi-readability v0.3.0 executable formulas.py/script.py'
)
_HRS_WARNING = (
    'Validated by original authors on a 49-sentence corpus (Pearson r=0.81, MAE=1.67 grades); '
    'not independent proof of broad generalization; matraComplexity is long-vowel sign ratio, '
    'distinct from heavy-syllable MCI'
)


def hindi_hrs_from_counts(
    words: int,
    sentences: int,
    orthographic_syllables: int,
    conjunct_bonds: int,
    total_matras: int,
    long_matras: int,
) -> dict:
    """Compute reconciled Hindi Readability Score (HRS), HGL, and HCI from Devanagari counts."""
    _validate_counts(
        words,
        sentences,
        orthographic_syllables,
        conjunct_bonds,
        total_matras,
        long_matras,
    )
    if long_matras > total_matras:
        raise ValueError('Long matra count cannot exceed total matra count')

    base = {
        'formula': 'Hindi-Readability-Score-HRS',
        'formulaVersion': 'hindi-readability-v0.3.0',
        'language': 'hi',
        'reconciledSources': _HRS_SOURCES,
        'calibrationWarning': _HRS_WARNING,
        'words': words,
        'sentences': sentences,
        'orthographicSyllables': orthographic_syllables,
        'conjunctBonds': conjunct_bonds,
        'totalMatras': total_matras,
        'longMatras': long_matras,
        'matraComplexityZeroFallback': total_matras == 0,
    }
    unavailable_reason = (
        'No words supplied' if not words else ('No sentences supplied' if not sentences else None)
    )
    if unavailable_reason is None and not orthographic_syllables:
        unavailable_reason = 'No Devanagari syllable nuclei supplied'
    if unavailable_reason is not None:
        na_sub = {'kind': 'unavailable', 'value': None, 'reason': unavailable_reason}
        return {
            **base,
            'kind': 'unavailable',
            'reason': unavailable_reason,
            'avgSyllablesPerWord': None,
            'avgWordsPerSentence': None,
            'conjunctsPerWord': None,
            'conjunctsPer100Words': None,
            'matraComplexity': None,
            'rawHrs': None,
            'clippedToBounds': None,
            'hrs': dict(na_sub),
            'hgl': dict(na_sub),
            'hci': dict(na_sub),
        }

    asw = orthographic_syllables / words
    aws = words / sentences
    cpw = conjunct_bonds / words
    cp100 = (conjunct_bonds * 100.0) / words
    mc = (long_matras / total_matras) if total_matras > 0 else 0.0
    raw_hrs = 206.0 - 60.0 * asw - 1.8 * aws - 70.0 * cpw - 8.0 * mc
    clipped = max(0.0, min(100.0, raw_hrs))
    hrs_val = _round_half_up(clipped, 100.0)
    raw_hgl = 10.083 - 0.1088 * hrs_val
    grade = max(1, min(13, math.floor(raw_hgl + 0.5) if raw_hgl >= 0.0 else 1))
    raw_hci = (
        0.40 * (min(asw, 5.0) / 5.0)
        + 0.20 * (min(aws, 30.0) / 30.0)
        + 0.25 * min(cpw, 1.0)
        + 0.15 * mc
    )
    hci_val = _round_half_up(raw_hci, 10000.0)

    return {
        **base,
        'kind': 'observed',
        'reason': None,
        'avgSyllablesPerWord': asw,
        'avgWordsPerSentence': aws,
        'conjunctsPerWord': cpw,
        'conjunctsPer100Words': cp100,
        'matraComplexity': mc,
        'rawHrs': raw_hrs,
        'clippedToBounds': raw_hrs < 0.0 or raw_hrs > 100.0,
        'hrs': {
            'kind': 'observed',
            'value': hrs_val,
            'rawValue': raw_hrs,
            'unit': 'ease score (0-100)',
            'reason': None,
        },
        'hgl': {
            'kind': 'observed',
            'value': grade,
            'rawValue': raw_hgl,
            'unit': 'CBSE grade (1-13)',
            'reason': None,
        },
        'hci': {
            'kind': 'observed',
            'value': hci_val,
            'rawValue': raw_hci,
            'unit': 'complexity index (0-1)',
            'reason': None,
        },
    }


def hindi_hrs(text: str, language: str = 'hindi') -> dict:
    """Compute opt-in reconciled Hindi-only HRS, HGL, and HCI from Devanagari text."""
    from ..text_inspection import inspect_normalization_layers

    if not isinstance(language, str) or language not in (
        'sanskrit',
        'hindi',
        'gujarati',
        'awadhi',
        'braj',
        'prakrit',
    ):
        raise ValueError(f'Unsupported syllable language profile: {language}')

    if language != 'hindi':
        na_reason = f'HRS is calibrated for Hindi Devanagari only and does not apply to {language}'
        na_sub = {'kind': 'N/A', 'value': None, 'reason': na_reason}
        return {
            'original': text,
            'profile': language,
            'normalization': 'NFC',
            'kind': 'N/A',
            'reason': na_reason,
            'formula': 'Hindi-Readability-Score-HRS',
            'formulaVersion': 'hindi-readability-v0.3.0',
            'language': 'hi',
            'reconciledSources': _HRS_SOURCES,
            'calibrationWarning': _HRS_WARNING,
            'hrs': dict(na_sub),
            'hgl': dict(na_sub),
            'hci': dict(na_sub),
        }

    layer = inspect_normalization_layers(text, 'NFC')
    if layer['status'] != 'observed':
        unavail_reason = 'Invalid Unicode scalar input'
        na_sub = {'kind': 'unavailable', 'value': None, 'reason': unavail_reason}
        return {
            'original': text,
            'profile': language,
            'normalization': 'NFC',
            'kind': 'unavailable',
            'reason': unavail_reason,
            'formula': 'Hindi-Readability-Score-HRS',
            'formulaVersion': 'hindi-readability-v0.3.0',
            'language': 'hi',
            'reconciledSources': _HRS_SOURCES,
            'calibrationWarning': _HRS_WARNING,
            'hrs': dict(na_sub),
            'hgl': dict(na_sub),
            'hci': dict(na_sub),
        }

    cps = [ord(ch) for ch in layer['normalized']]
    n = len(cps)
    words = 0
    in_word = False
    sentences = 0
    in_sentence = False
    orth_syl = 0
    conjuncts = 0
    total_matras = 0
    long_matras = 0
    for i, cp in enumerate(cps):
        ws = _is_hrs_ws(cp)
        if ws:
            in_word = False
        else:
            if not in_word:
                words += 1
                in_word = True
        if cp in _HRS_SENTENCE_TERMINATORS:
            if in_sentence:
                sentences += 1
                in_sentence = False
        elif not ws:
            in_sentence = True

        if _is_hrs_ind_vowel(cp):
            orth_syl += 1
        elif _is_hrs_consonant(cp):
            if not (i + 1 < n and cps[i + 1] == 0x094D):
                orth_syl += 1
        elif _is_hrs_matra(cp):
            total_matras += 1
            if cp in _HRS_LONG_MATRAS:
                long_matras += 1
        elif cp == 0x094D and i + 1 < n and _is_hrs_consonant(cps[i + 1]):
            conjuncts += 1
    if in_sentence:
        sentences += 1

    scores = hindi_hrs_from_counts(words, sentences, orth_syl, conjuncts, total_matras, long_matras)
    return {
        'original': text,
        'profile': language,
        'normalization': 'NFC',
        **scores,
    }
