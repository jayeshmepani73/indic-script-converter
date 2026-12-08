import json
from pathlib import Path

from lipimala import (
    classify_offset_divergence,
    compression_ratio,
    detect_latin_schemes,
    hindi_readability_from_counts,
    indic_readability,
    inspect_aksaras,
    inspect_conjuncts,
    inspect_conversion_loss,
    inspect_matras,
    inspect_script_spans,
    inspect_syllables,
    inspect_text_counts,
    matra_complexity_index,
)


def _load() -> dict:
    return json.loads(Path(__file__).with_name('indic-inspection.json').read_text(encoding='utf8'))


def test_indic_inspection_shared_cases():
    data = _load()
    for c in data['aksaras']:
        r = inspect_aksaras(c['text'])
        assert r['status'] == 'observed'
        assert r['count'] == c['count']
        assert r['unitCount'] == c['unitCount']
        assert r['boundaries'] == c['boundaries']
        assert r['aksaras'] == c['aksaras']
        assert ''.join(u['text'] for u in r['units']) == c['text']

    for c in data['conjuncts']:
        r = inspect_conjuncts(c['text'])
        assert r['status'] == 'observed'
        for k in (
            'rawViramaCount',
            'conjunctBondCount',
            'conjunctClusterCount',
            'terminalViramaCount',
            'zwnjBrokenViramaCount',
            'malformedViramaCount',
            'aksaraCount',
            'wordCount',
        ):
            assert r[k] == c[k]
        assert r['conjunctBondsPerWord']['value'] == c['conjunctBondsPerWord']
        assert r['conjunctBondsPer100Words']['value'] == c['conjunctBondsPer100Words']

    for c in data['scriptSpans']:
        r = inspect_script_spans(c['text'])
        assert r['status'] == 'observed'
        assert r['spans'] == c['spans']
        assert r['scriptedSpanCount'] == c['scriptedSpanCount']
        assert r['scriptTransitions'] == c['scriptTransitions']
        assert r['scriptTransitionRate']['value'] == c['scriptTransitionRate']

    for c in data['latinSchemes']:
        r = detect_latin_schemes(c['text'])
        assert r['kind'] == c['kind']
        assert r['ambiguous'] == c['ambiguous']
        assert r['bestCandidate'] == c['bestCandidate']
        assert r['compatibleSchemes'] == c['compatibleSchemes']


def test_indic_inspection_unavailable_surrogate():
    bad = '\ud800'
    assert inspect_aksaras(bad)['status'] == 'unavailable'
    assert inspect_conjuncts(bad)['status'] == 'unavailable'
    assert inspect_script_spans(bad)['status'] == 'unavailable'
    assert detect_latin_schemes(bad)['kind'] == 'unavailable'
    assert inspect_syllables(bad)['status'] == 'unavailable'
    assert inspect_matras(bad)['status'] == 'unavailable'
    assert inspect_text_counts(bad)['status'] == 'unavailable'
    assert compression_ratio(bad)['kind'] == 'unavailable'


def test_indic_prosody_readability_shared_cases():
    data = json.loads(
        Path(__file__).with_name('indic-prosody-readability.json').read_text(encoding='utf8')
    )
    for c in data['syllablesAndMatras']:
        s = inspect_syllables(c['text'], language=c['language'])
        m = inspect_matras(
            c['text'], language=c['language'], anusvara_adds_weight=c['anusvaraAddsWeight']
        )
        assert s['count'] == c['syllableCount']
        assert [x['text'] for x in s['syllables']] == c['syllables']
        assert s['wordCount'] == c['wordCount']
        assert s['polysyllabicWordCount'] == c['polysyllabicWordCount']
        assert m['matraCount'] == c['matraCount']
        assert m['pattern'] == c['pattern']

    hc = data['hindiCountsCase']
    hr = hindi_readability_from_counts(*hc['inputs'])
    assert abs(hr['awl']['value'] - hc['awl']) <= 1e-12
    assert abs(hr['juk']['value'] - hc['juk']) <= 1e-12
    assert abs(hr['rh1']['value'] - hc['rh1']) <= 1e-12
    assert abs(hr['rh2']['value'] - hc['rh2']) <= 1e-12

    for c in data['mciCases']:
        r = matra_complexity_index(c['heavy'], c['classified'])
        assert r['kind'] == c['kind']
        if c['value'] is None:
            assert r['value'] is None
        else:
            assert abs(r['value'] - c['value']) <= 1e-12

    for c in data['indicReadability']:
        r = indic_readability(c['text'], language=c['language'])
        assert r['rh1']['kind'] == c['rh1Kind']
        assert r['rh2']['kind'] == c['rh2Kind']
        if c['rh1Value'] is not None:
            assert abs(r['rh1']['value'] - c['rh1Value']) <= 1e-12
        if c['rh2Value'] is not None:
            assert abs(r['rh2']['value'] - c['rh2Value']) <= 1e-12
        assert abs(r['mci']['value'] - c['mciValue']) <= 1e-12

    for c in data['textCounts']:
        assert inspect_text_counts(c['original']) == c

    for c in data['compression']:
        r = compression_ratio(c['original'])
        assert r['kind'] == c['kind']
        assert r['uncompressedBytes'] == c['uncompressedBytes']
        assert r['compressedBytes'] == c['compressedBytes']
        if c['value'] is None:
            assert r['value'] is None
        else:
            assert abs(r['value'] - c['value']) <= 1e-12

    d = data['offsetDivergence']
    assert classify_offset_divergence(d['source'], d['target']) == d

    for c in data['conversionLoss']:
        assert (
            inspect_conversion_loss(c['source'], c['rendered'], c['profile'], c['direction']) == c
        )
