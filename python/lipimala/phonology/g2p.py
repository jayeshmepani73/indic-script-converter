"""Rule-based non-neural Brahmic (Devanagari/Gujarati) to IPA G2P analyzer."""

from __future__ import annotations

import unicodedata

from ..indic_inspection import inspect_aksaras
from ..text_inspection import inspect_unicode_scalars

_SUPPORTED_LANGUAGES = frozenset({'sanskrit', 'hindi', 'gujarati', 'awadhi', 'braj', 'prakrit'})
_SCHWA_POLICIES = frozenset({'language', 'final', 'none'})
_SCHWA_DELETING_LANGUAGES = frozenset({'hindi', 'gujarati'})

_CONSONANTS_IPA = {
    'क': 'k',
    'ख': 'kʰ',
    'ग': 'ɡ',
    'घ': 'ɡʱ',
    'ङ': 'ŋ',
    'च': 't͡ʃ',
    'छ': 't͡ʃʰ',
    'ज': 'd͡ʒ',
    'झ': 'd͡ʒʱ',
    'ञ': 'ɲ',
    'ट': 'ʈ',
    'ठ': 'ʈʰ',
    'ड': 'ɖ',
    'ढ': 'ɖʱ',
    'ण': 'ɳ',
    'त': 't̪',
    'थ': 't̪ʰ',
    'द': 'd̪',
    'ध': 'd̪ʱ',
    'न': 'n̪',
    'प': 'p',
    'फ': 'pʰ',
    'ब': 'b',
    'भ': 'bʱ',
    'म': 'm',
    'य': 'j',
    'र': 'ɾ',
    'ल': 'l',
    'ळ': 'ɭ',
    'ऴ': 'ɻ',
    'व': 'ʋ',
    'श': 'ʃ',
    'ष': 'ʂ',
    'स': 's',
    'ह': 'ɦ',
    'क़': 'q',
    'ख़': 'x',
    'ग़': 'ɣ',
    'ज़': 'z',
    'ड़': 'ɽ',
    'ढ़': 'ɽʱ',
    'फ़': 'f',
    'य़': 'j',
    'ऩ': 'n',
    'ऱ': 'r',
    'ॹ': 'ʒ',
    'ॺ': 'j',
    'ॸ': 'ɖ',
    'ॻ': 'ɠ',
    'ॼ': 'ʄ',
    'ॾ': 'ᶑ',
    'ॿ': 'ɓ',
    'ક': 'k',
    'ખ': 'kʰ',
    'ગ': 'ɡ',
    'ઘ': 'ɡʱ',
    'ઙ': 'ŋ',
    'ચ': 't͡ʃ',
    'છ': 't͡ʃʰ',
    'જ': 'd͡ʒ',
    'ઝ': 'd͡ʒʱ',
    'ઞ': 'ɲ',
    'ટ': 'ʈ',
    'ઠ': 'ʈʰ',
    'ડ': 'ɖ',
    'ઢ': 'ɖʱ',
    'ણ': 'ɳ',
    'ત': 't̪',
    'થ': 't̪ʰ',
    'દ': 'd̪',
    'ધ': 'd̪ʱ',
    'ન': 'n̪',
    'પ': 'p',
    'ફ': 'pʰ',
    'બ': 'b',
    'ભ': 'bʱ',
    'મ': 'm',
    'ય': 'j',
    'ર': 'ɾ',
    'લ': 'l',
    'ળ': 'ɭ',
    'વ': 'ʋ',
    'શ': 'ʃ',
    'ષ': 'ʂ',
    'સ': 's',
    'હ': 'ɦ',
    'ૹ': 'ʒ',
}

_NUKTA_PAIRS = {
    ('क', '़'): 'q',
    ('ख', '़'): 'x',
    ('ग', '़'): 'ɣ',
    ('ज', '़'): 'z',
    ('ड', '़'): 'ɽ',
    ('ढ', '़'): 'ɽʱ',
    ('फ', '़'): 'f',
    ('ક', '઼'): 'q',
    ('ખ', '઼'): 'x',
    ('ગ', '઼'): 'ɣ',
    ('જ', '઼'): 'z',
    ('ડ', '઼'): 'ɽ',
    ('ઢ', '઼'): 'ɽʱ',
    ('ફ', '઼'): 'f',
    ('બ', '઼'): 'ɓ',
}

_KHOJA_MAP = {
    ('સ', '૾'): 'θ',
    ('ઝ', '૾'): 'ð',
    ('ઝ', '૿'): 'zˤ',
    ('ક', '૽'): 'q',
    ('ખ', '૽'): 'x',
    ('ગ', '૽'): 'ɣ',
    ('ત', '૽'): 'tˤ',
    ('સ', '૽'): 'sˤ',
    ('ઝ', '૽'): 'dˤ',
    ('હ', '૽'): 'ħ',
}

_VIRAMAS = frozenset({'्', '્'})
_NUKTAS = frozenset({'़', '઼'})
_ANUSVARAS = frozenset({'ं', 'ં'})
_VISARGAS = frozenset({'ः', 'ઃ'})
_CANDRABINDUS = frozenset({'ँ', 'ઁ', 'ऀ'})
_OM_CHARS = frozenset({'ॐ', 'ૐ', 'ꣽ'})
_FORMAT_CONTROLS = frozenset({'\u200c', '\u200d', '\u034f'})
_UNCERTAIN_VOWELS = frozenset('ऄऎऒऍऑॲॳॴॵॶॷꣾꣿऍॅऑॉऎॆऒॊऺऻॏॕॖॗઍૅઑૉ')
_VOWEL_CHARS = frozenset('अआइईउऊऋॠऌएऐओऔऍऑऎऒॲऄॳॴॵॶॷꣾઅઆઇઈઉઊઋૠઌએઐઓઔઍઑािीुूृॄॢेैोौॅॉॆॊऺऻॏॕॖॗꣿાિીુૂૃૄૢેૈોૌૅૉ')


def _is_virama_end(chars: list[str], idx: int) -> bool:
    return all(c in _FORMAT_CONTROLS for c in chars[idx + 1 :])


def _vowel_ipa(ch: str | None, language: str) -> tuple[str, list[str], str | None]:
    short_a = 'a' if language in ('sanskrit', 'prakrit', 'awadhi', 'braj') else 'ə'
    if ch is None:
        return short_a, [], None
    if ch in ('अ', 'અ'):
        return short_a, [], None
    if ch in ('आ', 'ा', 'આ', 'ા'):
        return 'aː', [], None
    if ch in ('इ', 'ि', 'ઇ', 'િ'):
        if language == 'gujarati':
            return 'i', ['ɪ'], 'gujarati-vowel-length-neutralization'
        return ('i' if language in ('sanskrit', 'prakrit') else 'ɪ'), [], None
    if ch in ('ई', 'ी', 'ઈ', 'ી'):
        if language == 'gujarati':
            return 'i', ['iː'], 'gujarati-vowel-length-neutralization'
        return 'iː', [], None
    if ch in ('उ', 'ु', 'ઉ', 'ુ'):
        if language == 'gujarati':
            return 'u', ['ʊ'], 'gujarati-vowel-length-neutralization'
        return ('u' if language in ('sanskrit', 'prakrit') else 'ʊ'), [], None
    if ch in ('ऊ', 'ू', 'ઊ', 'ૂ'):
        if language == 'gujarati':
            return 'u', ['uː'], 'gujarati-vowel-length-neutralization'
        return 'uː', [], None
    if ch in ('ऋ', 'ृ', 'ઋ', 'ૃ'):
        if language == 'sanskrit':
            return 'r̩', [], None
        return 'ɾɪ', ['ɾʊ', 'r̩'], 'vocalic-r-modern-realization'
    if ch in ('ॠ', 'ॄ', 'ૠ', 'ૄ'):
        return 'r̩ː', [], None
    if ch in ('ऌ', 'ॢ', 'ઌ', 'ૢ'):
        return 'l̩', [], None
    if ch in ('ए', 'े', 'એ', 'ે'):
        return 'eː', [], None
    if ch in ('ऐ', 'ै', 'ઐ', 'ૈ'):
        if language in ('sanskrit', 'prakrit'):
            return 'aːi', ['əi'], None
        return 'ɛː', ['əɪ'], 'diphthong-monophthong-variation'
    if ch in ('ओ', 'ो', 'ઓ', 'ો'):
        return 'oː', [], None
    if ch in ('औ', 'ौ', 'ઔ', 'ૌ'):
        if language in ('sanskrit', 'prakrit'):
            return 'aːu', ['əu'], None
        return 'ɔː', ['əʊ'], 'diphthong-monophthong-variation'
    if ch in ('ऍ', 'ॅ', 'ॲ', 'ઍ', 'ૅ'):
        return 'æ', ['ɛ'], 'candra-vowel-quality-depends-on-profile'
    if ch in ('ऑ', 'ॉ', 'ઑ', 'ૉ'):
        return 'ɔ', ['ɒ'], 'candra-vowel-quality-depends-on-profile'
    if ch in ('ऎ', 'ॆ', 'ऄ'):
        return 'e', ['ɛ'], 'regional-short-e-profile-dependent'
    if ch in ('ऒ', 'ॊ'):
        return 'o', ['ɔ'], 'regional-short-o-profile-dependent'
    return short_a, [], 'unmapped-extended-vowel'


def _parse_aksara_ipa(
    unit_text: str, language: str
) -> tuple[str, str, bool, bool, bool, bool, list[str], list[str]]:
    """Return (onset_ipa, vowel_ipa, has_inherent, has_explicit_vowel, has_nasal_stop, has_visarga, alts, reasons)."""
    nfd = unicodedata.normalize('NFD', unit_text)
    chars = list(nfd)
    if any(ch in _OM_CHARS for ch in chars):
        return '', 'oːm', False, True, False, False, [], []
    if chars == ['ऽ'] or chars == ['ઽ']:
        return '', '', False, False, False, False, [], []
    onset_parts: list[str] = []
    vowel_char: str | None = None
    has_virama_end = False
    has_sukun = 'ૺ' in chars
    has_anusvara = any(ch in _ANUSVARAS for ch in chars)
    has_visarga = any(ch in _VISARGAS for ch in chars)
    has_candrabindu = any(ch in _CANDRABINDUS for ch in chars)
    alts: list[str] = []
    reasons: list[str] = []

    i = 0
    n = len(chars)
    last_consonant_char: str | None = None
    last_consonant_idx = -1
    while i < n:
        ch = chars[i]
        if ch in _FORMAT_CONTROLS:
            i += 1
            continue
        if (
            ch in _VIRAMAS
            or ch in _NUKTAS
            or ch in _ANUSVARAS
            or ch in _VISARGAS
            or ch in _CANDRABINDUS
        ):
            if ch in _VIRAMAS and _is_virama_end(chars, i):
                has_virama_end = True
            i += 1
            continue
        if ch in ('ૺ', 'ૻ', 'ૼ', '૽', '૾', '૿'):
            if ch == 'ૻ' and onset_parts:
                onset_parts.append(onset_parts[-1])
            elif ch == 'ૼ':
                reasons.append('khoja-maddah-length-profile-dependent')
            elif ch in ('૽', '૾', '૿'):
                if last_consonant_char is not None and (last_consonant_char, ch) in _KHOJA_MAP:
                    onset_parts[last_consonant_idx] = _KHOJA_MAP[(last_consonant_char, ch)]
                    last_consonant_char = None
                reasons.append('khoja-arabic-convention-dependent')
            i += 1
            continue
        if ch in _CONSONANTS_IPA:
            c_ipa = _CONSONANTS_IPA[ch]
            next_unmodified = False
            if i + 1 < n and chars[i + 1] in _NUKTAS and (ch, chars[i + 1]) in _NUKTA_PAIRS:
                c_ipa = _NUKTA_PAIRS[(ch, chars[i + 1])]
                i += 2
            elif i + 1 < n and chars[i + 1] in ('૽', '૾', '૿') and (ch, chars[i + 1]) in _KHOJA_MAP:
                c_ipa = _KHOJA_MAP[(ch, chars[i + 1])]
                reasons.append('khoja-arabic-convention-dependent')
                i += 2
            else:
                next_unmodified = True
                i += 1
            if next_unmodified:
                last_consonant_char = ch
                last_consonant_idx = len(onset_parts)
            else:
                last_consonant_char = None
            onset_parts.append(c_ipa)
            if i < n and chars[i] in _VIRAMAS:
                if _is_virama_end(chars, i):
                    has_virama_end = True
                i += 1
            continue
        if ch in _UNCERTAIN_VOWELS:
            reasons.append('extended-vowel-profile-dependent')
        # Dependent or independent vowel
        if ch in _VOWEL_CHARS:
            vowel_char = ch
        i += 1

    # Detect ज् + ञ / જ્ + ઞ cluster ambiguity
    if ('ज' in chars and 'ञ' in chars and '्' in chars) or (
        'જ' in chars and 'ઞ' in chars and '્' in chars
    ):
        reasons.append('jnya-cluster-regional-variation')
        if language == 'sanskrit':
            alts.extend(['ɡj', 'd̪ɲ', 'ɡn'])
        elif language == 'gujarati':
            onset_parts = ['ɡ', 'n']
            alts.extend(['ɟɲ', 'ɡj'])
        else:
            onset_parts = ['ɡ', 'j']
            alts.extend(['ɟɲ', 'd̪ɲ'])

    if 'व' in chars or 'વ' in chars:
        reasons.append('labiodental-approximant-allophony')
        alts.append('w')

    onset_ipa = ''.join(onset_parts)
    if has_virama_end or has_sukun:
        return onset_ipa, '', False, False, has_anusvara, has_visarga, alts, reasons

    v_ipa, v_alts, v_reason = _vowel_ipa(vowel_char, language)
    if v_reason:
        reasons.append(v_reason)
    alts.extend(v_alts)
    if has_candrabindu:
        v_ipa = v_ipa + '\u0303'
    if has_anusvara:
        reasons.append('anusvara-nasal-realization')
        v_ipa = v_ipa + '̃'
        alts.append('homorganic-nasal-stop')
    if has_visarga:
        v_ipa = v_ipa + 'h'
    has_inherent = (vowel_char is None) and bool(onset_parts)
    has_explicit = vowel_char is not None
    return (
        onset_ipa,
        v_ipa,
        has_inherent,
        has_explicit,
        has_anusvara or has_candrabindu,
        has_visarga,
        alts,
        reasons,
    )


def brahmic_to_ipa(
    text: str,
    language: str = 'sanskrit',
    schwa_policy: str = 'language',
) -> dict:
    """Rule-based non-neural G2P converting Devanagari/Gujarati text into phonemic IPA."""
    if not isinstance(language, str):
        raise TypeError('language must be a string')
    if not isinstance(schwa_policy, str):
        raise TypeError('schwa_policy must be a string')
    lang = language.lower()
    pol = schwa_policy.lower()
    if lang not in _SUPPORTED_LANGUAGES:
        raise ValueError(f'Unsupported G2P language: {language}')
    if pol not in _SCHWA_POLICIES:
        raise ValueError(f'Unsupported schwa policy: {schwa_policy}')
    scalar_res = inspect_unicode_scalars(text)
    if scalar_res['scalars'] is None:
        return {
            'original': text,
            'status': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'language': lang,
            'schwaPolicy': pol,
            'notation': 'phonemic',
            'ipa': None,
            'words': None,
            'ambiguityCount': None,
            'provenance': 'Panini Astadhyayi / Ohala (1977) / Cardona Gujarati Grammar',
        }
    aks_res = inspect_aksaras(text)
    raw_words: list[list[dict]] = []
    cur: list[dict] = []
    for u in aks_res['units']:
        if u['script'] in ('Devanagari', 'Gujarati'):
            cur.append(u)
        else:
            if cur:
                raw_words.append(cur)
                cur = []
    if cur:
        raw_words.append(cur)
    if not raw_words:
        return {
            'original': text,
            'status': 'unavailable',
            'reason': 'No Devanagari or Gujarati words present',
            'language': lang,
            'schwaPolicy': pol,
            'notation': 'phonemic',
            'ipa': None,
            'words': [],
            'ambiguityCount': 0,
            'provenance': 'Panini Astadhyayi / Ohala (1977) / Cardona Gujarati Grammar',
        }

    del_final = pol == 'final' or (pol == 'language' and lang in _SCHWA_DELETING_LANGUAGES)
    del_medial = pol == 'language' and lang in _SCHWA_DELETING_LANGUAGES

    word_entries: list[dict] = []
    all_ipa_words: list[str] = []
    total_ambiguities = 0
    for w_units in raw_words:
        parsed = [_parse_aksara_ipa(u['text'], lang) for u in w_units]
        m = len(w_units)
        deleted = [False] * m
        if del_final and m >= 2:
            last_onset, _, last_inh, _, last_nasal, last_vis, _, _ = parsed[-1]
            if (
                last_inh
                and w_units[-1]['conjunctBonds'] == 0
                and not last_nasal
                and not last_vis
                and last_onset != ''
            ):
                deleted[-1] = True
        if del_medial and m >= 3:
            for idx in range(1, m - 1):
                _, _, cur_inh, _, cur_nasal, cur_vis, _, _ = parsed[idx]
                _, _, prev_inh, prev_exp, _, _, _, _ = parsed[idx - 1]
                _, _, _, next_exp, _, _, _, _ = parsed[idx + 1]
                if (
                    cur_inh
                    and w_units[idx]['conjunctBonds'] == 0
                    and not cur_nasal
                    and not cur_vis
                    and not deleted[idx - 1]
                    and (prev_inh or prev_exp)
                    and next_exp
                    and not deleted[idx + 1]
                ):
                    deleted[idx] = True

        syl_ipa: list[str] = []
        word_alts: list[str] = []
        word_reasons: list[str] = []
        for idx, (onset, v_ipa, _, _, _, _, alts, reasons) in enumerate(parsed):
            word_alts.extend(alts)
            word_reasons.extend(reasons)
            if deleted[idx] or (v_ipa == '' and onset != ''):
                if syl_ipa:
                    syl_ipa[-1] = syl_ipa[-1] + onset
                else:
                    syl_ipa.append(onset)
            else:
                syl_ipa.append(onset + v_ipa)

        joined = '.'.join(syl_ipa)
        unique_reasons = list(dict.fromkeys(word_reasons))
        unique_alts = list(dict.fromkeys(word_alts))
        if unique_reasons:
            total_ambiguities += 1
        word_entries.append(
            {
                'word': ''.join(u['text'] for u in w_units),
                'ipa': f'/{joined}/',
                'syllables': syl_ipa,
                'alternatives': unique_alts,
                'ambiguousReasons': unique_reasons,
            }
        )
        all_ipa_words.append(joined)

    has_ambig = total_ambiguities > 0
    return {
        'original': text,
        'status': 'uncertain' if has_ambig else 'observed',
        'reason': 'One or more segments carry profile or lexical ambiguity' if has_ambig else None,
        'language': lang,
        'schwaPolicy': pol,
        'notation': 'phonemic',
        'ipa': f'/{" ".join(all_ipa_words)}/',
        'words': word_entries,
        'ambiguityCount': total_ambiguities,
        'provenance': 'Panini Astadhyayi / Ohala (1977) / Cardona Gujarati Grammar',
    }


brahmicToIpa = brahmic_to_ipa
