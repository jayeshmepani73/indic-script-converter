import json
from pathlib import Path

from lipimala import diction_profile, lexical_sophistication, to_analysis_evidence
import pytest


def _assert_close_or_eq(actual, expected, label=''):
    if isinstance(expected, dict):
        assert isinstance(actual, dict), label
        assert set(actual.keys()) == set(expected.keys()), label
        for k in expected:
            _assert_close_or_eq(actual[k], expected[k], f'{label}.{k}')
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected), label
        for idx, (a, e) in enumerate(zip(actual, expected, strict=True)):
            _assert_close_or_eq(a, e, f'{label}[{idx}]')
    elif isinstance(expected, float):
        assert isinstance(actual, float), label
        assert actual == pytest.approx(expected, abs=1e-14), label
    else:
        assert actual == expected, label


def test_lexical_sophistication_shared_vectors_and_validation():
    data = json.loads(
        Path(__file__).with_name('lexical-sophistication-and-diction.json').read_text()
    )
    for case in data['sophisticationCases']:
        res = lexical_sophistication(
            case['tokens'],
            case['referenceFrequencies'],
            reference_total=case['referenceTotal'],
            threshold_percentile=case['thresholdPercentile'],
            frequency_threshold=case['frequencyThreshold'],
            age_of_acquisition=case['ageOfAcquisition'],
            provenance=case['provenance'],
        )
        _assert_close_or_eq(res, case['expected'], case['name'])

    ev = to_analysis_evidence(
        lexical_sophistication(
            ['अग्नि', 'unknown'],
            {'अग्नि': 100},
            provenance='matched-corpus',
        )
    )
    assert ev['kind'] == 'observed'
    assert ev['numerator'] == 1
    assert ev['denominator'] == 2
    assert ev['coverage'] == pytest.approx(0.5)

    with pytest.raises(TypeError):
        lexical_sophistication('not-a-list', {'a': 1})  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        lexical_sophistication(['a'], {})
    with pytest.raises(ValueError):
        lexical_sophistication(['a'], {'a': 0})
    with pytest.raises(ValueError):
        lexical_sophistication(['a'], {'a': 10}, threshold_percentile=0.5, frequency_threshold=5)
    with pytest.raises(ValueError):
        lexical_sophistication(['a'], {'a': 10}, threshold_percentile=1.0)
    with pytest.raises(ValueError):
        lexical_sophistication(['a'], {'a': 10}, provenance='   ')


def test_diction_profile_shared_vectors_and_validation():
    data = json.loads(
        Path(__file__).with_name('lexical-sophistication-and-diction.json').read_text()
    )
    for case in data['dictionCases']:
        res = diction_profile(case['tokens'], provenance=case['provenance'])
        _assert_close_or_eq(res, case['expected'], case['name'])

    ev = to_analysis_evidence(
        diction_profile(
            [{'token': 'अग्नि', 'stratum': 'tatsama'}, {'token': 'x'}],
            provenance='lexicon-v1',
        )
    )
    assert ev['kind'] == 'observed'
    assert ev['numerator'] == 1
    assert ev['denominator'] == 2
    assert ev['coverage'] == pytest.approx(0.5)

    with pytest.raises(TypeError):
        diction_profile('bad')  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        diction_profile([{'token': ''}])
    with pytest.raises(TypeError):
        diction_profile([{'token': 'a', 'ambiguous': 'yes'}])
    with pytest.raises(ValueError):
        diction_profile([{'token': 'a', 'stratum': '   '}])
    with pytest.raises(ValueError):
        diction_profile([], provenance='  ')
