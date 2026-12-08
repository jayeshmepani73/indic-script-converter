"""Rule-based non-neural Sanskrit sandhi splitter and structural morphology cue inspector."""

from __future__ import annotations

import re
import unicodedata

from ..brahmic_to_latn_iast import to_canonical_iast_from_devanagari
from ..indic_inspection import inspect_aksaras
from ..latn_iast_to_deva import to_devanagari_from_iast
from ..text_inspection import inspect_unicode_scalars

_IAST_VOWELS_SINGLE = frozenset('aāiīuūṛṝḷeo')
_IAST_CONSONANTS_STOP_VOICE = {
    'g': 'k',
    'j': 'c',
    'ḍ': 'ṭ',
    'd': 't',
    'b': 'p',
}
_VOICED_CONSONANTS = frozenset('gghjḍdṇnbmyrlv')


def _has_vowel(s: str) -> bool:
    return any(ch in _IAST_VOWELS_SINGLE for ch in s)


def _is_valid_split(left: str, right: str) -> bool:
    return len(left) >= 2 and len(right) >= 2 and _has_vowel(left) and _has_vowel(right)


def _render_part(iast_str: str, output_deva: bool) -> str:
    if not output_deva:
        return iast_str
    return to_devanagari_from_iast(iast_str)


def split_sanskrit_sandhi(word: str) -> dict:
    """Propose Pāṇinian sandhi-reversal split hypotheses (requires lexical validation)."""
    scalar_res = inspect_unicode_scalars(word)
    scalars = scalar_res['scalars']
    if scalars is None:
        return {
            'original': word,
            'status': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'inputScript': None,
            'normalizedIast': None,
            'requiresLexicalValidation': True,
            'candidateCount': None,
            'candidates': None,
            'provenance': 'Panini Astadhyayi (rules 6.1.77, 6.1.78, 6.1.87, 6.1.88, 6.1.101, 6.1.109, 6.1.113, 6.1.114, 8.2.39, 8.4.40, 8.4.60)',
        }
    trimmed = word.strip()
    if not trimmed or any(ch.isspace() for ch in trimmed):
        return {
            'original': word,
            'status': 'unavailable',
            'reason': 'Expected a single non-empty Sanskrit word without whitespace',
            'inputScript': None,
            'normalizedIast': None,
            'requiresLexicalValidation': True,
            'candidateCount': None,
            'candidates': None,
            'provenance': 'Panini Astadhyayi (rules 6.1.77, 6.1.78, 6.1.87, 6.1.88, 6.1.101, 6.1.109, 6.1.113, 6.1.114, 8.2.39, 8.4.40, 8.4.60)',
        }
    has_deva = any(0x0900 <= cp <= 0x097F for cp in scalars)
    has_gujr = any(0x0A80 <= cp <= 0x0AFF for cp in scalars)
    has_latn = any(
        (0x0041 <= cp <= 0x007A) or (0x0100 <= cp <= 0x024F) or (0x1E00 <= cp <= 0x1EFF)
        for cp in scalars
    )
    if has_deva and has_latn:
        return {
            'original': word,
            'status': 'unavailable',
            'reason': 'Mixed Devanagari and Latin characters inside a single token',
            'inputScript': 'Mixed',
            'normalizedIast': None,
            'requiresLexicalValidation': True,
            'candidateCount': None,
            'candidates': None,
            'provenance': 'Panini Astadhyayi (rules 6.1.77, 6.1.78, 6.1.87, 6.1.88, 6.1.101, 6.1.109, 6.1.113, 6.1.114, 8.2.39, 8.4.40, 8.4.60)',
        }
    if not has_deva and not has_latn:
        return {
            'original': word,
            'status': 'unavailable',
            'reason': 'Expected Devanagari or IAST Latin Sanskrit input',
            'inputScript': 'Gujarati' if has_gujr else 'Other',
            'normalizedIast': None,
            'requiresLexicalValidation': True,
            'candidateCount': None,
            'candidates': None,
            'provenance': 'Panini Astadhyayi (rules 6.1.77, 6.1.78, 6.1.87, 6.1.88, 6.1.101, 6.1.109, 6.1.113, 6.1.114, 8.2.39, 8.4.40, 8.4.60)',
        }
    input_script = 'Devanagari' if has_deva else 'Latin'
    iast = (
        unicodedata.normalize('NFC', to_canonical_iast_from_devanagari(trimmed))
        if has_deva
        else unicodedata.normalize('NFC', trimmed.lower())
    )
    n = len(iast)
    raw_cands: list[tuple[str, str, str, str, str]] = []

    def add_cand(left: str, right: str, rule_id: str, sutra: str, category: str) -> None:
        if _is_valid_split(left, right):
            raw_cands.append((left, right, rule_id, sutra, category))

    i = 1
    while i < n - 1:
        ch = iast[i]
        two = iast[i : i + 2]
        # Diphthongs first (vrddhi 6.1.88)
        if two == 'ai':
            pref = iast[:i]
            suf = iast[i + 2 :]
            for lv in ('a', 'ā'):
                for rv in ('e', 'ai'):
                    add_cand(pref + lv, rv + suf, 'vrddhi', '6.1.88', 'vowel-sandhi')
            i += 2
            continue
        if two == 'au':
            pref = iast[:i]
            suf = iast[i + 2 :]
            for lv in ('a', 'ā'):
                for rv in ('o', 'au'):
                    add_cand(pref + lv, rv + suf, 'vrddhi', '6.1.88', 'vowel-sandhi')
            i += 2
            continue
        # Purvarupa (6.1.109) & visarga utva (6.1.113)
        if two in ("e'", "o'"):
            pref = iast[:i]
            suf = iast[i + 2 :]
            add_cand(pref + two[0], 'a' + suf, 'purvarupa', '6.1.109', 'vowel-sandhi')
            if two == "o'":
                add_cand(pref + 'aḥ', 'a' + suf, 'visarga-utva', '6.1.113', 'visarga-sandhi')
        # Savarnadirgha (6.1.101)
        if ch in ('ā', 'ī', 'ū', 'ṝ'):
            pairs = {
                'ā': ('a', 'ā'),
                'ī': ('i', 'ī'),
                'ū': ('u', 'ū'),
                'ṝ': ('ṛ', 'ṝ'),
            }[ch]
            pref = iast[:i]
            suf = iast[i + 1 :]
            for lv in pairs:
                for rv in pairs:
                    add_cand(pref + lv, rv + suf, 'savarnadirgha', '6.1.101', 'vowel-sandhi')
        # Guna (6.1.87)
        if ch == 'e' and iast[i : i + 2] != "e'":
            pref = iast[:i]
            suf = iast[i + 1 :]
            for lv in ('a', 'ā'):
                for rv in ('i', 'ī'):
                    add_cand(pref + lv, rv + suf, 'guna', '6.1.87', 'vowel-sandhi')
        if ch == 'o' and iast[i : i + 2] != "o'":
            pref = iast[:i]
            suf = iast[i + 1 :]
            for lv in ('a', 'ā'):
                for rv in ('u', 'ū'):
                    add_cand(pref + lv, rv + suf, 'guna', '6.1.87', 'vowel-sandhi')
            if suf and suf[0] in _VOICED_CONSONANTS:
                add_cand(pref + 'aḥ', suf, 'visarga-utva-voiced', '6.1.114', 'visarga-sandhi')
        # Yan (6.1.77): C + y/v + V
        if (
            ch in ('y', 'v')
            and i > 0
            and iast[i - 1] not in _IAST_VOWELS_SINGLE
            and iast[i + 1] in _IAST_VOWELS_SINGLE
        ):
            pref = iast[:i]
            suf = iast[i + 1 :]
            vowels = ('i', 'ī') if ch == 'y' else ('u', 'ū')
            for lv in vowels:
                add_cand(pref + lv, suf, 'yan', '6.1.77', 'vowel-sandhi')
        # Ayavayava (6.1.78): ay/āy/av/āv + V
        if two in ('ay', 'av') and i + 2 < n and iast[i + 2] in _IAST_VOWELS_SINGLE:
            pref = iast[:i]
            suf = iast[i + 2 :]
            lv = 'e' if two == 'ay' else 'o'
            add_cand(pref + lv, suf, 'ayavayava', '6.1.78', 'vowel-sandhi')
        if two in ('āy', 'āv') and i + 2 < n and iast[i + 2] in _IAST_VOWELS_SINGLE:
            pref = iast[:i]
            suf = iast[i + 2 :]
            lv = 'ai' if two == 'āy' else 'au'
            add_cand(pref + lv, suf, 'ayavayava', '6.1.78', 'vowel-sandhi')
        # Jashtva (8.2.39): voiced unaspirated stop before vowel or voiced consonant
        if ch in _IAST_CONSONANTS_STOP_VOICE and (
            iast[i + 1] in _IAST_VOWELS_SINGLE or iast[i + 1] in _VOICED_CONSONANTS
        ):
            if i + 1 >= n or iast[i + 1] != 'h':
                add_cand(
                    iast[:i] + _IAST_CONSONANTS_STOP_VOICE[ch],
                    iast[i + 1 :],
                    'jashtva',
                    '8.2.39',
                    'consonant-sandhi',
                )
        # Shcutva / Torli (8.4.40, 8.4.60)
        if two in ('cc', 'jj', 'll'):
            add_cand(
                iast[:i] + 't',
                iast[i + 1 :],
                'scutva-or-torli',
                '8.4.40/8.4.60',
                'consonant-sandhi',
            )
        i += 1

    seen: set[tuple[str, str, str]] = set()
    candidates: list[dict] = []
    for left, right, rule_id, sutra, category in raw_cands:
        key = (left, right, sutra)
        if key in seen:
            continue
        seen.add(key)
        candidates.append(
            {
                'left': _render_part(left, has_deva),
                'right': _render_part(right, has_deva),
                'leftIast': left,
                'rightIast': right,
                'ruleId': rule_id,
                'sutra': f'Panini {sutra}',
                'category': category,
            }
        )

    return {
        'original': word,
        'status': 'uncertain' if candidates else 'observed',
        'reason': 'Sandhi split candidates are unverified structural hypotheses without lexical lookup'
        if candidates
        else None,
        'inputScript': input_script,
        'normalizedIast': iast,
        'requiresLexicalValidation': True,
        'candidateCount': len(candidates),
        'candidates': candidates,
        'provenance': 'Panini Astadhyayi (rules 6.1.77, 6.1.78, 6.1.87, 6.1.88, 6.1.101, 6.1.109, 6.1.113, 6.1.114, 8.2.39, 8.4.40, 8.4.60)',
    }


splitSanskritSandhi = split_sanskrit_sandhi


_HINDI_KARAKA = frozenset({'ने', 'को', 'से', 'का', 'की', 'के', 'में', 'पर'})
_GUJARATI_POSTPOSITIONS = frozenset({'ને', 'થી', 'માં', 'પર', 'નો', 'ની', 'નું', 'ના'})
_GUJARATI_PRONOUNS = {'આપણે': 'inclusive-we', 'અમે': 'exclusive-we'}
_DEVANAGARI_NUQTA = frozenset({0x093C, 0x0929, 0x0931, 0x0934, *range(0x0958, 0x0960)})


def _is_gujarati_echo_pair(left: str, right: str) -> bool:
    if not left or not right or left == right:
        return False
    l_aks = inspect_aksaras(left)['units']
    r_aks = inspect_aksaras(right)['units']
    if len(l_aks) < 1 or len(l_aks) != len(r_aks):
        return False
    if [u['text'] for u in l_aks[1:]] != [u['text'] for u in r_aks[1:]]:
        return False
    return r_aks[0]['text'].startswith(('બ', 'વ')) and not l_aks[0]['text'].startswith(('બ', 'વ'))


def inspect_morphology_markers(text: str, language: str = 'hindi') -> dict:
    """Detect surface orthographic morphological cues without full dictionary parsing."""
    if not isinstance(language, str):
        raise TypeError('language must be a string')
    lang = language.lower()
    if lang not in ('hindi', 'gujarati', 'sanskrit'):
        raise ValueError(f'Unsupported morphology language: {language}')
    scalar_res = inspect_unicode_scalars(text)
    if scalar_res['scalars'] is None:
        return {
            'original': text,
            'status': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'language': lang,
            'analysisScope': 'surface-orthographic-cues-only',
            'requiresLexicalValidation': True,
            'tokenCount': None,
            'markers': None,
        }
    tokens = [t for t in re.split(r'\s+', text.strip()) if t]
    markers: list[dict] = []
    for idx, raw_tok in enumerate(tokens):
        tok = raw_tok.strip('।॥.,;:!?"\'()[]')
        if not tok:
            continue
        if '-' in tok:
            parts = [p for p in tok.split('-') if p]
            if len(parts) == 2:
                if parts[0] == parts[1]:
                    markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'full-reduplication'})
                elif lang == 'gujarati' and _is_gujarati_echo_pair(parts[0], parts[1]):
                    markers.append(
                        {'tokenIndex': idx, 'token': tok, 'cue': 'gujarati-echo-reduplication'}
                    )
        if lang == 'hindi':
            if tok in _HINDI_KARAKA:
                markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'karaka-postposition'})
            if any(ord(ch) in _DEVANAGARI_NUQTA for ch in tok):
                markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'nuqta-loan-orthography'})
            if any(sub in tok for sub in ('क्ष', 'त्र', 'ज्ञ', 'श्र', 'ऋ', 'ृ', 'ः')):
                markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'tatsama-orthography-cue'})
        elif lang == 'gujarati':
            if tok in _GUJARATI_POSTPOSITIONS:
                markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'gujarati-postposition'})
            if tok in _GUJARATI_PRONOUNS:
                markers.append(
                    {
                        'tokenIndex': idx,
                        'token': tok,
                        'cue': f'gujarati-pronoun-{_GUJARATI_PRONOUNS[tok]}',
                    }
                )
            if tok.endswith('ે') and len(tok) >= 2:
                markers.append(
                    {'tokenIndex': idx, 'token': tok, 'cue': 'candidate-ergative-or-locative-e'}
                )
            if any(sub in tok for sub in ('ક્ષ', 'જ્ઞ', 'ઋ', 'ૃ', 'ઃ')):
                markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'tatsama-orthography-cue'})
        else:  # sanskrit
            if 'ऽ' in tok:
                markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'avagraha-sandhi-elision'})
            if tok.endswith('ः'):
                markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'visarga-ending'})
            if tok.endswith('ं'):
                markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'anusvara-ending'})
            if tok.endswith('्'):
                markers.append({'tokenIndex': idx, 'token': tok, 'cue': 'terminal-halant'})

    return {
        'original': text,
        'status': 'observed',
        'reason': None,
        'language': lang,
        'analysisScope': 'surface-orthographic-cues-only',
        'requiresLexicalValidation': True,
        'tokenCount': len(tokens),
        'markers': markers,
    }


inspectMorphologyMarkers = inspect_morphology_markers
