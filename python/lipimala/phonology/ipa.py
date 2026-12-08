"""IPA phonemic/phonetic tokenizer, natural-class profile, and entropy analyzer."""

from __future__ import annotations

import math

from ..text_inspection import inspect_unicode_scalars

_VOWELS = frozenset('aeiouyøœɛɔæɑɒʌəɘɵɤɯɪʏʊɐɜɞɨʉɚɝ')
_PLOSIVES = frozenset('pbtdʈɖcɟkɡgqɢʔɓɗʄɠʛ')
_AFFRICATE_LIGATURES = frozenset('ʧʤʦʣʨʥ')
_SIBILANTS = frozenset('szʃʒʂʐɕʑ')
_FRICATIVES = frozenset('ɸβfvθðszʃʒʂʐɕʑçʝxɣχʁħʕhɦɬɮ')
_NASALS = frozenset('mɱnɳɲŋɴ')
_LIQUIDS = frozenset('rɾɽʀlɭʎʟ')
_GLIDES = frozenset('jwʋɰɥɹɻ')
_MODIFIER_LETTERS = frozenset('ʰʱʷʲˠˤːˑʼⁿˡ')
_TIE_BARS = frozenset([0x0361, 0x035C])


def _is_combining_mark(cp: int) -> bool:
    return (0x0300 <= cp <= 0x036F) or (0x1AB0 <= cp <= 0x1AFF) or (0x1DC0 <= cp <= 0x1DFF)


def _is_ipa_base(ch: str) -> bool:
    return (
        ch in _VOWELS
        or ch in _PLOSIVES
        or ch in _AFFRICATE_LIGATURES
        or ch in _FRICATIVES
        or ch in _NASALS
        or ch in _LIQUIDS
        or ch in _GLIDES
    )


def _classify_segment(seg: str) -> str | None:
    if '͡' in seg or '͜' in seg:
        return 'affricate'
    base = seg[0]
    if base in _AFFRICATE_LIGATURES:
        return 'affricate'
    if base in _VOWELS:
        return 'vowel'
    if base in _PLOSIVES:
        return 'plosive'
    if base in _SIBILANTS:
        return 'sibilant'
    if base in _FRICATIVES:
        return 'fricative'
    if base in _NASALS:
        return 'nasal'
    if base in _LIQUIDS:
        return 'liquid'
    if base in _GLIDES:
        return 'glide'
    return None


def inspect_ipa(ipa_text: str) -> dict:
    """Tokenize IPA (/phonemic/ or [phonetic]) text and compute natural-class and entropy stats."""
    scalar_res = inspect_unicode_scalars(ipa_text)
    if scalar_res['scalars'] is None:
        return {
            'original': ipa_text,
            'status': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'notation': None,
            'body': None,
            'segments': None,
            'unclassifiedTokens': None,
            'segmentCount': None,
            'classifiedCount': None,
            'vowelCount': None,
            'consonantCount': None,
            'syllabicConsonantCount': None,
            'vowelToConsonantRatio': None,
            'naturalClassCounts': None,
            'naturalClassDensities': None,
            'phonemeEntropyBits': None,
            'primaryStressCount': None,
            'secondaryStressCount': None,
            'syllableBoundaryCount': None,
            'lengthMarkCount': None,
            'provenance': 'International Phonetic Association (IPA) Chart',
        }
    trimmed = ipa_text.strip()
    notation = 'unspecified'
    body = trimmed
    if len(trimmed) >= 2 and trimmed.startswith('/') and trimmed.endswith('/'):
        notation = 'phonemic'
        body = trimmed[1:-1]
    elif len(trimmed) >= 2 and trimmed.startswith('[') and trimmed.endswith(']'):
        notation = 'phonetic'
        body = trimmed[1:-1]

    chars = list(body)
    n = len(chars)
    i = 0
    segments: list[dict] = []
    unclassified: list[str] = []
    primary_stress = 0
    secondary_stress = 0
    syllable_breaks = 0
    length_marks = 0
    syllabic_consonants = 0
    while i < n:
        ch = chars[i]
        if ch.isspace():
            i += 1
            continue
        if ch == 'ˈ':
            primary_stress += 1
            i += 1
            continue
        if ch == 'ˌ':
            secondary_stress += 1
            i += 1
            continue
        if ch == '.':
            syllable_breaks += 1
            i += 1
            continue
        if _is_ipa_base(ch):
            start = i
            i += 1
            while i < n and _is_combining_mark(ord(chars[i])):
                if ord(chars[i]) in _TIE_BARS:
                    i += 1
                    if i < n and _is_ipa_base(chars[i]):
                        i += 1
                else:
                    i += 1
            while i < n and (chars[i] in _MODIFIER_LETTERS or _is_combining_mark(ord(chars[i]))):
                if chars[i] in ('ː', 'ˑ'):
                    length_marks += 1
                i += 1
            seg = ''.join(chars[start:i])
            nat_class = _classify_segment(seg)
            is_syllabic_cons = ('\u0329' in seg) and (nat_class != 'vowel')
            if is_syllabic_cons:
                syllabic_consonants += 1
            segments.append(
                {
                    'segment': seg,
                    'naturalClass': nat_class,
                    'isVowel': nat_class == 'vowel',
                    'isSyllabicConsonant': is_syllabic_cons,
                    'hasLengthMark': ('ː' in seg or 'ˑ' in seg),
                }
            )
            continue
        unclassified.append(ch)
        i += 1

    if not segments and not unclassified:
        return {
            'original': ipa_text,
            'status': 'unavailable',
            'reason': 'No IPA segments present',
            'notation': notation,
            'body': body,
            'segments': [],
            'unclassifiedTokens': [],
            'segmentCount': 0,
            'classifiedCount': 0,
            'vowelCount': 0,
            'consonantCount': 0,
            'syllabicConsonantCount': 0,
            'vowelToConsonantRatio': None,
            'naturalClassCounts': None,
            'naturalClassDensities': None,
            'phonemeEntropyBits': None,
            'primaryStressCount': primary_stress,
            'secondaryStressCount': secondary_stress,
            'syllableBoundaryCount': syllable_breaks,
            'lengthMarkCount': length_marks,
            'provenance': 'International Phonetic Association (IPA) Chart',
        }

    class_counts = {
        'vowel': 0,
        'plosive': 0,
        'affricate': 0,
        'sibilant': 0,
        'fricative': 0,
        'nasal': 0,
        'liquid': 0,
        'glide': 0,
    }
    freq: dict[str, int] = {}
    for item in segments:
        nc = item['naturalClass']
        if nc is not None:
            class_counts[nc] += 1
            if nc == 'sibilant':
                class_counts['fricative'] += 1
            freq[item['segment']] = freq.get(item['segment'], 0) + 1
    classified = len(segments)
    vowels = class_counts['vowel']
    consonants = classified - vowels
    vc_ratio = vowels / consonants if consonants > 0 else None
    densities = {k: v / classified for k, v in class_counts.items()} if classified > 0 else None
    entropy = None
    if classified > 0:
        entropy = 0.0
        for count in freq.values():
            p = count / classified
            entropy -= p * math.log2(p)
        if entropy == 0.0:
            entropy = 0.0
    status = 'uncertain' if unclassified else 'observed'
    reason = 'Contains unclassified IPA symbols' if unclassified else None
    return {
        'original': ipa_text,
        'status': status,
        'reason': reason,
        'notation': notation,
        'body': body,
        'segments': segments,
        'unclassifiedTokens': unclassified,
        'segmentCount': len(segments) + len(unclassified),
        'classifiedCount': classified,
        'vowelCount': vowels,
        'consonantCount': consonants,
        'syllabicConsonantCount': syllabic_consonants,
        'vowelToConsonantRatio': vc_ratio,
        'naturalClassCounts': class_counts,
        'naturalClassDensities': densities,
        'phonemeEntropyBits': entropy,
        'primaryStressCount': primary_stress,
        'secondaryStressCount': secondary_stress,
        'syllableBoundaryCount': syllable_breaks,
        'lengthMarkCount': length_marks,
        'provenance': 'International Phonetic Association (IPA) Chart',
    }


inspectIpa = inspect_ipa
