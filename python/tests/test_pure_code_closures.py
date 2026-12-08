import json
from pathlib import Path

from lipimala import (
    IastToDevanagariOptions,
    TransliterationResult,
    chrf,
    cooccurrence_local_move,
    cooccurrence_louvain,
    cooccurrence_louvain_null_comparison,
    cooccurrence_modularity,
    corpus_bleu,
    evaluate_boundary_arrangements,
    evaluate_constraint_matrix,
    hindi_hrs,
    indic_readability,
    jensen_shannon_divergence_from_probabilities,
    ngram_statistics,
    probability_calibration,
    rouge_l,
    rouge_l_best_reference,
    rouge_l_jackknife,
    rouge_l_pooled_recall,
    self_bleu,
    to_analysis_evidence,
    to_devanagari,
    to_gujarati,
    to_hunterian_from_gujarati_result,
    to_plain_english,
    to_plain_english_from_devanagari_result,
    validate_scalar_span_partition,
)
import pytest


def _assert_close_or_eq(actual, expected, label=''):
    if isinstance(expected, dict):
        assert isinstance(actual, dict), label
        assert set(actual.keys()) == set(expected.keys()), label
        for k, v in expected.items():
            _assert_close_or_eq(actual[k], v, f'{label}.{k}')
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected), label
        for idx, v in enumerate(expected):
            _assert_close_or_eq(actual[idx], v, f'{label}[{idx}]')
    elif isinstance(expected, float):
        assert isinstance(actual, (int, float)) and not isinstance(actual, bool), label
        assert actual == pytest.approx(expected, abs=1e-12, rel=1e-12), label
    else:
        assert actual == expected, label


def test_pure_code_closures_shared_fixture():
    data = json.loads(Path(__file__).with_name('pure-code-closures.json').read_text())

    rl = data['rougeLVariants']
    _assert_close_or_eq(
        rouge_l_best_reference(rl['candidate'], rl['references'], rl['beta']),
        rl['best'],
        'rougeL.best',
    )
    _assert_close_or_eq(
        rouge_l_pooled_recall(rl['candidate'], rl['references'], rl['beta']),
        rl['pooled'],
        'rougeL.pooled',
    )
    _assert_close_or_eq(
        rouge_l_jackknife(rl['candidate'], rl['references'], rl['beta']),
        rl['jackknife'],
        'rougeL.jackknife',
    )
    _assert_close_or_eq(
        rouge_l_jackknife(['a', 'b'], [['a', 'b']], 1.0),
        rl['singleRefUnavailable'],
        'rougeL.singleRefUnavailable',
    )
    _assert_close_or_eq(
        rouge_l_best_reference(['a', 'b'], [], 1.0),
        rl['emptyRefs'],
        'rougeL.emptyRefs',
    )

    sm = data['smoothing']
    _assert_close_or_eq(
        corpus_bleu(
            [['a', 'b', 'c']], [[['a', 'd', 'c']]], 3, smoothing='floor', smoothing_epsilon=0.1
        ),
        sm['bleuFloor'],
        'smoothing.bleuFloor',
    )
    _assert_close_or_eq(
        corpus_bleu([['a', 'b', 'c']], [[['a', 'd', 'c']]], 3, smoothing='add-one'),
        sm['bleuAddOne'],
        'smoothing.bleuAddOne',
    )
    _assert_close_or_eq(
        corpus_bleu([['a', 'b', 'c']], [[['a', 'd', 'c']]], 3, smoothing='exponential'),
        sm['bleuExponential'],
        'smoothing.bleuExponential',
    )
    _assert_close_or_eq(
        self_bleu([['a', 'b', 'c'], ['a', 'd', 'c']], 3, smoothing='floor', smoothing_epsilon=0.2),
        sm['selfBleuFloor'],
        'smoothing.selfBleuFloor',
    )
    _assert_close_or_eq(
        chrf(['a', 'b', 'c'], ['a', 'd', 'c'], 3, 2.0, smoothing='floor', smoothing_epsilon=0.1),
        sm['chrfFloor'],
        'smoothing.chrfFloor',
    )
    _assert_close_or_eq(
        chrf(['a', 'b', 'c'], ['a', 'd', 'c'], 3, 2.0, smoothing='add-one'),
        sm['chrfAddOne'],
        'smoothing.chrfAddOne',
    )
    _assert_close_or_eq(
        chrf(['a', 'b', 'c'], ['a', 'd', 'c'], 3, 2.0, smoothing='laplace'),
        sm['chrfLaplace'],
        'smoothing.chrfLaplace',
    )

    jsd = data['jsdProbabilities']
    _assert_close_or_eq(
        jensen_shannon_divergence_from_probabilities([0.25, 0.75], [0.25, 0.75]),
        jsd['identical'],
        'jsd.identical',
    )
    _assert_close_or_eq(
        jensen_shannon_divergence_from_probabilities([1.0, 0.0], [0.0, 1.0]),
        jsd['disjoint'],
        'jsd.disjoint',
    )
    _assert_close_or_eq(
        jensen_shannon_divergence_from_probabilities([0.7, 0.2, 0.1], [0.1, 0.4, 0.5]),
        jsd['asymmetric'],
        'jsd.asymmetric',
    )
    _assert_close_or_eq(
        jensen_shannon_divergence_from_probabilities([], []),
        jsd['empty'],
        'jsd.empty',
    )

    lv = data['louvainResolutionAndNull']
    units = lv['units']
    _assert_close_or_eq(
        cooccurrence_modularity(units, 1, [0, 0, 1, 1], resolution=0.5),
        lv['modLowRes'],
        'louvain.modLowRes',
    )
    _assert_close_or_eq(
        cooccurrence_modularity(units, 1, [0, 0, 1, 1], resolution=1.5),
        lv['modHighRes'],
        'louvain.modHighRes',
    )
    _assert_close_or_eq(
        cooccurrence_local_move(units, 1, 5, resolution=1.5),
        lv['localMoveHighRes'],
        'louvain.localMoveHighRes',
    )
    _assert_close_or_eq(
        cooccurrence_louvain(units, 1, 5, 3, resolution=1.5),
        lv['louvainHighRes'],
        'louvain.louvainHighRes',
    )
    _assert_close_or_eq(
        cooccurrence_louvain_null_comparison(
            units,
            1,
            5,
            3,
            resolution=1.0,
            null_iterations=15,
            seed=7,
            null_model='configuration-model',
        ),
        lv['nullConfigModel'],
        'louvain.nullConfigModel',
    )
    _assert_close_or_eq(
        cooccurrence_louvain_null_comparison(
            units,
            1,
            5,
            3,
            resolution=1.0,
            null_iterations=15,
            seed=7,
            null_model='sequence-permutation',
        ),
        lv['nullSeqPerm'],
        'louvain.nullSeqPerm',
    )
    _assert_close_or_eq(
        cooccurrence_louvain_null_comparison(
            ['a'], 1, 5, 3, resolution=1.0, null_iterations=5, seed=1
        ),
        lv['nullUnavailable'],
        'louvain.nullUnavailable',
    )

    ca = data['constraintsArrangements']
    _assert_close_or_eq(
        evaluate_boundary_arrangements(
            ['a', 'b', 'c', 'd'],
            min_segment_length=1,
            max_segment_length=2,
            required_boundaries=[2],
            forbidden_boundaries=[1],
            include_arrangements=True,
        ),
        ca['enumBoundary'],
        'constraints.enumBoundary',
    )
    _assert_close_or_eq(
        evaluate_boundary_arrangements(
            ['k', 'a', 'm', 'a'],
            allowed_segments=[['k', 'a'], ['m', 'a'], ['k', 'a', 'm', 'a']],
            include_arrangements=True,
        ),
        ca['allowedSegments'],
        'constraints.allowedSegments',
    )
    _assert_close_or_eq(
        evaluate_boundary_arrangements(
            ['a', 'b', 'c'],
            required_boundaries=[1],
            forbidden_boundaries=[1],
            include_arrangements=True,
        ),
        ca['infeasible'],
        'constraints.infeasible',
    )
    _assert_close_or_eq(
        evaluate_boundary_arrangements([]),
        ca['empty'],
        'constraints.empty',
    )
    _assert_close_or_eq(
        evaluate_constraint_matrix([[True, True], [True, False], [False, True], [True, True]]),
        ca['matrix'],
        'constraints.matrix',
    )
    _assert_close_or_eq(
        evaluate_constraint_matrix([]),
        ca['matrixEmpty'],
        'constraints.matrixEmpty',
    )


def test_transliteration_result_scalar_spans_and_evidence_adaptation():
    envelopes = [
        to_devanagari('Kṛṣṇa ā́tman ḷa'),
        to_devanagari('Kṛṣṇa', IastToDevanagariOptions(embed_exact_source_metadata=True)),
        to_gujarati('Kṛṣṇa namaste'),
        to_plain_english('Kṛṣṇa namaste'),
        to_plain_english_from_devanagari_result('कमल खिलता है'),
        to_hunterian_from_gujarati_result('નમસ્તે દુનિયા'),
        to_devanagari(''),
    ]
    for env in envelopes:
        assert env.scalarSpans is not None
        part = validate_scalar_span_partition(env.original, env.rendered, env.scalarSpans)
        assert part['valid'] is True
        rt = TransliterationResult.from_json(env.to_json())
        assert rt.scalarSpans == env.scalarSpans

    assert len(envelopes[0].scalarSpans) == 5
    assert len(envelopes[1].scalarSpans) == 2
    assert envelopes[1].scalarSpans[1][0] == envelopes[1].scalarSpans[1][1]
    assert envelopes[6].scalarSpans == []

    ng = to_analysis_evidence(ngram_statistics(['a', 'b', 'a'], 1), profile='test')
    assert ng['kind'] == 'observed' and ng['numerator'] == 2 and ng['denominator'] == 3

    cal = to_analysis_evidence(probability_calibration([True, False], [0.9, 0.1], num_bins=2))
    assert cal['kind'] == 'observed' and cal['value'] == pytest.approx(0.1)

    lv_ev = to_analysis_evidence(cooccurrence_louvain(['a', 'b', 'a', 'b'], 1, 5, 3))
    assert lv_ev['kind'] == 'observed'

    hrs_ev = to_analysis_evidence(hindi_hrs('यह सरल वाक्य है।', 'hindi'))
    assert hrs_ev['kind'] == 'observed' and hrs_ev['profile'] == 'hindi'

    ir_ev = to_analysis_evidence(indic_readability('यह सरल वाक्य है।', 'hindi'))
    assert ir_ev['kind'] == 'observed' and ir_ev['profile'] == 'hi'

    rl_ev = to_analysis_evidence(rouge_l(['a', 'b'], ['a', 'c']))
    assert rl_ev['kind'] == 'observed' and rl_ev['value'] == pytest.approx(0.5)


def test_pure_code_closures_validation_edges():
    with pytest.raises(ValueError):
        corpus_bleu([['a']], [[['a']]], 1, smoothing='bad')
    with pytest.raises(ValueError):
        chrf(['a'], ['a'], 1, 2.0, smoothing='exponential')
    with pytest.raises(ValueError):
        jensen_shannon_divergence_from_probabilities([0.4, 0.4], [0.5, 0.5])
    with pytest.raises(ValueError):
        cooccurrence_louvain(['a', 'b'], 1, 5, 3, resolution=0.0)
    with pytest.raises(ValueError):
        cooccurrence_louvain_null_comparison(['a', 'b'], 1, 5, 3, null_model='bad')
    with pytest.raises(ValueError):
        evaluate_boundary_arrangements(['a', 'b'], required_boundaries=[2])
    with pytest.raises(ValueError):
        evaluate_constraint_matrix([[True], [True, False]])
