"""Unicode 18.0.0 Devanagari/Gujarati aksara, conjunct, script-span, and Latin-scheme inspection."""

from __future__ import annotations

import json
import unicodedata

from ._indic_data import INDIC_DATA
from .text_inspection import _grapheme_boundaries, inspect_unicode_scalars

_INDIC_PROPERTIES: dict | None = None

_WHITESPACE_SCALARS = frozenset(
    [
        0x0009,
        0x000A,
        0x000B,
        0x000C,
        0x000D,
        0x0020,
        0x0085,
        0x00A0,
        0x1680,
        0x2028,
        0x2029,
        0x202F,
        0x205F,
        0x3000,
        *range(0x2000, 0x200B),
    ]
)
_INDIC_PUNCTUATION_SCALARS = frozenset(
    [
        0x0964,
        0x0965,
        0x0970,
        0x0971,
        0x0AF0,
        0x0AF1,
        0x1CD3,
        *range(0x1CE9, 0x1CED),
        *range(0x1CEE, 0x1CF2),
        *range(0xA8F4, 0xA8FD),
        *range(0x11B00, 0x11B0A),
    ]
)
_OM_SCALARS = frozenset([0x0950, 0x0AD0, 0xA8FD])
_VIRAMA_SCALARS = frozenset([0x094D, 0x0ACD])
_LONG_INDEPENDENT_VOWELS = frozenset(
    [
        0x0906,
        0x0908,
        0x090A,
        0x0960,
        0x0961,
        0x090D,
        0x090F,
        0x0910,
        0x0911,
        0x0913,
        0x0914,
        0x0972,
        0x0973,
        0x0974,
        0x0975,
        0x0976,
        0x0977,
        0x0A86,
        0x0A88,
        0x0A8A,
        0x0AE0,
        0x0AE1,
        0x0A8D,
        0x0A8F,
        0x0A90,
        0x0A91,
        0x0A93,
        0x0A94,
    ]
)
_SHORT_DEPENDENT_SIGNS = frozenset(
    [
        0x093A,
        0x093F,
        0x0941,
        0x0943,
        0x0946,
        0x094A,
        0x094F,
        0x0956,
        0x0962,
        0x0ABF,
        0x0AC1,
        0x0AC3,
        0x0AE2,
    ]
)
_LONG_DEPENDENT_SIGNS = frozenset(
    [
        0x093B,
        0x093E,
        0x0940,
        0x0942,
        0x0944,
        0x0945,
        0x0947,
        0x0948,
        0x0949,
        0x094B,
        0x094C,
        0x094E,
        0x0955,
        0x0957,
        0x0963,
        0x0ABE,
        0x0AC0,
        0x0AC2,
        0x0AC4,
        0x0AC5,
        0x0AC7,
        0x0AC8,
        0x0AC9,
        0x0ACB,
        0x0ACC,
        0x0AE3,
        0xA8FE,
        0xA8FF,
    ]
)
_ANUSVARA_SCALARS = frozenset([0x0902, 0x0A82])
_VISARGA_SCALARS = frozenset([0x0903, 0x0A83])
_CANDRABINDU_SCALARS = frozenset([0x0900, 0x0901, 0x0A81])
_UNVERIFIED_VOWEL_SCALARS = frozenset(
    [
        0x0904,
        0x090D,
        0x090E,
        0x0911,
        0x0912,
        0x093A,
        0x093B,
        0x0945,
        0x0946,
        0x0949,
        0x094A,
        0x094E,
        0x094F,
        0x0955,
        0x0956,
        0x0957,
        0x0972,
        0x0973,
        0x0974,
        0x0975,
        0x0976,
        0x0977,
        0x0A8D,
        0x0A91,
        0x0AC5,
        0x0AC9,
        0x0AFC,
        0xA8FE,
        0xA8FF,
    ]
)
_SYLLABLE_LANGUAGES = frozenset(['sanskrit', 'hindi', 'gujarati', 'awadhi', 'braj', 'prakrit'])
_SCHWA_DELETING_LANGUAGES = frozenset(['hindi', 'gujarati'])
_VEDIC_ACCENT_SCALARS = frozenset(
    [0x0951, 0x0952, 0x0953, 0x0954, 0x1CDA, *range(0x1CD0, 0x1CD3), *range(0x1CD4, 0x1CE9)]
)
_KHOJA_MARK_SCALARS = frozenset(range(0x0AFA, 0x0B00))
_TAIL_MODIFIER_ISC = frozenset(
    ['Nukta', 'Bindu', 'Visarga', 'Cantillation_Mark', 'Gemination_Mark']
)
_COMMON_NEUTRAL = frozenset(
    ' \t\n\r0123456789.,;:!?"\'()[]{}-–—/\\@#&*+=<>|`“”‘’′।॥॰०१२३४५६७८९૦૧૨૩૪૫૬૭૮૯'
)
_STRICT_IAST_CHARS = frozenset(
    'abcdeghijklmnoprstuvyāīūṛṝḷḹṃḥṅñṭḍṇśṣABCDEGHIJKLMNOPRSTUVYĀĪŪṚṜḶḸṂḤṄÑṬḌṆŚṢ'
)
_ISO_15919_CHARS = frozenset(
    'abcdefghijklmnopqrstuvwxyzāīūēōêôṛṝḷḹḻṁṃḥṅñṭḍṇśṣẏġṙṉẖḫḵẓṯḏṟ'
    'ABCDEFGHIJKLMNOPQRSTUVWXYZĀĪŪĒŌÊÔṚṜḶḸḺṀṂḤṄÑṬḌṆŚṢẎĠṘṈḪḴẒṮḎṞ'
    '\u0304\u0325\u0331'
)
_EXTENDED_INDIC_CHARS = _ISO_15919_CHARS | frozenset(
    'ĕŏæăǎžẑɗɓɠʄʔĔŎÆĂǍŽẐƊƁƓ\u0193\u0300\u0301\u0302\u0307\u030f\u0310\u0323\u0324'
)
_HK_UPPER_TRIGGERS = frozenset('AIURTDNSMHGJ')
_SCRIPTED_NAMES = frozenset(['Devanagari', 'Gujarati', 'Latin', 'Other'])


def _load_indic_properties() -> dict:
    global _INDIC_PROPERTIES
    if _INDIC_PROPERTIES is None:
        _INDIC_PROPERTIES = json.loads(INDIC_DATA)
    return _INDIC_PROPERTIES


def _lookup_range(value: int, ranges: list) -> str | None:
    low, high = 0, len(ranges)
    while low < high:
        middle = (low + high) // 2
        if ranges[middle][0] <= value:
            low = middle + 1
        else:
            high = middle
    if low and value <= ranges[low - 1][1]:
        return ranges[low - 1][2]
    return None


def _is_variation_or_cgj(cp: int) -> bool:
    return cp == 0x034F or (0xFE00 <= cp <= 0xFE0F) or (0xE0100 <= cp <= 0xE01EF)


def _is_indic_block(cp: int) -> bool:
    return (
        (0x0900 <= cp <= 0x097F)
        or (0x0A80 <= cp <= 0x0AFF)
        or (0x1CD0 <= cp <= 0x1CFF)
        or (0xA830 <= cp <= 0xA839)
        or (0xA8E0 <= cp <= 0xA8FF)
        or (0x11B00 <= cp <= 0x11B5F)
    )


def _is_tail_modifier(cp: int, isc_cat: str | None, raw_script: str) -> bool:
    return isc_cat in _TAIL_MODIFIER_ISC or raw_script == 'Inherited' or _is_variation_or_cgj(cp)


def _unit_script(unit_scripts: list[str]) -> str:
    for sc in unit_scripts:
        if sc not in ('Inherited', 'Common'):
            return sc
    if unit_scripts and all(sc == 'Inherited' for sc in unit_scripts):
        return 'Inherited'
    return 'Common'


def _ratio_obj(numerator: int, denominator: int, unit: str, reason: str) -> dict:
    return {
        'kind': 'observed' if denominator > 0 else 'unavailable',
        'value': numerator / denominator if denominator > 0 else None,
        'numerator': numerator,
        'denominator': denominator,
        'unit': unit,
        'reason': None if denominator > 0 else reason,
    }


def inspect_aksaras(text: str) -> dict:
    """Segment text into Devanagari/Gujarati orthographic aksaras (Unicode 18.0.0)."""
    scalar_res = inspect_unicode_scalars(text)
    scalars = scalar_res['scalars']
    if scalars is None:
        return {
            'original': text,
            'status': 'unavailable',
            'policy': 'unicode-18.0-orthographic-aksara',
            'unicodeVersion': '18.0.0',
            'count': None,
            'unitCount': None,
            'boundaries': None,
            'aksaras': None,
            'units': None,
        }
    props = _load_indic_properties()
    isc_ranges = props['isc']
    script_ranges = props['scripts']
    n = len(scalars)
    isc = [_lookup_range(cp, isc_ranges) for cp in scalars]
    raw_scripts = [_lookup_range(cp, script_ranges) or 'Other' for cp in scalars]
    g_bounds = _grapheme_boundaries(scalars)
    grapheme_end = [0] * n
    for k in range(len(g_bounds) - 1):
        s, e = g_bounds[k], g_bounds[k + 1]
        for pos in range(s, e):
            grapheme_end[pos] = e
    chars = list(text)

    units: list[dict] = []
    boundaries = [0]
    i = 0
    while i < n:
        cp = scalars[i]
        cat = isc[i]
        if cat in ('Consonant', 'Consonant_With_Stacker'):
            start = i
            i += 1
            virama_bonds = 0
            stacker_bonds = 0
            terminal_virama = False
            zwnj_broken = False
            while True:
                while i < n and (isc[i] == 'Nukta' or _is_variation_or_cgj(scalars[i])):
                    i += 1
                if i < n and isc[i] == 'Virama':
                    j = i + 1
                    if j < n and scalars[j] == 0x200C:
                        i = j + 1
                        if i < n and isc[i] in ('Consonant', 'Consonant_With_Stacker'):
                            zwnj_broken = True
                        terminal_virama = True
                        break
                    if j < n and scalars[j] == 0x200D:
                        j += 1
                    if j < n and isc[j] in ('Consonant', 'Consonant_With_Stacker'):
                        virama_bonds += 1
                        i = j + 1
                        continue
                    i += 1
                    if i < n and scalars[i] == 0x200D:
                        i += 1
                    terminal_virama = True
                    break
                if (
                    isc[i - 1] == 'Consonant_With_Stacker'
                    and i < n
                    and isc[i] in ('Consonant', 'Consonant_With_Stacker')
                ):
                    stacker_bonds += 1
                    i += 1
                    continue
                break
            if not terminal_virama:
                while i < n and (
                    isc[i] in ('Vowel_Dependent', 'Nukta') or _is_variation_or_cgj(scalars[i])
                ):
                    i += 1
            while i < n and _is_tail_modifier(scalars[i], isc[i], raw_scripts[i]):
                i += 1
            units.append(
                {
                    'text': ''.join(chars[start:i]),
                    'start': start,
                    'end': i,
                    'script': _unit_script(raw_scripts[start:i]),
                    'category': 'aksara',
                    'isAksara': True,
                    'conjunctBonds': virama_bonds + stacker_bonds,
                    'viramaBonds': virama_bonds,
                    'hasTerminalVirama': terminal_virama,
                    'zwnjBrokenVirama': zwnj_broken,
                }
            )
            boundaries.append(i)
            continue

        if cat == 'Vowel_Independent' or cp in _OM_SCALARS:
            start = i
            unit_cat = 'om' if cp in _OM_SCALARS else 'aksara'
            i += 1
            while i < n and _is_tail_modifier(scalars[i], isc[i], raw_scripts[i]):
                i += 1
            units.append(
                {
                    'text': ''.join(chars[start:i]),
                    'start': start,
                    'end': i,
                    'script': _unit_script(raw_scripts[start:i]),
                    'category': unit_cat,
                    'isAksara': True,
                    'conjunctBonds': 0,
                    'viramaBonds': 0,
                    'hasTerminalVirama': False,
                    'zwnjBrokenVirama': False,
                }
            )
            boundaries.append(i)
            continue

        if _is_indic_block(cp):
            start = i
            i += 1
            while i < n and (raw_scripts[i] == 'Inherited' or _is_variation_or_cgj(scalars[i])):
                i += 1
            if cat in ('Consonant_Dead', 'Consonant_Placeholder'):
                unit_cat = 'vedic-sign'
            elif cat == 'Avagraha':
                unit_cat = 'avagraha'
            elif cat == 'Number' or (0xA830 <= cp <= 0xA839):
                unit_cat = 'number'
            elif cp in _INDIC_PUNCTUATION_SCALARS:
                unit_cat = 'punctuation'
            else:
                unit_cat = 'other'
            units.append(
                {
                    'text': ''.join(chars[start:i]),
                    'start': start,
                    'end': i,
                    'script': _unit_script(raw_scripts[start:i]),
                    'category': unit_cat,
                    'isAksara': False,
                    'conjunctBonds': 0,
                    'viramaBonds': 0,
                    'hasTerminalVirama': False,
                    'zwnjBrokenVirama': False,
                }
            )
            boundaries.append(i)
            continue

        start = i
        i = grapheme_end[start]
        is_ws = all(scalars[pos] in _WHITESPACE_SCALARS for pos in range(start, i))
        unit_cat = 'whitespace' if is_ws else 'other'
        units.append(
            {
                'text': ''.join(chars[start:i]),
                'start': start,
                'end': i,
                'script': _unit_script(raw_scripts[start:i]),
                'category': unit_cat,
                'isAksara': False,
                'conjunctBonds': 0,
                'viramaBonds': 0,
                'hasTerminalVirama': False,
                'zwnjBrokenVirama': False,
            }
        )
        boundaries.append(i)

    aksaras = [u['text'] for u in units if u['isAksara']]
    return {
        'original': text,
        'status': 'observed',
        'policy': 'unicode-18.0-orthographic-aksara',
        'unicodeVersion': '18.0.0',
        'count': len(aksaras),
        'unitCount': len(units),
        'boundaries': boundaries,
        'aksaras': aksaras,
        'units': units,
    }


inspectAksaras = inspect_aksaras


def inspect_conjuncts(text: str) -> dict:
    """Report raw virama counts separately from conjunct bonds and conjunct clusters."""
    aksara_res = inspect_aksaras(text)
    if aksara_res['status'] != 'observed':
        return {
            'original': text,
            'status': 'unavailable',
            'policy': 'unicode-18.0-virama-conjunct-analysis',
            'formulaVersion': '1.0',
            'wordBoundaryPolicy': 'whitespace-delimited-aksara-tokens',
            'rawViramaCount': None,
            'conjunctBondCount': None,
            'conjunctClusterCount': None,
            'terminalViramaCount': None,
            'zwnjBrokenViramaCount': None,
            'malformedViramaCount': None,
            'zwjCount': None,
            'zwnjCount': None,
            'aksaraCount': None,
            'wordCount': None,
            'whitespaceTokenCount': None,
            'conjunctBondsPerWord': None,
            'conjunctBondsPer100Words': None,
            'conjunctClustersPerAksara': None,
            'rawViramasPerAksara': None,
        }
    scalars = inspect_unicode_scalars(text)['scalars']
    assert scalars is not None
    raw_virama = sum(1 for cp in scalars if cp in _VIRAMA_SCALARS)
    zwj_count = sum(1 for cp in scalars if cp == 0x200D)
    zwnj_count = sum(1 for cp in scalars if cp == 0x200C)
    units = aksara_res['units']
    virama_bonds = sum(u['viramaBonds'] for u in units)
    conjunct_bonds = sum(u['conjunctBonds'] for u in units)
    conjunct_clusters = sum(1 for u in units if u['conjunctBonds'] > 0)
    terminal_viramas = sum(1 for u in units if u['hasTerminalVirama'])
    zwnj_broken = sum(1 for u in units if u['zwnjBrokenVirama'])
    malformed_viramas = raw_virama - virama_bonds - terminal_viramas

    whitespace_tokens = 0
    indic_words = 0
    in_token = False
    token_has_aksara = False
    for u in units:
        if u['category'] == 'whitespace':
            if in_token:
                whitespace_tokens += 1
                if token_has_aksara:
                    indic_words += 1
                in_token = False
                token_has_aksara = False
        else:
            in_token = True
            if u['isAksara']:
                token_has_aksara = True
    if in_token:
        whitespace_tokens += 1
        if token_has_aksara:
            indic_words += 1

    aksara_count = aksara_res['count']
    per_100 = _ratio_obj(
        conjunct_bonds, indic_words, 'conjunct-bonds-per-100-words', 'No Indic words supplied'
    )
    if per_100['kind'] == 'observed':
        per_100['value'] = per_100['value'] * 100.0
    return {
        'original': text,
        'status': 'observed',
        'policy': 'unicode-18.0-virama-conjunct-analysis',
        'formulaVersion': '1.0',
        'wordBoundaryPolicy': 'whitespace-delimited-aksara-tokens',
        'rawViramaCount': raw_virama,
        'conjunctBondCount': conjunct_bonds,
        'conjunctClusterCount': conjunct_clusters,
        'terminalViramaCount': terminal_viramas,
        'zwnjBrokenViramaCount': zwnj_broken,
        'malformedViramaCount': malformed_viramas,
        'zwjCount': zwj_count,
        'zwnjCount': zwnj_count,
        'aksaraCount': aksara_count,
        'wordCount': indic_words,
        'whitespaceTokenCount': whitespace_tokens,
        'conjunctBondsPerWord': _ratio_obj(
            conjunct_bonds, indic_words, 'conjunct-bonds-per-word', 'No Indic words supplied'
        ),
        'conjunctBondsPer100Words': per_100,
        'conjunctClustersPerAksara': _ratio_obj(
            conjunct_clusters, aksara_count, 'conjunct-clusters-per-aksara', 'No aksaras supplied'
        ),
        'rawViramasPerAksara': _ratio_obj(
            raw_virama, aksara_count, 'raw-viramas-per-aksara', 'No aksaras supplied'
        ),
    }


inspectConjuncts = inspect_conjuncts


def inspect_script_spans(text: str) -> dict:
    """Segment text into Unicode 18.0.0 Script runs without inferring language."""
    scalar_res = inspect_unicode_scalars(text)
    scalars = scalar_res['scalars']
    if scalars is None:
        return {
            'original': text,
            'status': 'unavailable',
            'unicodeVersion': '18.0.0',
            'spans': None,
            'spanCount': None,
            'scriptedSpanCount': None,
            'scriptTransitions': None,
            'scriptTransitionRate': None,
            'note': 'Script spans identify Unicode Script properties only, not language or dialect',
        }
    script_ranges = _load_indic_properties()['scripts']
    resolved: list[str] = []
    last_explicit: str | None = None
    for cp in scalars:
        sc = _lookup_range(cp, script_ranges) or 'Other'
        if sc == 'Inherited':
            resolved.append(last_explicit if last_explicit is not None else 'Inherited')
        else:
            resolved.append(sc)
            if sc != 'Common':
                last_explicit = sc
    chars = list(text)
    spans: list[dict] = []
    i = 0
    n = len(scalars)
    while i < n:
        start = i
        sc = resolved[i]
        i += 1
        while i < n and resolved[i] == sc:
            i += 1
        spans.append({'text': ''.join(chars[start:i]), 'start': start, 'end': i, 'script': sc})
    scripted = [s for s in spans if s['script'] in _SCRIPTED_NAMES]
    transitions = sum(
        1
        for idx in range(1, len(scripted))
        if scripted[idx]['script'] != scripted[idx - 1]['script']
    )
    pair_count = max(0, len(scripted) - 1)
    return {
        'original': text,
        'status': 'observed',
        'unicodeVersion': '18.0.0',
        'spans': spans,
        'spanCount': len(spans),
        'scriptedSpanCount': len(scripted),
        'scriptTransitions': transitions,
        'scriptTransitionRate': _ratio_obj(
            transitions,
            pair_count,
            'transition-per-adjacent-scripted-span',
            'Fewer than two scripted spans',
        ),
        'note': 'Script spans identify Unicode Script properties only, not language or dialect',
    }


inspectScriptSpans = inspect_script_spans


def detect_latin_schemes(text: str) -> dict:
    """Rule-based non-neural candidate identification over declared Latin transliteration schemes."""
    scalar_res = inspect_unicode_scalars(text)
    if scalar_res['scalars'] is None:
        return {
            'original': text,
            'kind': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'ambiguous': None,
            'bestCandidate': None,
            'compatibleSchemes': [],
            'eliminatedSchemes': {},
            'evidence': [],
        }
    nfc = unicodedata.normalize('NFC', text)
    script_spans = inspect_script_spans(nfc)['spans'] or []
    latin_chars: list[str] = []
    non_neutral_non_latin: list[str] = []
    for idx, span in enumerate(script_spans):
        sc = span['script']
        if sc == 'Latin':
            latin_chars.extend(ch for ch in span['text'] if ch not in _COMMON_NEUTRAL)
        elif sc == 'Common':
            prev_lat = idx > 0 and script_spans[idx - 1]['script'] == 'Latin'
            next_lat = idx + 1 < len(script_spans) and script_spans[idx + 1]['script'] == 'Latin'
            for ch in span['text']:
                if ch in '~^' and (prev_lat or next_lat):
                    latin_chars.append(ch)
                elif ch not in _COMMON_NEUTRAL:
                    non_neutral_non_latin.append(ch)
        else:
            non_neutral_non_latin.extend(ch for ch in span['text'] if ch not in _COMMON_NEUTRAL)
    if not latin_chars:
        return {
            'original': text,
            'kind': 'unavailable',
            'reason': 'No Latin script characters supplied',
            'ambiguous': None,
            'bestCandidate': None,
            'compatibleSchemes': [],
            'eliminatedSchemes': {},
            'evidence': [],
        }

    eliminated: dict[str, list[str]] = {}
    evidence: list[str] = []

    def check_repertoire(
        scheme: str, allowed: frozenset[str], *, allow_tilde_caret: bool = False
    ) -> None:
        bad = []
        for ch in latin_chars:
            if ch in allowed:
                continue
            if allow_tilde_caret and ch in '~^':
                continue
            if ch not in bad:
                bad.append(ch)
        if bad:
            eliminated[scheme] = [f'Unsupported character(s): {" ".join(bad)}']

    check_repertoire('strictIast', _STRICT_IAST_CHARS)
    check_repertoire('iso15919Core', _ISO_15919_CHARS)
    check_repertoire('extendedIndic', _EXTENDED_INDIC_CHARS)
    ascii_letters = frozenset('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
    check_repertoire('harvardKyoto', ascii_letters)
    check_repertoire('itrans', ascii_letters, allow_tilde_caret=True)
    check_repertoire('plainAscii', ascii_letters)

    # Mid-word uppercase after a lowercase ASCII letter signals Harvard-Kyoto/ITRANS casing.
    chars = list(nfc)
    for idx in range(1, len(chars)):
        if 'a' <= chars[idx - 1] <= 'z' and chars[idx] in _HK_UPPER_TRIGGERS:
            evidence.append(f'mid-word uppercase {chars[idx - 1]}{chars[idx]}')
            for non_hk in ('strictIast', 'iso15919Core', 'extendedIndic', 'plainAscii'):
                eliminated.setdefault(non_hk, []).append(
                    f'Mid-word Indic case marker: {chars[idx - 1]}{chars[idx]}'
                )
            break

    if any(ord(ch) > 127 for ch in latin_chars):
        evidence.append('non-ASCII Latin diacritics present')
    if any(ch in '~^' for ch in latin_chars):
        evidence.append('ITRANS tilde/caret marker present')
    if non_neutral_non_latin:
        evidence.append(f'mixed non-Latin characters skipped: {len(non_neutral_non_latin)}')

    all_schemes = [
        'strictIast',
        'iso15919Core',
        'extendedIndic',
        'harvardKyoto',
        'itrans',
        'plainAscii',
    ]
    compatible = [s for s in all_schemes if s not in eliminated]
    if not compatible:
        return {
            'original': text,
            'kind': 'unavailable',
            'reason': 'No declared Latin transliteration scheme matches all characters',
            'ambiguous': False,
            'bestCandidate': None,
            'compatibleSchemes': [],
            'eliminatedSchemes': eliminated,
            'evidence': evidence,
        }
    if len(compatible) == 1:
        return {
            'original': text,
            'kind': 'observed',
            'reason': None,
            'ambiguous': False,
            'bestCandidate': compatible[0],
            'compatibleSchemes': compatible,
            'eliminatedSchemes': eliminated,
            'evidence': evidence,
        }
    return {
        'original': text,
        'kind': 'uncertain',
        'reason': 'Multiple declared Latin schemes are compatible with the input characters',
        'ambiguous': True,
        'bestCandidate': None,
        'compatibleSchemes': compatible,
        'eliminatedSchemes': eliminated,
        'evidence': evidence,
    }


detectLatinSchemes = detect_latin_schemes


def _analyze_aksara_phonology(unit: dict) -> dict:
    cps = [ord(ch) for ch in unit['text']]
    has_anusvara = any(cp in _ANUSVARA_SCALARS for cp in cps)
    has_visarga = any(cp in _VISARGA_SCALARS for cp in cps)
    has_candrabindu = any(cp in _CANDRABINDU_SCALARS for cp in cps)
    has_sukun = 0x0AFA in cps
    unverified_vowel = any(cp in _UNVERIFIED_VOWEL_SCALARS for cp in cps)
    has_explicit_vowel = False
    base_weight = 1
    if (
        unit['category'] == 'om'
        or (cps and cps[0] in _LONG_INDEPENDENT_VOWELS)
        or any(cp in _LONG_DEPENDENT_SIGNS for cp in cps)
    ):
        has_explicit_vowel = True
        base_weight = 2
    elif any(cp in _SHORT_DEPENDENT_SIGNS for cp in cps) or (
        cps and _lookup_range(cps[0], _load_indic_properties()['isc']) == 'Vowel_Independent'
    ):
        has_explicit_vowel = True
        base_weight = 1
    inherent_vowel = (
        not unit['hasTerminalVirama']
        and not has_sukun
        and not has_explicit_vowel
        and unit['category'] == 'aksara'
    )
    return {
        'hasAnusvara': has_anusvara,
        'hasVisarga': has_visarga,
        'hasCandrabindu': has_candrabindu,
        'hasSukun': has_sukun,
        'hasExplicitVowel': has_explicit_vowel,
        'unverifiedVowel': unverified_vowel,
        'inherentVowel': inherent_vowel,
        'baseVowelWeight': 0 if (unit['hasTerminalVirama'] or has_sukun) else base_weight,
    }


def _compute_syllables_and_matras(
    text: str,
    language: str = 'sanskrit',
    *,
    anusvara_adds_weight: bool = True,
    schwa_policy: str = 'language',
) -> tuple[dict, list[dict], list[list[dict]]]:
    if language not in _SYLLABLE_LANGUAGES:
        raise ValueError(f'Unsupported syllable language profile: {language}')
    if type(anusvara_adds_weight) is not bool:
        raise TypeError('anusvara_adds_weight must be a boolean')
    if not isinstance(schwa_policy, str) or schwa_policy.lower() not in (
        'language',
        'final',
        'none',
    ):
        raise ValueError(f'Unsupported schwa policy: {schwa_policy}')
    pol = schwa_policy.lower()
    aks_res = inspect_aksaras(text)
    if aks_res['status'] != 'observed':
        return aks_res, [], []

    units = aks_res['units']
    # Group contiguous Indic aksaras into words (separated by whitespace/punct/other).
    words: list[list[dict]] = []
    cur_word: list[dict] = []
    for u in units:
        if u['isAksara']:
            cur_word.append(u)
        else:
            if cur_word:
                words.append(cur_word)
                cur_word = []
    if cur_word:
        words.append(cur_word)

    syllables: list[dict] = []
    word_syllables: list[list[dict]] = []
    del_final = pol == 'final' or (pol == 'language' and language in _SCHWA_DELETING_LANGUAGES)
    del_medial = pol == 'language' and language in _SCHWA_DELETING_LANGUAGES
    for w_units in words:
        meta = [_analyze_aksara_phonology(u) for u in w_units]
        m = len(w_units)
        deleted = [False] * m
        if del_final and m >= 2:
            # Final simple consonant with inherent schwa deletes schwa unless preceded by a conjunct.
            last_m = meta[-1]
            if (
                last_m['inherentVowel']
                and w_units[-1]['conjunctBonds'] == 0
                and not last_m['hasAnusvara']
                and not last_m['hasVisarga']
                and not last_m['hasCandrabindu']
            ):
                deleted[-1] = True
        if del_medial and m >= 3:
            # Medial simple consonant deletes schwa when preceded by retained vowel and followed by explicit vowel.
            for idx in range(1, m - 1):
                cur_m = meta[idx]
                prev_m = meta[idx - 1]
                next_m = meta[idx + 1]
                if (
                    cur_m['inherentVowel']
                    and w_units[idx]['conjunctBonds'] == 0
                    and not cur_m['hasAnusvara']
                    and not cur_m['hasVisarga']
                    and not cur_m['hasCandrabindu']
                    and not deleted[idx - 1]
                    and prev_m['baseVowelWeight'] > 0
                    and next_m['hasExplicitVowel']
                    and not deleted[idx + 1]
                ):
                    deleted[idx] = True

        w_syls: list[dict] = []
        for idx, u in enumerate(w_units):
            cur_m = meta[idx]
            is_dead = u['hasTerminalVirama'] or cur_m['hasSukun'] or deleted[idx]
            if is_dead:
                if w_syls:
                    # Attach coda consonant to previous syllable in the same word.
                    prev_s = w_syls[-1]
                    prev_s['text'] += u['text']
                    prev_s['end'] = u['end']
                    prev_s['closedByCoda'] = True
                    if prev_s['classified']:
                        prev_s['closureWeight'] = 1
                        prev_s['matra'] = min(2, prev_s['vowelWeight'] + 1)
                        prev_s['weight'] = 'G' if prev_s['matra'] == 2 else 'L'
                else:
                    w_syls.append(
                        {
                            'text': u['text'],
                            'start': u['start'],
                            'end': u['end'],
                            'script': u['script'],
                            'classified': False,
                            'vowelWeight': None,
                            'closureWeight': None,
                            'matra': None,
                            'weight': None,
                            'closedByCoda': True,
                        }
                    )
                continue

            v_w = cur_m['baseVowelWeight']
            c_w = (
                1
                if (
                    cur_m['hasVisarga']
                    or (anusvara_adds_weight and cur_m['hasAnusvara'])
                    or (idx + 1 < m and w_units[idx + 1]['conjunctBonds'] > 0)
                )
                else 0
            )
            if cur_m['unverifiedVowel']:
                w_syls.append(
                    {
                        'text': u['text'],
                        'start': u['start'],
                        'end': u['end'],
                        'script': u['script'],
                        'classified': False,
                        'vowelWeight': None,
                        'closureWeight': None,
                        'matra': None,
                        'weight': None,
                        'closedByCoda': c_w > 0,
                    }
                )
                continue
            matra = min(2, v_w + c_w)
            w_syls.append(
                {
                    'text': u['text'],
                    'start': u['start'],
                    'end': u['end'],
                    'script': u['script'],
                    'classified': True,
                    'vowelWeight': v_w,
                    'closureWeight': c_w,
                    'matra': matra,
                    'weight': 'G' if matra == 2 else 'L',
                    'closedByCoda': c_w > 0,
                }
            )
        word_syllables.append(w_syls)
        syllables.extend(w_syls)
    return aks_res, syllables, word_syllables


def inspect_syllables(
    text: str, language: str = 'sanskrit', *, schwa_policy: str = 'language'
) -> dict:
    """Segment Indic words into spoken/phonological syllables under a declared profile."""
    aks_res, syllables, word_syllables = _compute_syllables_and_matras(
        text, language, schwa_policy=schwa_policy
    )
    if aks_res['status'] != 'observed':
        return {
            'original': text,
            'status': 'unavailable',
            'language': language,
            'policy': f'profile-syllabification-{language}',
            'count': None,
            'wordCount': None,
            'polysyllabicWordCount': None,
            'syllables': None,
        }
    poly = sum(1 for ws in word_syllables if sum(1 for s in ws if s['classified']) > 2)
    return {
        'original': text,
        'status': 'observed',
        'language': language,
        'policy': f'profile-syllabification-{language}',
        'count': len(syllables),
        'wordCount': len(word_syllables),
        'polysyllabicWordCount': poly,
        'syllables': [
            {
                'text': s['text'],
                'start': s['start'],
                'end': s['end'],
                'script': s['script'],
                'classified': s['classified'],
            }
            for s in syllables
        ],
    }


inspectSyllables = inspect_syllables


def inspect_matras(
    text: str,
    language: str = 'sanskrit',
    *,
    anusvara_adds_weight: bool = True,
    schwa_policy: str = 'language',
) -> dict:
    """Compute Laghu/Guru syllable weights and quantitative matra total M(w)."""
    aks_res, syllables, _ = _compute_syllables_and_matras(
        text, language, anusvara_adds_weight=anusvara_adds_weight, schwa_policy=schwa_policy
    )
    if aks_res['status'] != 'observed':
        return {
            'original': text,
            'status': 'unavailable',
            'language': language,
            'anusvaraAddsWeight': anusvara_adds_weight,
            'policy': 'panini-pingala-matra-weight',
            'formulaVersion': '1.0',
            'matraCount': None,
            'classifiedSyllableCount': None,
            'uncertainSyllableCount': None,
            'laghuCount': None,
            'guruCount': None,
            'pattern': None,
            'syllables': None,
        }
    classified = [s for s in syllables if s['classified']]
    uncertain = len(syllables) - len(classified)
    laghu = sum(1 for s in classified if s['weight'] == 'L')
    guru = sum(1 for s in classified if s['weight'] == 'G')
    matra_total = sum(s['matra'] for s in classified)
    if not syllables:
        status = 'unavailable'
        reported_total = None
    elif uncertain > 0:
        status = 'uncertain'
        reported_total = None
    else:
        status = 'observed'
        reported_total = matra_total
    return {
        'original': text,
        'status': status,
        'language': language,
        'anusvaraAddsWeight': anusvara_adds_weight,
        'policy': 'panini-pingala-matra-weight',
        'formulaVersion': '1.0',
        'matraCount': reported_total,
        'classifiedSyllableCount': len(classified),
        'uncertainSyllableCount': uncertain,
        'laghuCount': laghu,
        'guruCount': guru,
        'pattern': ''.join(s['weight'] if s['weight'] is not None else '?' for s in syllables),
        'syllables': syllables,
    }


inspectMatras = inspect_matras


def classify_offset_divergence(source: str, target: str) -> dict:
    """Identify which roadmap offset-divergence causes occur between source and target."""
    src_s = inspect_unicode_scalars(source)['scalars']
    tgt_s = inspect_unicode_scalars(target)['scalars']
    if src_s is None or tgt_s is None:
        return {
            'source': source,
            'target': target,
            'status': 'unavailable',
            'sourceScalarCount': None,
            'targetScalarCount': None,
            'causes': [],
        }
    causes: list[str] = []
    if len(src_s) != len(tgt_s):
        causes.append('scalar-length-divergence')
    if any(cp in _VIRAMA_SCALARS for cp in src_s) or any(cp in _VIRAMA_SCALARS for cp in tgt_s):
        causes.append('conjunct-expansion-contraction')
    if (
        unicodedata.normalize('NFC', source) != source
        or unicodedata.normalize('NFC', target) != target
    ):
        causes.append('unicode-normalization-difference')
    if any(cp in _KHOJA_MARK_SCALARS for cp in src_s + tgt_s):
        causes.append('post-vowel-khoja-ordering')
    if any(cp in _VEDIC_ACCENT_SCALARS for cp in src_s) or any(
        0x0300 <= cp <= 0x030F for cp in tgt_s
    ):
        causes.append('vedic-accent-reattachment')
    if any(0xE0001 <= cp <= 0xE007F for cp in tgt_s):
        causes.append('embedded-exact-source-metadata')
    if '  ' in source or '  ' in target or source.strip() != source or target.strip() != target:
        causes.append('whitespace-or-override-change')
    src_aks = inspect_aksaras(source)['count'] or 0
    if src_aks > 0 and any(ord(ch) < 128 and ch.isalpha() for ch in target):
        causes.append('schwa-or-vowel-length-rewriting')
    return {
        'source': source,
        'target': target,
        'status': 'observed',
        'sourceScalarCount': len(src_s),
        'targetScalarCount': len(tgt_s),
        'causes': causes,
    }


classifyOffsetDivergence = classify_offset_divergence


def inspect_conversion_loss(
    source: str,
    rendered: str,
    profile: str,
    direction: str = 'brahmic_to_latin',
) -> dict:
    """Report declared conversion loss and exact-source recovery requirements."""
    src_s = inspect_unicode_scalars(source)['scalars']
    tgt_s = inspect_unicode_scalars(rendered)['scalars']
    if src_s is None or tgt_s is None:
        return {
            'source': source,
            'rendered': rendered,
            'profile': profile,
            'direction': direction,
            'kind': 'unavailable',
            'renderingIsInjective': None,
            'hasEmbeddedMetadata': None,
            'requiresEnvelopeForExactRecovery': None,
            'collapsedDistinctions': [],
        }
    has_meta = any(0xE0001 <= cp <= 0xE007F for cp in tgt_s)
    collapsed: list[str] = []
    injective = profile in ('strictIast', 'iso15919Core', 'extendedIndic')
    if profile in ('hunterian', 'plainEnglish'):
        injective = False
        collapsed.extend(
            ['vowel-length-neutralization', 'diacritic-place-collapse', 'schwa-deletion']
        )
    if direction == 'deva_to_gujr':
        for cp, label in (
            (0x0900, 'inverted-candrabindu-fallback'),
            (0x0904, 'awadhi-short-a-fallback'),
            (0x094E, 'prishthamatra-e-fallback'),
            (0x0978, 'marwari-dda-fallback'),
            (0x097D, 'glottal-stop-to-avagraha-fallback'),
            (0xA8FD, 'jain-om-fallback'),
        ):
            if cp in src_s:
                injective = False
                collapsed.append(label)
    elif direction == 'gujr_to_deva':
        if any(0x0AFB <= cp <= 0x0AFF for cp in src_s):
            injective = False
            collapsed.append('khoja-mark-fallback')
    elif direction == 'brahmic_to_latin':
        if any(cp in (0x0900, 0xA8FD, 0x094E, 0x0953, 0x0954, 0x097D, 0x0ABD) for cp in src_s):
            injective = False
            collapsed.append('shared-iast-token-overlap')
        if (
            any(cp == 0x090B or cp == 0x090C or cp == 0x0933 for cp in src_s)
            and profile == 'extendedIndic'
        ):
            collapsed.append('vocalic-liquid-retroflex-overlap-unless-iso15919')
    return {
        'source': source,
        'rendered': rendered,
        'profile': profile,
        'direction': direction,
        'kind': 'observed',
        'renderingIsInjective': injective,
        'hasEmbeddedMetadata': has_meta,
        'requiresEnvelopeForExactRecovery': (not injective) and (not has_meta),
        'collapsedDistinctions': collapsed,
    }


inspectConversionLoss = inspect_conversion_loss


def inspect_atomic_groups(text: str) -> dict:
    """Group Indic aksaras with Vedic/Khoja modifiers into atomic scalar intervals."""
    aks_res = inspect_aksaras(text)
    if aks_res['status'] != 'observed':
        return {
            'original': text,
            'status': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'groupCount': None,
            'atomicGroupCount': None,
            'vedicGroupCount': None,
            'khojaGroupCount': None,
            'groups': None,
            'identityPartition': None,
        }
    groups: list[dict] = []
    identity_partition: list[list[int]] = []
    atomic_count = 0
    vedic_count = 0
    khoja_count = 0
    for unit in aks_res['units']:
        scalars = [ord(ch) for ch in unit['text']]
        has_vedic = any(cp in _VEDIC_ACCENT_SCALARS for cp in scalars)
        has_khoja = any(cp in _KHOJA_MARK_SCALARS for cp in scalars)
        requires_atomic = (unit['end'] - unit['start'] > 1) or has_vedic or has_khoja
        if requires_atomic:
            atomic_count += 1
        if has_vedic:
            vedic_count += 1
        if has_khoja:
            khoja_count += 1
        reason = None
        if has_vedic and has_khoja:
            reason = 'vedic-and-khoja-reordering'
        elif has_vedic:
            reason = 'vedic-accent-reattachment'
        elif has_khoja:
            reason = 'post-vowel-khoja-ordering'
        elif unit['end'] - unit['start'] > 1:
            reason = 'multi-scalar-aksara-or-grapheme'
        groups.append(
            {
                'text': unit['text'],
                'start': unit['start'],
                'end': unit['end'],
                'script': unit['script'],
                'hasVedicMark': has_vedic,
                'hasKhojaMark': has_khoja,
                'requiresAtomicGrouping': requires_atomic,
                'reason': reason,
            }
        )
        identity_partition.append([unit['start'], unit['end'], unit['start'], unit['end']])
    return {
        'original': text,
        'status': 'observed',
        'reason': None,
        'groupCount': len(groups),
        'atomicGroupCount': atomic_count,
        'vedicGroupCount': vedic_count,
        'khojaGroupCount': khoja_count,
        'groups': groups,
        'identityPartition': identity_partition,
    }


inspectAtomicGroups = inspect_atomic_groups


def parse_protected_spans(
    text: str,
    open_delimiter: str = '[[',
    close_delimiter: str = ']]',
    escape: str = '\\',
) -> dict:
    """Parse opt-in delimiter-marked protected spans with escaping and scalar alignment."""
    if (
        not isinstance(open_delimiter, str)
        or not isinstance(close_delimiter, str)
        or not isinstance(escape, str)
    ):
        raise TypeError('Delimiters and escape must be strings')
    if not open_delimiter or not close_delimiter or open_delimiter == close_delimiter:
        raise ValueError('Open and close delimiters must be distinct non-empty strings')
    if escape and escape in (open_delimiter, close_delimiter):
        raise ValueError('Escape token must differ from delimiters')
    src_res = inspect_unicode_scalars(text)
    open_res = inspect_unicode_scalars(open_delimiter)
    close_res = inspect_unicode_scalars(close_delimiter)
    esc_res = inspect_unicode_scalars(escape)
    if open_res['scalars'] is None or close_res['scalars'] is None or esc_res['scalars'] is None:
        raise ValueError('Delimiters and escape must be valid Unicode scalar strings')
    scalars = src_res['scalars']
    if scalars is None:
        return {
            'original': text,
            'strippedText': None,
            'status': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'issueOffset': None,
            'openDelimiter': open_delimiter,
            'closeDelimiter': close_delimiter,
            'escape': escape,
            'spans': None,
            'scalarPartition': None,
        }
    open_s = open_res['scalars']
    close_s = close_res['scalars']
    esc_s = esc_res['scalars']
    n = len(scalars)
    o_len, c_len, e_len = len(open_s), len(close_s), len(esc_s)

    def _matches(pos: int, seq: list[int]) -> bool:
        m = len(seq)
        return pos + m <= n and scalars[pos : pos + m] == seq

    spans: list[dict] = []
    partition: list[list[int]] = []
    stripped_scalars: list[int] = []
    in_protected = False
    seg_orig_start = 0
    seg_out_start = 0
    seg_scalars: list[int] = []
    pos = 0
    while pos < n:
        if e_len > 0 and _matches(pos, esc_s):
            after = pos + e_len
            tok = None
            for cand in (esc_s, open_s, close_s):
                if _matches(after, cand):
                    tok = cand
                    break
            if tok is not None:
                out_pos = len(stripped_scalars)
                stripped_scalars.extend(tok)
                seg_scalars.extend(tok)
                partition.append([pos, after + len(tok), out_pos, out_pos + len(tok)])
                pos = after + len(tok)
                continue
        if _matches(pos, open_s):
            if in_protected:
                return {
                    'original': text,
                    'strippedText': None,
                    'status': 'unavailable',
                    'reason': 'Nested protected delimiter',
                    'issueOffset': pos,
                    'openDelimiter': open_delimiter,
                    'closeDelimiter': close_delimiter,
                    'escape': escape,
                    'spans': None,
                    'scalarPartition': None,
                }
            if seg_scalars or pos > seg_orig_start:
                spans.append(
                    {
                        'kind': 'convertible',
                        'text': ''.join(chr(c) for c in seg_scalars),
                        'originalStart': seg_orig_start,
                        'originalEnd': pos,
                        'strippedStart': seg_out_start,
                        'strippedEnd': len(stripped_scalars),
                    }
                )
            out_pos = len(stripped_scalars)
            partition.append([pos, pos + o_len, out_pos, out_pos])
            in_protected = True
            seg_orig_start = pos
            seg_out_start = out_pos
            seg_scalars = []
            pos += o_len
            continue
        if _matches(pos, close_s):
            if not in_protected:
                return {
                    'original': text,
                    'strippedText': None,
                    'status': 'unavailable',
                    'reason': 'Unexpected closing protected delimiter',
                    'issueOffset': pos,
                    'openDelimiter': open_delimiter,
                    'closeDelimiter': close_delimiter,
                    'escape': escape,
                    'spans': None,
                    'scalarPartition': None,
                }
            out_pos = len(stripped_scalars)
            spans.append(
                {
                    'kind': 'protected',
                    'text': ''.join(chr(c) for c in seg_scalars),
                    'originalStart': seg_orig_start,
                    'originalEnd': pos + c_len,
                    'strippedStart': seg_out_start,
                    'strippedEnd': out_pos,
                }
            )
            partition.append([pos, pos + c_len, out_pos, out_pos])
            in_protected = False
            seg_orig_start = pos + c_len
            seg_out_start = out_pos
            seg_scalars = []
            pos += c_len
            continue
        cp = scalars[pos]
        out_pos = len(stripped_scalars)
        stripped_scalars.append(cp)
        seg_scalars.append(cp)
        partition.append([pos, pos + 1, out_pos, out_pos + 1])
        pos += 1
    if in_protected:
        return {
            'original': text,
            'strippedText': None,
            'status': 'unavailable',
            'reason': 'Unclosed protected delimiter',
            'issueOffset': seg_orig_start,
            'openDelimiter': open_delimiter,
            'closeDelimiter': close_delimiter,
            'escape': escape,
            'spans': None,
            'scalarPartition': None,
        }
    if seg_scalars or pos > seg_orig_start:
        spans.append(
            {
                'kind': 'convertible',
                'text': ''.join(chr(c) for c in seg_scalars),
                'originalStart': seg_orig_start,
                'originalEnd': pos,
                'strippedStart': seg_out_start,
                'strippedEnd': len(stripped_scalars),
            }
        )
    return {
        'original': text,
        'strippedText': ''.join(chr(c) for c in stripped_scalars),
        'status': 'observed',
        'reason': None,
        'issueOffset': None,
        'openDelimiter': open_delimiter,
        'closeDelimiter': close_delimiter,
        'escape': escape,
        'spans': spans,
        'scalarPartition': partition,
    }


parseProtectedSpans = parse_protected_spans


_ACCESSIBILITY_LANG_MAP = {
    'auto': None,
    'sanskrit': ('sa', 'Devanagari'),
    'hindi': ('hi', 'Devanagari'),
    'awadhi': ('awa', 'Devanagari'),
    'braj': ('bra', 'Devanagari'),
    'prakrit': ('pra', 'Devanagari'),
    'gujarati': ('gu', 'Gujarati'),
    'english': ('en', 'Latin'),
}


def _is_rtl_scalar(cp: int) -> bool:
    return (
        (0x0590 <= cp <= 0x05FF)
        or (0x0600 <= cp <= 0x06FF)
        or (0x0750 <= cp <= 0x077F)
        or (0x08A0 <= cp <= 0x08FF)
        or (0xFB50 <= cp <= 0xFDFF)
        or (0xFE70 <= cp <= 0xFEFF)
    )


def inspect_accessibility_metadata(text: str, language: str = 'auto') -> dict:
    """Build logical reading-order runs with script/BCP-47 metadata without bidi reordering."""
    if not isinstance(language, str):
        raise TypeError('language must be a string')
    lang_key = language.lower()
    if lang_key not in _ACCESSIBILITY_LANG_MAP:
        raise ValueError(f'Unsupported accessibility language declaration: {language}')
    scalar_res = inspect_unicode_scalars(text)
    if scalar_res['scalars'] is None:
        return {
            'original': text,
            'status': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'declaredLanguage': lang_key,
            'bidiReorderingApplied': False,
            'hasMixedDirectionality': None,
            'paragraphCount': None,
            'lineCount': None,
            'runs': None,
        }
    lines = text.split('\n')
    runs: list[dict] = []
    paragraph_idx = 0
    in_paragraph = False
    scalar_cursor = 0
    reading_idx = 0
    has_ltr = False
    has_rtl = False
    lang_cfg = _ACCESSIBILITY_LANG_MAP[lang_key]
    for line_idx, line in enumerate(lines):
        if line.strip() == '':
            if in_paragraph:
                paragraph_idx += 1
                in_paragraph = False
        else:
            in_paragraph = True
            span_res = inspect_script_spans(line)
            for span in span_res['spans']:
                run_text = span['text']
                run_scalars = [ord(ch) for ch in run_text]
                has_rtl_run = any(_is_rtl_scalar(cp) for cp in run_scalars)
                has_ltr_run = span['script'] in ('Devanagari', 'Gujarati', 'Latin')
                if has_rtl_run and not has_ltr_run:
                    directionality = 'rtl'
                    has_rtl = True
                elif has_ltr_run and not has_rtl_run:
                    directionality = 'ltr'
                    has_ltr = True
                elif has_ltr_run and has_rtl_run:
                    directionality = 'mixed'
                    has_ltr = True
                    has_rtl = True
                else:
                    directionality = 'neutral'
                bcp47 = (
                    lang_cfg[0] if lang_cfg is not None and span['script'] == lang_cfg[1] else 'und'
                )
                runs.append(
                    {
                        'readingOrderIndex': reading_idx,
                        'paragraphIndex': paragraph_idx,
                        'lineIndex': line_idx,
                        'text': run_text,
                        'start': scalar_cursor + span['start'],
                        'end': scalar_cursor + span['end'],
                        'script': span['script'],
                        'bcp47LanguageTag': bcp47,
                        'directionality': directionality,
                    }
                )
                reading_idx += 1
        scalar_cursor += len(line) + (1 if line_idx + 1 < len(lines) else 0)
    para_count = paragraph_idx + (1 if in_paragraph else 0)
    return {
        'original': text,
        'status': 'observed',
        'reason': None,
        'declaredLanguage': lang_key,
        'bidiReorderingApplied': False,
        'hasMixedDirectionality': has_ltr and has_rtl,
        'paragraphCount': para_count,
        'lineCount': len(lines),
        'runs': runs,
    }


inspectAccessibilityMetadata = inspect_accessibility_metadata

__all__ = [
    'classifyOffsetDivergence',
    'classify_offset_divergence',
    'detectLatinSchemes',
    'detect_latin_schemes',
    'inspectAccessibilityMetadata',
    'inspectAksaras',
    'inspectAtomicGroups',
    'inspectConjuncts',
    'inspectConversionLoss',
    'inspectMatras',
    'inspectScriptSpans',
    'inspectSyllables',
    'inspect_accessibility_metadata',
    'inspect_aksaras',
    'inspect_atomic_groups',
    'inspect_conjuncts',
    'inspect_conversion_loss',
    'inspect_matras',
    'inspect_script_spans',
    'inspect_syllables',
    'parseProtectedSpans',
    'parse_protected_spans',
]
