import json
from pathlib import Path

from lipimala import (
    automated_readability_index,
    cluster_bootstrap,
    code_switch_rate,
    coleman_liau_index,
    flesch_kincaid_grade,
    flesch_reading_ease,
    gunning_fog_index,
    heaps_law_fit,
    intraclass_correlation,
    lexical_density,
    log_ratio,
    multiclass_classification_metrics,
    paired_permutation_test,
    probability_calibration,
    rouge_l,
    smog_index,
    voc_d,
    zipf_law_fit,
)
import pytest


def _load(name: str):
    return json.loads(Path(__file__).with_name(name).read_text(encoding='utf8'))


def _approx(actual, expected, tol=1e-12):
    if expected is None:
        assert actual is None
    else:
        assert abs(actual - expected) <= tol


def test_intraclass_correlation():
    for case in _load('intraclass-correlation.json'):
        r = intraclass_correlation(case['ratings'], case['form'])
        e = case['expected']
        assert r['kind'] == e['kind']
        assert r['reason'] == e['reason']
        assert r['targetCount'] == e['targetCount']
        assert r['raterCount'] == e['raterCount']
        for key in ('value', 'msb', 'msw', 'msj', 'mse'):
            _approx(r[key], e[key])
    with pytest.raises(ValueError):
        intraclass_correlation([[1, 2], [3, 4]], 'bad')
    with pytest.raises(ValueError):
        intraclass_correlation([[1, 2], [3]], 'icc2_1')
    with pytest.raises(ValueError):
        intraclass_correlation([[True, 1], [2, 3]], 'icc2_1')


def test_probability_calibration():
    for case in _load('probability-calibration.json'):
        r = probability_calibration(case['expected'], case['probabilities'], case['numBins'])
        e = case['result']
        assert r['kind'] == e['kind']
        assert r['reason'] == e['reason']
        assert r['evaluatedItems'] == e['evaluatedItems']
        for key in (
            'value',
            'ece',
            'mce',
            'brierScore',
            'meanProbability',
            'empiricalRate',
            'calibrationInTheLarge',
        ):
            _approx(r[key], e[key])
        assert len(r['bins']) == len(e['bins'])
        for rb, eb in zip(r['bins'], e['bins'], strict=True):
            assert rb['count'] == eb['count']
            _approx(rb['meanProbability'], eb['meanProbability'])
            _approx(rb['empiricalRate'], eb['empiricalRate'])
            _approx(rb['gap'], eb['gap'])
    with pytest.raises(ValueError):
        probability_calibration([True], [1.5])
    with pytest.raises(ValueError):
        probability_calibration([True], [0.5], 0)


def test_inference_resampling():
    data = _load('inference-resampling.json')
    for case in data['pairedPermutation']:
        r = paired_permutation_test(
            case['differences'],
            iterations=case['iterations'],
            seed=case['seed'],
            alternative=case['alternative'],
        )
        e = case['expected']
        assert r['kind'] == e['kind']
        assert r['extremeCount'] == e['extremeCount']
        _approx(r['value'], e['value'])
        _approx(r['observedSum'], e['observedSum'])
    for case in data['clusterBootstrap']:
        r = cluster_bootstrap(
            case['clusters'],
            iterations=case['iterations'],
            seed=case['seed'],
            confidence_level=case['confidenceLevel'],
        )
        e = case['expected']
        assert r['kind'] == e['kind']
        assert r['clusterCount'] == e['clusterCount']
        assert r['observationCount'] == e['observationCount']
        for key in ('value', 'lower', 'upper', 'standardError'):
            _approx(r[key], e[key])
    with pytest.raises(ValueError):
        paired_permutation_test([], alternative='bad')
    with pytest.raises(ValueError):
        cluster_bootstrap([[]])


def test_latin_readability():
    fn_map = {
        'flesch_kincaid_grade': flesch_kincaid_grade,
        'flesch_reading_ease': flesch_reading_ease,
        'gunning_fog_index': gunning_fog_index,
        'coleman_liau_index': coleman_liau_index,
        'automated_readability_index': automated_readability_index,
        'smog_index': smog_index,
    }
    for case in _load('latin-readability.json'):
        r = fn_map[case['fn']](*case['args'])
        e = case['expected']
        assert r['kind'] == e['kind']
        assert r['reason'] == e['reason']
        _approx(r['value'], e['value'])
    with pytest.raises(ValueError):
        gunning_fog_index(5, 1, 6)
    with pytest.raises(ValueError):
        flesch_kincaid_grade(-1, 1, 1)


def test_log_ratio():
    for case in _load('log-ratio.json'):
        r = log_ratio(
            case['countA'], case['totalA'], case['countB'], case['totalB'], case['smoothing']
        )
        e = case['expected']
        assert r['kind'] == e['kind']
        assert r['reason'] == e['reason']
        _approx(r['value'], e['value'])
    with pytest.raises(ValueError):
        log_ratio(5, 4, 1, 2)


def test_lexical_scaling():
    data = _load('lexical-scaling.json')
    for case in data['zipf']:
        r = zipf_law_fit(case['frequencies'])
        e = case['expected']
        assert r['kind'] == e['kind']
        for key in ('value', 'exponentS', 'constantC', 'rSquared', 'rmse'):
            _approx(r[key], e[key])
    for case in data['heaps']:
        r = heaps_law_fit(case['tokenCounts'], case['typeCounts'])
        e = case['expected']
        assert r['kind'] == e['kind']
        for key in ('value', 'beta', 'constantK', 'rSquared', 'rmse'):
            _approx(r[key], e[key])
    for case in data['vocD']:
        r = voc_d(
            case['tokens'],
            seed=case['seed'],
            trials=case['trials'],
            sample_sizes=case['sampleSizes'],
        )
        e = case['expected']
        assert r['kind'] == e['kind']
        assert r['reason'] == e['reason']
        _approx(r['value'], e['value'], tol=1e-9)
        _approx(r['sse'], e['sse'], tol=1e-11)
    with pytest.raises(ValueError):
        zipf_law_fit([0, 2])
    with pytest.raises(ValueError):
        heaps_law_fit([10, 20], [11, 15])
    with pytest.raises(ValueError):
        voc_d(['a', 'b'], seed=0)


def test_code_switching():
    for case in _load('code-switching.json'):
        r = code_switch_rate(case['tokens'])
        e = case['expected']
        assert r['kind'] == e['kind']
        assert r['languageSwitches'] == e['languageSwitches']
        assert r['scriptTransitions'] == e['scriptTransitions']
        _approx(r['value'], e['value'])
        _approx(r['scriptTransitionRate'], e['scriptTransitionRate'])
    with pytest.raises(ValueError):
        code_switch_rate([{'language': '', 'script': 'Deva'}])


def test_lexical_density():
    for case in _load('lexical-density.json'):
        r = lexical_density(case['lexicalCount'], case['totalCount'])
        e = case['expected']
        assert r['kind'] == e['kind']
        assert r['reason'] == e['reason']
        assert r['numerator'] == e['numerator']
        assert r['denominator'] == e['denominator']
        for key in ('value', 'proportion', 'percentage'):
            _approx(r[key], e[key])
    with pytest.raises(ValueError):
        lexical_density(5, 4)


def test_multiclass_classification():
    for case in _load('multiclass-classification.json'):
        r = multiclass_classification_metrics(case['expected'], case['predicted'], case['labels'])
        e = case['result']
        assert r['matrix'] == e['matrix']
        assert r['classCount'] == e['classCount']
        assert r['totalCount'] == e['totalCount']
        assert r['correctCount'] == e['correctCount']
        assert r['totalItems'] == e['totalItems']
        assert r['evaluatedItems'] == e['evaluatedItems']
        assert r['excludedItems'] == e['excludedItems']
        _approx(r['coverage'], e['coverage'])
        assert r['microF1']['kind'] == e['microF1Kind']
        _approx(r['microF1']['value'], e['microF1'])
        assert r['macroF1']['kind'] == e['macroF1Kind']
        _approx(r['macroF1']['value'], e['macroF1'])
    with pytest.raises(ValueError):
        multiclass_classification_metrics(['c'], ['a'], ['a', 'b'])


def test_rouge_l():
    for case in _load('rouge-l.json'):
        r = rouge_l(case['candidate'], case['reference'], beta=case['beta'])
        e = case['expected']
        assert r['kind'] == e['kind']
        assert r['reason'] == e['reason']
        assert r['lcsLength'] == e['lcsLength']
        for key in ('value', 'precision', 'recall', 'fBeta'):
            _approx(r[key], e[key])
    with pytest.raises(ValueError):
        rouge_l(['a'], ['a'], beta=0.0)
