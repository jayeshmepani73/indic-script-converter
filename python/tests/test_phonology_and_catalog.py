import json
from pathlib import Path

from lipimala import (
    brahmic_to_ipa,
    build_analysis_evidence,
    compose_scalar_spans,
    convert_with_protected_spans,
    get_profile,
    inspect_accessibility_metadata,
    inspect_atomic_groups,
    inspect_ipa,
    inspect_morphology_markers,
    inspect_normalization_layers,
    inspect_script_traps,
    inspect_sonority,
    list_profiles,
    parse_protected_spans,
    resolve_latin_collision,
    split_sanskrit_sandhi,
)
import pytest


def _load() -> dict:
    return json.loads(
        Path(__file__).with_name('phonology-and-catalog.json').read_text(encoding='utf8')
    )


def test_phonology_and_catalog_shared_cases():
    data = _load()
    assert (
        build_analysis_evidence(
            'observed',
            0.875,
            unit='matra-ratio',
            numerator=7,
            denominator=8,
            coverage=1.0,
            profile='sanskrit',
            formula_version='1.0',
            provenance='Pingala / Paninian',
        )
        == data['evidence'][0]
    )
    assert (
        build_analysis_evidence(
            'unavailable',
            None,
            'No dictionary evidence',
            unit='item',
            coverage=0.0,
        )
        == data['evidence'][1]
    )

    assert (
        compose_scalar_spans(
            'abc',
            'axby',
            [[0, 1, 0, 2], [1, 2, 2, 3], [2, 3, 3, 4]],
            'AXBYZ',
            [[0, 2, 0, 2], [2, 3, 2, 3], [3, 4, 3, 5]],
        )
        == data['composeSpans'][0]
    )
    assert (
        compose_scalar_spans(
            'abc',
            'ac',
            [[0, 1, 0, 1], [1, 2, 1, 1], [2, 3, 1, 2]],
            'aZc',
            [[0, 1, 0, 1], [1, 1, 1, 2], [1, 2, 2, 3]],
        )
        == data['composeSpans'][1]
    )

    for c in data['normalizationLayers']:
        assert inspect_normalization_layers(c['original'], c['form']) == c

    for c in data['atomicGroups']:
        assert inspect_atomic_groups(c['original']) == c

    assert parse_protected_spans(data['protectedSpans'][0]['original']) == data['protectedSpans'][0]
    assert parse_protected_spans(data['protectedSpans'][1]['original']) == data['protectedSpans'][1]
    assert (
        convert_with_protected_spans(data['protectedSpans'][2]['original'], 'deva_to_latn_iast')
        == data['protectedSpans'][2]
    )
    assert (
        convert_with_protected_spans(
            data['protectedSpans'][3]['original'],
            'deva_to_latn_iast',
            protected_ranges=[[7, 11]],
        )
        == data['protectedSpans'][3]
    )

    for c in data['accessibility']:
        assert inspect_accessibility_metadata(c['original'], c['declaredLanguage']) == c

    for c in data['ipa']:
        r = inspect_ipa(c['original'])
        assert r['status'] == c['status']
        assert r['notation'] == c['notation']
        assert r['segments'] == c['segments']
        assert r['vowelToConsonantRatio'] == c['vowelToConsonantRatio']
        if c['phonemeEntropyBits'] is None:
            assert r['phonemeEntropyBits'] is None
        else:
            assert abs(r['phonemeEntropyBits'] - c['phonemeEntropyBits']) <= 1e-12

    assert (
        inspect_sonority([['p', 'ɾ', 'eː', 'm'], ['k', 'ə'], ['m', 'ə', 'l']])
        == data['sonority'][0]
    )
    assert inspect_sonority([['s', 't', 'a'], ['k', '?']]) == data['sonority'][1]

    for c in data['g2p']:
        assert (
            brahmic_to_ipa(c['original'], language=c['language'], schwa_policy=c['schwaPolicy'])
            == c
        )

    lp = list_profiles()
    assert lp['profileCount'] == data['profiles']['summary']['profileCount']
    assert lp['curatedCount'] == data['profiles']['summary']['curatedCount']
    assert lp['uncuratedCount'] == data['profiles']['summary']['uncuratedCount']
    for c in data['profiles']['lookup']:
        assert get_profile(c['id']) == c

    for c in data['scriptTraps']:
        assert inspect_script_traps(c['original']) == c

    for c in data['latinCollisions']:
        assert resolve_latin_collision(c['token'], c['scheme']) == c

    for c in data['sandhi']:
        assert split_sanskrit_sandhi(c['original']) == c

    for c in data['morphology']:
        assert inspect_morphology_markers(c['original'], c['language']) == c


def test_phonology_and_catalog_validation_edges():
    bad = '\ud800'
    assert inspect_normalization_layers(bad)['status'] == 'unavailable'
    assert inspect_atomic_groups(bad)['status'] == 'unavailable'
    assert parse_protected_spans(bad)['status'] == 'unavailable'
    assert convert_with_protected_spans(bad, 'deva_to_latn_iast')['status'] == 'unavailable'
    assert inspect_accessibility_metadata(bad)['status'] == 'unavailable'
    assert inspect_ipa(bad)['status'] == 'unavailable'
    assert brahmic_to_ipa(bad)['status'] == 'unavailable'
    assert inspect_script_traps(bad)['status'] == 'unavailable'
    assert split_sanskrit_sandhi(bad)['status'] == 'unavailable'
    assert inspect_morphology_markers(bad)['status'] == 'unavailable'
    with pytest.raises(ValueError):
        inspect_normalization_layers('abc', 'NFKC')
    with pytest.raises(ValueError):
        build_analysis_evidence('observed', None)
    with pytest.raises(ValueError):
        convert_with_protected_spans('abc', 'unknown_target')
    with pytest.raises(ValueError):
        brahmic_to_ipa('क', language='klingon')
    with pytest.raises(ValueError):
        resolve_latin_collision('ṛ', 'unknownScheme')
