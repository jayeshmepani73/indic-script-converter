"""Ordinal sonority sequencing and syllable-contour violation analyzer."""

from __future__ import annotations

_LOW_VOWELS = frozenset('aɑɒæɐ')
_MID_VOWELS = frozenset('eoɛɔəɘɵɤɜɞøœ')
_HIGH_VOWELS = frozenset('iuyɪʏʊɨʉɯ')
_GLIDES = frozenset('jwʋɰɥɹɻ')
_LIQUIDS = frozenset('rɾɽʀlɭʎʟ')
_NASALS = frozenset('mɱnɳɲŋɴ')
_FRICATIVES = frozenset('ɸβfvθðszʃʒʂʐɕʑçʝxɣχʁħʕhɦɬɮ')
_STOPS = frozenset('pbtdʈɖcɟkɡgqɢʔɓɗʄɠʛʧʤʦʣʨʥ')


def sonority_rank(segment: str) -> int | None:
    """Return ordinal sonority rank (0=stop/affricate .. 7=low vowel) or None if unknown."""
    if not isinstance(segment, str) or not segment:
        return None
    if '͡' in segment or '͜' in segment:
        return 0
    base = segment[0]
    if base in _LOW_VOWELS:
        return 7
    if base in _MID_VOWELS:
        return 6
    if base in _HIGH_VOWELS:
        return 5
    if base in _GLIDES:
        return 4
    if base in _LIQUIDS:
        return 3
    if base in _NASALS:
        return 2
    if base in _FRICATIVES:
        return 1
    if base in _STOPS:
        return 0
    return None


def inspect_sonority(syllables: list[list[str]]) -> dict:
    """Evaluate ordinal sonority rises, falls, and SSP violations over IPA syllables."""
    if not isinstance(syllables, list):
        raise TypeError('Expected a list of syllables (each a list of IPA segment strings)')
    for syl in syllables:
        if not isinstance(syl, list) or not syl or any(not isinstance(s, str) for s in syl):
            raise ValueError('Each syllable must be a non-empty list of IPA segment strings')
    if not syllables:
        return {
            'status': 'unavailable',
            'reason': 'No syllables supplied',
            'syllableCount': 0,
            'totalRises': None,
            'totalFalls': None,
            'totalViolations': None,
            'sspCompliantSyllableCount': None,
            'syllables': [],
            'provenance': 'Clements (1990) / Parker (2002) Ordinal Sonority Hierarchy',
        }
    analyzed: list[dict] = []
    total_rises = 0
    total_falls = 0
    total_violations = 0
    compliant_count = 0
    has_uncertain = False
    for syl in syllables:
        ranks = [sonority_rank(seg) for seg in syl]
        if any(r is None for r in ranks):
            has_uncertain = True
            unknown = [seg for seg, r in zip(syl, ranks, strict=True) if r is None]
            analyzed.append(
                {
                    'segments': list(syl),
                    'ranks': ranks,
                    'status': 'uncertain',
                    'reason': 'Contains unclassified IPA segment',
                    'unclassifiedSegments': unknown,
                    'peakIndex': None,
                    'rises': None,
                    'falls': None,
                    'onsetViolations': None,
                    'codaViolations': None,
                    'isSspCompliant': None,
                }
            )
            continue
        int_ranks = [int(r) for r in ranks if r is not None]
        peak_val = max(int_ranks)
        peak_idx = int_ranks.index(peak_val)
        rises = 0
        onset_viol = 0
        for i in range(peak_idx):
            if int_ranks[i] < int_ranks[i + 1]:
                rises += 1
            else:
                onset_viol += 1
        falls = 0
        coda_viol = 0
        for i in range(peak_idx, len(int_ranks) - 1):
            if int_ranks[i] > int_ranks[i + 1]:
                falls += 1
            else:
                coda_viol += 1
        compliant = onset_viol == 0 and coda_viol == 0
        total_rises += rises
        total_falls += falls
        total_violations += onset_viol + coda_viol
        if compliant:
            compliant_count += 1
        analyzed.append(
            {
                'segments': list(syl),
                'ranks': int_ranks,
                'status': 'observed',
                'reason': None,
                'unclassifiedSegments': [],
                'peakIndex': peak_idx,
                'rises': rises,
                'falls': falls,
                'onsetViolations': onset_viol,
                'codaViolations': coda_viol,
                'isSspCompliant': compliant,
            }
        )
    return {
        'status': 'uncertain' if has_uncertain else 'observed',
        'reason': 'At least one syllable contains an unclassified IPA segment'
        if has_uncertain
        else None,
        'syllableCount': len(syllables),
        'totalRises': None if has_uncertain else total_rises,
        'totalFalls': None if has_uncertain else total_falls,
        'totalViolations': None if has_uncertain else total_violations,
        'sspCompliantSyllableCount': None if has_uncertain else compliant_count,
        'syllables': analyzed,
        'provenance': 'Clements (1990) / Parker (2002) Ordinal Sonority Hierarchy',
    }


inspectSonority = inspect_sonority
sonorityRank = sonority_rank
