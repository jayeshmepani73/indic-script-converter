"""Metrics operating on explicitly supplied units."""

from .code_switching import code_switch_rate
from .constraints import constraint_information, constraint_satisfaction
from .cooccurrence import (
    cooccurrence_aggregate,
    cooccurrence_clustering,
    cooccurrence_degrees,
    cooccurrence_graph,
    cooccurrence_local_move,
    cooccurrence_louvain,
    cooccurrence_modularity,
    cooccurrence_pmi,
)
from .cosine import (
    adjacent_cohesion,
    burrows_delta,
    comparator_novelty,
    cosine_similarity,
    weighted_mean_vector,
)
from .dispersion import length_dispersion
from .g2 import likelihood_ratio_g2, log_ratio
from .hdd import hd_d
from .herdan import herdan_c
from .honore import honore_r
from .jaccard import jaccard_similarity
from .maas import maas_a_squared
from .mtld import mtld
from .ndcg import ndcg_at_k
from .ngrams import (
    chrf,
    corpus_bleu,
    ngram_novelty,
    ngram_statistics,
    rouge_l,
    rouge_n,
    rouge_n_best_reference,
    rouge_n_jackknife_recall,
    rouge_n_pooled_recall,
    rouge_n_scores,
    self_bleu,
)
from .pmi import (
    conditional_entropy,
    jensen_shannon_divergence,
    mutual_information,
    pointwise_mutual_information,
    smoothed_distribution,
    surprisal_perplexity,
    transition_entropy,
    transition_entropy_from_states,
)
from .ranking import precision_at_k
from .readability import (
    automated_readability_index,
    coleman_liau_index,
    flesch_kincaid_grade,
    flesch_reading_ease,
    gunning_fog_index,
    hindi_hrs,
    hindi_hrs_from_counts,
    hindi_readability_from_counts,
    indic_readability,
    matra_complexity_index,
    smog_index,
)
from .scaling import (
    compression_ratio,
    diction_profile,
    heaps_law_fit,
    lexical_density,
    lexical_sophistication,
    voc_d,
    zipf_law_fit,
)

__all__ = [
    'adjacent_cohesion',
    'automated_readability_index',
    'burrows_delta',
    'chrf',
    'code_switch_rate',
    'coleman_liau_index',
    'comparator_novelty',
    'compression_ratio',
    'conditional_entropy',
    'constraint_information',
    'constraint_satisfaction',
    'cooccurrence_aggregate',
    'cooccurrence_clustering',
    'cooccurrence_degrees',
    'cooccurrence_graph',
    'cooccurrence_local_move',
    'cooccurrence_louvain',
    'cooccurrence_modularity',
    'cooccurrence_pmi',
    'corpus_bleu',
    'cosine_similarity',
    'diction_profile',
    'flesch_kincaid_grade',
    'flesch_reading_ease',
    'gunning_fog_index',
    'hd_d',
    'heaps_law_fit',
    'herdan_c',
    'hindi_hrs',
    'hindi_hrs_from_counts',
    'hindi_readability_from_counts',
    'honore_r',
    'indic_readability',
    'jaccard_similarity',
    'jensen_shannon_divergence',
    'length_dispersion',
    'lexical_density',
    'lexical_sophistication',
    'likelihood_ratio_g2',
    'log_ratio',
    'maas_a_squared',
    'matra_complexity_index',
    'mtld',
    'mutual_information',
    'ndcg_at_k',
    'ngram_novelty',
    'ngram_statistics',
    'pointwise_mutual_information',
    'precision_at_k',
    'rouge_l',
    'rouge_n',
    'rouge_n_best_reference',
    'rouge_n_jackknife_recall',
    'rouge_n_pooled_recall',
    'rouge_n_scores',
    'self_bleu',
    'smog_index',
    'smoothed_distribution',
    'surprisal_perplexity',
    'transition_entropy',
    'transition_entropy_from_states',
    'voc_d',
    'weighted_mean_vector',
    'zipf_law_fit',
]
