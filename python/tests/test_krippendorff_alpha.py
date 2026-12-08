import json
from pathlib import Path

from lipimala import krippendorff_alpha
import pytest


def test_shared_cases():
    cases = json.loads(
        Path(__file__).with_name('krippendorff-alpha.json').read_text(encoding='utf8')
    )
    for case in cases:
        result = krippendorff_alpha(case['ratings'], case['metric'])
        expected = case['expected']
        assert result['kind'] == expected['kind']
        assert result['reason'] == expected['reason']
        for key in ('unitCount', 'evaluableUnitCount', 'excludedUnitCount', 'pairableRatingCount'):
            assert result[key] == expected[key]
        for key in ('value', 'observedDisagreement', 'expectedDisagreement', 'rawAgreement'):
            if expected[key] is None:
                assert result[key] is None
            else:
                assert result[key] == pytest.approx(expected[key], abs=1e-12)
    with pytest.raises(ValueError):
        krippendorff_alpha([['a', 'b']], 'unknown')
    with pytest.raises(ValueError):
        krippendorff_alpha([[1, 2]], 'nominal')
    with pytest.raises(ValueError):
        krippendorff_alpha([['a', 'b']], 'interval')
    with pytest.raises(ValueError):
        krippendorff_alpha([[-1, 2]], 'ratio')
    with pytest.raises(ValueError):
        krippendorff_alpha([[10**400, 1]], 'interval')
