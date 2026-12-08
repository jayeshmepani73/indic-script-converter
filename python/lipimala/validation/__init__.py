"""Result semantics for quantitative and linguistic analysis."""

from .accuracy import (
    binary_classification_metrics,
    boundary_metrics,
    brier_score,
    exact_pattern_match,
    multiclass_classification_metrics,
    multiclass_confusion_metrics,
    probability_calibration,
)
from .aggregation import aggregate_feature_utilities
from .decision import candidate_decision
from .inference import cluster_bootstrap, paired_permutation_test
from .multiple_testing import adjust_p_values, exact_paired_sign_flip
from .normalization import (
    reference_min_max,
    reference_percentile_clip,
    reference_z_score,
    target_range_utility,
)
from .reliability import (
    bland_altman,
    cliffs_delta,
    cohen_kappa,
    fleiss_kappa,
    intraclass_correlation,
    kendall_exact_decimals,
    kendall_exact_integers,
    kendall_tau_b,
    krippendorff_alpha,
    paired_rank_biserial,
    spearman_exact_decimals,
    spearman_exact_integers,
    spearman_rho,
    weighted_cohen_kappa,
)
from .semantics import (
    build_analysis_evidence,
    buildAnalysisEvidence,
    not_applicable,
    observed,
    to_analysis_evidence,
    toAnalysisEvidence,
    unavailable,
    uncertain,
)

__all__ = [
    'adjust_p_values',
    'aggregate_feature_utilities',
    'binary_classification_metrics',
    'bland_altman',
    'boundary_metrics',
    'brier_score',
    'buildAnalysisEvidence',
    'build_analysis_evidence',
    'candidate_decision',
    'cliffs_delta',
    'cluster_bootstrap',
    'cohen_kappa',
    'exact_paired_sign_flip',
    'exact_pattern_match',
    'fleiss_kappa',
    'intraclass_correlation',
    'kendall_exact_decimals',
    'kendall_exact_integers',
    'kendall_tau_b',
    'krippendorff_alpha',
    'multiclass_classification_metrics',
    'multiclass_confusion_metrics',
    'not_applicable',
    'observed',
    'paired_permutation_test',
    'paired_rank_biserial',
    'probability_calibration',
    'reference_min_max',
    'reference_percentile_clip',
    'reference_z_score',
    'spearman_exact_decimals',
    'spearman_exact_integers',
    'spearman_rho',
    'target_range_utility',
    'toAnalysisEvidence',
    'to_analysis_evidence',
    'unavailable',
    'uncertain',
    'weighted_cohen_kappa',
]
