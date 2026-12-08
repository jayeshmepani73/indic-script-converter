import json
from pathlib import Path

from lipimala import (
    brahmic_to_ipa,
    build_analysis_evidence,
    compose_scalar_spans,
    constraint_satisfaction,
    convert_with_protected_spans,
    get_profile,
    herdan_c,
    indic_readability,
    inspect_accessibility_metadata,
    inspect_aksaras,
    inspect_atomic_groups,
    inspect_ipa,
    inspect_matras,
    inspect_morphology_markers,
    inspect_normalization_layers,
    inspect_script_traps,
    inspect_sonority,
    inspect_syllables,
    kendall_exact_integers,
    kendall_tau_b,
    list_profiles,
    paired_permutation_test,
    parse_protected_spans,
    resolve_latin_collision,
    spearman_exact_integers,
    spearman_rho,
    split_sanskrit_sandhi,
    to_analysis_evidence,
)
from lipimala.validation.reliability import bland_altman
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


def test_evidence_adapter_rank_precision_and_schwa_control():
    ev_zero = to_analysis_evidence(
        constraint_satisfaction(0, 4),
        unit='constraint-ratio',
        formula_version='1.0',
        provenance='caller',
    )
    assert ev_zero['kind'] == 'observed'
    assert ev_zero['value'] == 0.0
    assert ev_zero['numerator'] == 0
    assert ev_zero['denominator'] == 4
    assert ev_zero['unit'] == 'constraint-ratio'
    assert ev_zero['formulaVersion'] == '1.0'

    ev_herdan = to_analysis_evidence(herdan_c(['a', 'b', 'a']), unit='herdan-c')
    assert ev_herdan['kind'] == 'observed'
    assert ev_herdan['numerator'] == 2
    assert ev_herdan['denominator'] == 3

    ev_aks = to_analysis_evidence(inspect_aksaras('कमल'), unit='aksara')
    assert ev_aks['kind'] == 'observed'
    assert ev_aks['value'] == 3

    ev_unavail = to_analysis_evidence(herdan_c(['a']))
    assert ev_unavail['kind'] == 'unavailable'
    assert ev_unavail['value'] is None

    with pytest.raises(ValueError):
        spearman_rho([9007199254740992, 9007199254740991], [1, 2])
    with pytest.raises(ValueError):
        kendall_tau_b([9007199254740992, 9007199254740991], [1, 2])
    assert spearman_exact_integers(['9007199254740992', '9007199254740993'], ['1', '2'])[
        'value'
    ] == pytest.approx(1.0)
    assert (
        kendall_exact_integers(['9007199254740992', '9007199254740993'], ['1', '2'])['value'] == 1.0
    )
    assert bland_altman([10000000000000000, 10000000000000002], [0, 0])['kind'] == 'observed'

    assert brahmic_to_ipa('कमल', language='hindi', schwa_policy='none')['ipa'] == '/kə.mə.lə/'
    assert brahmic_to_ipa('कमल', language='hindi', schwa_policy='final')['ipa'] == '/kə.məl/'
    assert inspect_syllables('कमल', 'hindi', schwa_policy='none')['count'] == 3
    assert inspect_matras('कमल', 'hindi', schwa_policy='none')['pattern'] == 'LLL'

    assert brahmic_to_ipa('क्\u200d')['ipa'] == '/k/'
    assert brahmic_to_ipa('કુ૽', language='gujarati')['ipa'] == '/qu/'
    assert (
        'khoja-arabic-convention-dependent'
        in brahmic_to_ipa('કુ૽', language='gujarati')['words'][0]['ambiguousReasons']
    )
    ext_g2p = brahmic_to_ipa('कऺ')
    assert ext_g2p['status'] == 'uncertain'
    assert 'unmapped-extended-vowel' in ext_g2p['words'][0]['ambiguousReasons']

    assert inspect_matras('')['status'] == 'unavailable'
    assert inspect_matras('')['matraCount'] is None
    mat_halant = inspect_matras('क्')
    assert mat_halant['status'] == 'uncertain'
    assert mat_halant['matraCount'] is None
    mat_ext = inspect_matras('ॲ')
    assert mat_ext['status'] == 'uncertain'
    assert mat_ext['matraCount'] is None
    assert mat_ext['uncertainSyllableCount'] == 1

    hyph = indic_readability('कमलाला-कमलाला', language='hindi')
    assert hyph['kind'] == 'observed'
    assert hyph['words'] == 1
    assert hyph['polysyllabicWords'] == 1
    with pytest.raises(ValueError):
        indic_readability('\ud800', language='klingon')

    assert split_sanskrit_sandhi('કમલ')['status'] == 'unavailable'
    assert split_sanskrit_sandhi('કમલ')['inputScript'] == 'Gujarati'
    assert split_sanskrit_sandhi('123')['inputScript'] == 'Other'

    import math

    ipa_ws = inspect_ipa('/p\u3000a/')
    assert ipa_ws['status'] == 'observed'
    assert ipa_ws['classifiedCount'] == 2
    ipa_single = inspect_ipa('/p/')
    assert ipa_single['phonemeEntropyBits'] == 0.0
    assert math.copysign(1.0, ipa_single['phonemeEntropyBits']) == 1.0
    perm_zero = paired_permutation_test([-0.0], iterations=10, seed=1)
    assert math.copysign(1.0, perm_zero['observedSum']) == 1.0
