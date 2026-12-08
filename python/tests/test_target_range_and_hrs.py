import json
from pathlib import Path

from lipimala import (
    aggregate_feature_utilities,
    hindi_hrs,
    hindi_hrs_from_counts,
    target_range_utility,
)
import pytest


def test_target_range_utility_shared_vectors():
    data = json.loads(Path(__file__).with_name('target-range-utility.json').read_text())
    for case in data['cases']:
        result = target_range_utility(
            case['input'],
            case['target'],
            case['tolerance'],
            case['provenance'],
        )
        assert result == case['expected'], case['name']

    agg = aggregate_feature_utilities(
        [
            {
                'kind': 'observed',
                'weight': 1.0,
                'value': target_range_utility(525, 500, 100, 'cal-v1')['value'],
            },
            {
                'kind': 'observed',
                'weight': 1.0,
                'value': target_range_utility(500, 500, 100, 'cal-v1')['value'],
            },
        ]
    )
    assert agg['kind'] == 'observed'
    assert agg['value'] == pytest.approx(0.875)


def test_target_range_utility_invalid_inputs():
    for args in (
        (float('nan'), 0, 1),
        (0, float('inf'), 1),
        (0, 0, -1),
        (True, 0, 1),
        (1, 0, 1, '   '),
        (1, 0, 1, 123),
    ):
        with pytest.raises(ValueError):
            target_range_utility(*args)


def test_hindi_hrs_shared_vectors():
    data = json.loads(Path(__file__).with_name('hindi-hrs.json').read_text())
    for case in data['textCases']:
        result = hindi_hrs(case['text'], case['language'])
        assert result == case['expected'], case['name']

    for case in data['countCases']:
        result = hindi_hrs_from_counts(*case['inputs'])
        assert result == case['expected'], case['name']


def test_hindi_hrs_nfd_and_validation_edges():
    nfc = hindi_hrs('केंद्र।', 'hindi')
    nfd = hindi_hrs('क\u0947\u0902द्र।', 'hindi')
    assert nfc['hrs']['value'] == nfd['hrs']['value']
    assert nfc['hgl']['value'] == nfd['hgl']['value']
    assert nfc['hci']['value'] == nfd['hci']['value']

    bad = '\ud800'
    assert hindi_hrs(bad)['kind'] == 'unavailable'

    with pytest.raises(ValueError):
        hindi_hrs('यह सरल वाक्य है।', 'klingon')
    with pytest.raises(ValueError):
        hindi_hrs_from_counts(1, 1, 1, 0, 1, 2)
    with pytest.raises(ValueError):
        hindi_hrs_from_counts(-1, 1, 1, 0, 0, 0)
