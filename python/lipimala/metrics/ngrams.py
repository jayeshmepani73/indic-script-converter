"""N-gram statistics over explicitly supplied string units."""


def ngram_statistics(units: list[str], n: int) -> dict:
    """Calculate distinct-n and repeat rate for overlapping n-grams."""
    if not isinstance(units, list) or any(not isinstance(unit, str) for unit in units):
        raise TypeError('Expected a list of strings')
    if type(n) is not int or n <= 0 or n > 9007199254740991:
        raise ValueError('n must be a positive safe integer')
    total = max(0, len(units) - n + 1)
    unique = len({tuple(units[i : i + n]) for i in range(total)})
    return {
        'n': n,
        'unit': 'caller-supplied string',
        'total': total,
        'unique': unique,
        'kind': 'observed' if total else 'unavailable',
        'reason': None if total else 'No n-grams available',
        'distinctN': unique / total if total else None,
        'repeatRate': 1 - unique / total if total else None,
    }


def ngram_novelty(generated: list[str], reference: list[str], n: int) -> dict:
    """Compare overlapping generated n-grams with an explicit reference."""
    if (
        not isinstance(generated, list)
        or not isinstance(reference, list)
        or any(not isinstance(unit, str) for unit in generated + reference)
    ):
        raise TypeError('Expected two lists of strings')
    if type(n) is not int or n <= 0 or n > 9007199254740991:
        raise ValueError('n must be a positive safe integer')
    total = max(0, len(generated) - n + 1)
    reference_total = max(0, len(reference) - n + 1)
    reason = (
        'No generated n-grams available'
        if not total
        else 'No reference n-grams available'
        if not reference_total
        else None
    )
    novel_count = None
    if reason is None:
        reference_ngrams = {tuple(reference[i : i + n]) for i in range(reference_total)}
        novel_count = sum(tuple(generated[i : i + n]) not in reference_ngrams for i in range(total))
    return {
        'n': n,
        'unit': 'caller-supplied string',
        'kind': 'observed' if reason is None else 'unavailable',
        'reason': reason,
        'numerator': novel_count,
        'denominator': total,
        'referenceNgramCount': reference_total,
        'value': novel_count / total if novel_count is not None else None,
    }


def rouge_n(candidate: list[str], reference: list[str], n: int) -> dict:
    """Single-reference clipped n-gram recall over supplied units."""
    if (
        not isinstance(candidate, list)
        or not isinstance(reference, list)
        or any(not isinstance(x, str) for x in candidate + reference)
    ):
        raise TypeError('Expected two lists of strings')
    if type(n) is not int or n <= 0 or n > 9007199254740991:
        raise ValueError('n must be a positive safe integer')
    from collections import Counter

    candidate_count = max(0, len(candidate) - n + 1)
    reference_count = max(0, len(reference) - n + 1)
    c = Counter(tuple(candidate[i : i + n]) for i in range(candidate_count))
    ref = Counter(tuple(reference[i : i + n]) for i in range(reference_count))
    overlap = sum(min(count, c[gram]) for gram, count in ref.items())
    reason = None if reference_count else 'No reference n-grams available'
    return {
        'kind': 'observed' if reference_count else 'unavailable',
        'value': overlap / reference_count if reference_count else None,
        'reason': reason,
        'n': n,
        'unit': 'caller-supplied string',
        'numerator': overlap,
        'denominator': reference_count,
        'candidateNgramCount': candidate_count,
    }


def rouge_n_scores(candidate: list[str], reference: list[str], n: int) -> dict:
    """Single-reference clipped n-gram precision, recall and F1."""
    recall = rouge_n(candidate, reference, n)
    overlap = recall['numerator']
    candidate_count = recall['candidateNgramCount']
    reference_count = recall['denominator']

    def measure(numerator: int, denominator: int, reason: str) -> dict:
        return {
            'kind': 'observed' if denominator else 'unavailable',
            'value': numerator / denominator if denominator else None,
            'reason': None if denominator else reason,
            'numerator': numerator,
            'denominator': denominator,
        }

    precision = measure(overlap, candidate_count, 'No candidate n-grams available')
    f1_denominator = candidate_count + reference_count
    f1 = measure(2 * overlap, f1_denominator, 'No n-grams available')
    if not candidate_count or not reference_count:
        f1.update(kind='unavailable', value=None, reason='Precision or recall is unavailable')
    return {
        'n': n,
        'unit': 'caller-supplied string',
        'overlapCount': overlap,
        'candidateNgramCount': candidate_count,
        'referenceNgramCount': reference_count,
        'precision': precision,
        'recall': measure(overlap, reference_count, 'No reference n-grams available'),
        'f1': f1,
    }


def rouge_n_best_reference(candidate: list[str], references: list[list[str]], n: int) -> dict:
    """Best pairwise ROUGE-N recall; require every reference to be evaluable."""
    rouge_n(candidate, [], n)  # Validate even for an empty reference list.
    if not isinstance(references, list):
        raise TypeError('Expected a list of reference lists')
    scores = [rouge_n(candidate, reference, n) for reference in references]
    evaluated = sum(score['kind'] == 'observed' for score in scores)
    reason = (
        'No references supplied'
        if not scores
        else 'Reference n-grams unavailable'
        if evaluated < len(scores)
        else None
    )
    value = max(score['value'] for score in scores) if reason is None else None
    indices = (
        [i for i, score in enumerate(scores) if score['value'] == value] if reason is None else None
    )
    return {
        'kind': 'observed' if reason is None else 'unavailable',
        'value': value,
        'reason': reason,
        'n': n,
        'unit': 'caller-supplied string',
        'policy': 'maximum-pairwise-recall',
        'referenceCount': len(scores),
        'evaluatedReferenceCount': evaluated,
        'bestReferenceIndices': indices,
        'pairwise': scores,
    }


def rouge_n_pooled_recall(candidate: list[str], references: list[list[str]], n: int) -> dict:
    """Pooled-reference ROUGE-N recall over fully evaluable references."""
    base = rouge_n_best_reference(candidate, references, n)
    scores = base['pairwise']
    numerator = sum(score['numerator'] for score in scores)
    denominator = sum(score['denominator'] for score in scores)
    return {
        'kind': base['kind'],
        'value': numerator / denominator if base['kind'] == 'observed' else None,
        'reason': base['reason'],
        'n': n,
        'unit': 'caller-supplied string',
        'policy': 'pooled-reference-recall',
        'numerator': numerator,
        'denominator': denominator,
        'referenceCount': base['referenceCount'],
        'evaluatedReferenceCount': base['evaluatedReferenceCount'],
        'pairwise': scores,
    }


def rouge_n_jackknife_recall(candidate: list[str], references: list[list[str]], n: int) -> dict:
    """Mean of leave-one-reference-out best pairwise ROUGE-N recalls."""
    base = rouge_n_best_reference(candidate, references, n)
    scores = base['pairwise']
    reason = base['reason']
    if reason is None and len(scores) < 2:
        reason = 'At least two references required'
    leave_one_out = None
    value = None
    if reason is None:
        first = second = -1.0
        best_index = -1
        for i, score in enumerate(scores):
            x = score['value']
            if x >= first:
                second, first, best_index = first, x, i
            elif x > second:
                second = x
        leave_one_out = [second if i == best_index else first for i in range(len(scores))]
        total = 0.0
        for x in leave_one_out:
            total += x
        value = total / len(scores)
    return {
        'kind': 'observed' if reason is None else 'unavailable',
        'value': value,
        'reason': reason,
        'n': n,
        'unit': 'caller-supplied string',
        'policy': 'jackknife-mean-best-pairwise-recall',
        'referenceCount': base['referenceCount'],
        'evaluatedReferenceCount': base['evaluatedReferenceCount'],
        'leaveOneOutScores': leave_one_out,
        'pairwise': scores,
    }


def corpus_bleu(
    candidates: list[list[str]],
    references: list[list[list[str]]],
    max_order: int = 4,
    smoothing: str = 'none',
    smoothing_epsilon: float = 0.1,
) -> dict:
    """Corpus BLEU with closest-length multiple references and configurable smoothing.

    Units and segmentation are supplied by the caller; no normalization is applied.
    """
    from collections import Counter
    import math

    if type(max_order) is not int or max_order <= 0 or max_order > 9007199254740991:
        raise ValueError('max_order must be a positive safe integer')
    if not isinstance(smoothing, str) or smoothing not in (
        'none',
        'floor',
        'add-one',
        'exponential',
    ):
        raise ValueError("smoothing must be one of 'none', 'floor', 'add-one', 'exponential'")
    if isinstance(smoothing_epsilon, bool) or not isinstance(smoothing_epsilon, (int, float)):
        raise ValueError('smoothing_epsilon must be a finite number in (0, 1]')
    try:
        eps_f = float(smoothing_epsilon)
    except OverflowError as exc:
        raise ValueError('smoothing_epsilon must be a finite number in (0, 1]') from exc
    if not math.isfinite(eps_f) or eps_f <= 0.0 or eps_f > 1.0:
        raise ValueError('smoothing_epsilon must be a finite number in (0, 1]')
    if (
        not isinstance(candidates, list)
        or not isinstance(references, list)
        or len(candidates) != len(references)
    ):
        raise ValueError('Candidates and references must be equally sized lists')
    for candidate, refs in zip(candidates, references, strict=True):
        if not isinstance(candidate, list) or any(not isinstance(x, str) for x in candidate):
            raise TypeError('Expected candidate lists of strings')
        if not isinstance(refs, list) or not refs:
            raise ValueError('Each candidate requires at least one reference')
        if any(
            not isinstance(ref, list) or any(not isinstance(x, str) for x in ref) for ref in refs
        ):
            raise TypeError('Expected reference lists of strings')
    c = sum(map(len, candidates))
    r = sum(
        min((len(ref) for ref in refs), key=lambda x: (abs(x - len(candidate)), x))
        for candidate, refs in zip(candidates, references, strict=True)
    )
    base: dict = {
        'maxOrder': max_order,
        'candidateLength': c,
        'referenceLength': r,
        'unit': 'caller-supplied string',
        'smoothing': smoothing,
    }
    if smoothing == 'floor':
        base['smoothingEpsilon'] = eps_f
    # If the maximum order has no candidate n-grams, no score can be computed;
    # avoid allocating a potentially enormous caller-requested array.
    if not c or max_order > max((len(x) for x in candidates), default=0):
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'No candidate n-grams for at least one order',
            'orders': None,
            'brevityPenalty': None,
        }
    orders = []
    invcnt = 1
    zero_precision = False
    for n in range(1, max_order + 1):
        numerator = denominator = 0
        for candidate, refs in zip(candidates, references, strict=True):

            def counts(units, order):
                return Counter(
                    tuple(units[i : i + order]) for i in range(max(0, len(units) - order + 1))
                )

            cand = counts(candidate, n)
            maxima = Counter()
            for ref in refs:
                maxima |= counts(ref, n)
            numerator += sum(min(count, maxima[gram]) for gram, count in cand.items())
            denominator += max(0, len(candidate) - n + 1)
        if smoothing == 'none':
            precision = numerator / denominator
            if numerator == 0:
                zero_precision = True
        elif smoothing == 'floor':
            precision = (eps_f / denominator) if numerator == 0 else (numerator / denominator)
        elif smoothing == 'add-one':
            if n >= 2:
                precision = (numerator + 1) / (denominator + 1)
            else:
                precision = numerator / denominator
                if numerator == 0:
                    zero_precision = True
        else:  # exponential
            if numerator == 0:
                invcnt *= 2
                precision = 1.0 / (invcnt * denominator)
            else:
                precision = numerator / denominator
        orders.append(
            {
                'n': n,
                'numerator': numerator,
                'denominator': denominator,
                'precision': precision,
            }
        )
    bp = math.exp(min(0.0, 1.0 - r / c))
    value = (
        0.0
        if zero_precision
        else bp * math.exp(sum(math.log(x['precision']) for x in orders) / max_order)
    )
    return {
        **base,
        'kind': 'observed',
        'value': value,
        'reason': None,
        'orders': orders,
        'brevityPenalty': bp,
    }


def chrf(
    candidate: list[str],
    reference: list[str],
    max_order: int = 6,
    beta: float = 2.0,
    smoothing: str = 'none',
    smoothing_epsilon: float = 0.1,
) -> dict:
    """Single-reference chrF over caller-supplied character units with optional smoothing."""
    import math

    if type(max_order) is not int or max_order <= 0 or max_order > 9007199254740991:
        raise ValueError('max_order must be a positive safe integer')
    if isinstance(beta, bool) or not isinstance(beta, (int, float)):
        raise ValueError('beta must be a positive finite number')
    try:
        beta = float(beta)
    except OverflowError as exc:
        raise ValueError('beta must be a positive finite number') from exc
    if not math.isfinite(beta) or beta <= 0:
        raise ValueError('beta must be a positive finite number')
    if not isinstance(smoothing, str) or smoothing not in ('none', 'floor', 'add-one', 'laplace'):
        raise ValueError("smoothing must be one of 'none', 'floor', 'add-one', 'laplace'")
    if isinstance(smoothing_epsilon, bool) or not isinstance(smoothing_epsilon, (int, float)):
        raise ValueError('smoothing_epsilon must be a finite number in (0, 1]')
    try:
        eps_f = float(smoothing_epsilon)
    except OverflowError as exc:
        raise ValueError('smoothing_epsilon must be a finite number in (0, 1]') from exc
    if not math.isfinite(eps_f) or eps_f <= 0.0 or eps_f > 1.0:
        raise ValueError('smoothing_epsilon must be a finite number in (0, 1]')
    rouge_n(candidate, reference, 1)  # Validate both supplied unit lists.
    base: dict = {
        'maxOrder': max_order,
        'beta': beta,
        'unit': 'caller-supplied character unit',
        'whitespace': 'as supplied',
        'smoothing': smoothing,
    }
    if smoothing == 'floor':
        base['smoothingEpsilon'] = eps_f
    if max_order > min(len(candidate), len(reference)):
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'An n-gram order is unavailable',
            'orders': None,
            'meanPrecision': None,
            'meanRecall': None,
        }
    orders = []
    for n in range(1, max_order + 1):
        score = rouge_n(candidate, reference, n)
        overlap = score['numerator']
        ct = score['candidateNgramCount']
        rt = score['denominator']
        if smoothing == 'floor' and overlap == 0:
            precision = eps_f / ct
            recall = eps_f / rt
        elif (smoothing == 'add-one' and n >= 2) or smoothing == 'laplace':
            precision = (overlap + 1) / (ct + 1)
            recall = (overlap + 1) / (rt + 1)
        else:
            precision = overlap / ct
            recall = overlap / rt
        orders.append(
            {
                'n': n,
                'overlap': overlap,
                'candidateCount': ct,
                'referenceCount': rt,
                'precision': precision,
                'recall': recall,
            }
        )
    p = sum(item['precision'] for item in orders) / max_order
    r = sum(item['recall'] for item in orders) / max_order
    inv = 1 / beta if beta > 1 else beta
    square = inv * inv
    weight = 1 / (1 + square) if beta > 1 else square / (1 + square)
    value = p * r / (weight * p + (1 - weight) * r) if p and r else 0.0
    return {
        **base,
        'kind': 'observed',
        'value': value,
        'reason': None,
        'orders': orders,
        'meanPrecision': p,
        'meanRecall': r,
    }


def self_bleu(
    segments: list[list[str]],
    max_order: int = 4,
    smoothing: str = 'none',
    smoothing_epsilon: float = 0.1,
) -> dict:
    """Mean leave-one-out segment BLEU over supplied token sequences."""
    corpus_bleu([], [], max_order, smoothing=smoothing, smoothing_epsilon=smoothing_epsilon)
    if not isinstance(segments, list):
        raise TypeError('Expected a list of token lists')
    for segment in segments:
        if not isinstance(segment, list) or any(not isinstance(x, str) for x in segment):
            raise TypeError('Expected a list of token lists')
    base: dict = {
        'maxOrder': max_order,
        'unit': 'caller-supplied string',
        'smoothing': smoothing,
        'segmentCount': len(segments),
        'referencePolicy': 'leave-one-out',
    }
    if smoothing == 'floor':
        base['smoothingEpsilon'] = float(smoothing_epsilon)
    if len(segments) < 2:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'At least two segments required',
            'scores': [],
            'evaluatedCount': 0,
        }
    scores = [
        corpus_bleu(
            [segment],
            [segments[:i] + segments[i + 1 :]],
            max_order,
            smoothing=smoothing,
            smoothing_epsilon=smoothing_epsilon,
        )
        for i, segment in enumerate(segments)
    ]
    evaluated = sum(x['kind'] == 'observed' for x in scores)
    value = sum(x['value'] for x in scores) / len(scores) if evaluated == len(scores) else None
    return {
        **base,
        'kind': 'observed' if value is not None else 'unavailable',
        'value': value,
        'reason': None if value is not None else 'At least one segment score is unavailable',
        'scores': scores,
        'evaluatedCount': evaluated,
    }


def _f_beta_from_pr(precision: float, recall: float, beta_f: float) -> float:
    if precision <= 0.0 or recall <= 0.0:
        return 0.0
    inv = 1.0 / beta_f if beta_f > 1.0 else beta_f
    square = inv * inv
    weight = 1.0 / (1.0 + square) if beta_f > 1.0 else square / (1.0 + square)
    return precision * recall / (weight * precision + (1.0 - weight) * recall)


def rouge_l(candidate: list[str], reference: list[str], beta: float = 1.0) -> dict:
    """Single-reference LCS-based ROUGE-L precision, recall, and F-beta (Lin 2004)."""
    import math

    if (
        not isinstance(candidate, list)
        or not isinstance(reference, list)
        or any(not isinstance(x, str) for x in candidate + reference)
    ):
        raise TypeError('Expected two lists of strings')
    if isinstance(beta, bool) or not isinstance(beta, (int, float)):
        raise ValueError('beta must be a positive finite number')
    try:
        beta_f = float(beta)
    except OverflowError as exc:
        raise ValueError('beta must be a positive finite number') from exc
    if not math.isfinite(beta_f) or beta_f <= 0.0:
        raise ValueError('beta must be a positive finite number')
    c = len(candidate)
    r = len(reference)
    base = {
        'beta': beta_f,
        'candidateLength': c,
        'referenceLength': r,
        'unit': 'caller-supplied string',
        'formulaVersion': '1.0',
    }
    if r == 0 or c == 0:
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': 'No reference tokens available'
            if r == 0
            else 'No candidate tokens available',
            'lcsLength': 0,
            'precision': None,
            'recall': None,
            'fBeta': None,
        }
    a, b = (candidate, reference) if c >= r else (reference, candidate)
    dp = [0] * (len(b) + 1)
    for tok_a in a:
        prev = 0
        for j, tok_b in enumerate(b, start=1):
            temp = dp[j]
            if tok_a == tok_b:
                dp[j] = prev + 1
            elif dp[j - 1] > dp[j]:
                dp[j] = dp[j - 1]
            prev = temp
    lcs = dp[-1]
    precision = lcs / c
    recall = lcs / r
    f_beta = _f_beta_from_pr(precision, recall, beta_f) if lcs else 0.0
    return {
        **base,
        'kind': 'observed',
        'value': f_beta,
        'reason': None,
        'lcsLength': lcs,
        'precision': precision,
        'recall': recall,
        'fBeta': f_beta,
    }


def rouge_l_best_reference(
    candidate: list[str], references: list[list[str]], beta: float = 1.0
) -> dict:
    """Best pairwise ROUGE-L F-beta; require candidate and every reference to be evaluable."""
    rouge_l(candidate, [], beta)
    if not isinstance(references, list):
        raise TypeError('Expected a list of reference lists')
    scores = [rouge_l(candidate, ref, beta) for ref in references]
    beta_f = float(beta)
    evaluated = sum(score['kind'] == 'observed' for score in scores)
    reason = (
        'No references supplied'
        if not scores
        else 'Pairwise ROUGE-L unavailable'
        if evaluated < len(scores)
        else None
    )
    value = max(score['value'] for score in scores) if reason is None else None
    indices = (
        [i for i, score in enumerate(scores) if score['value'] == value] if reason is None else None
    )
    return {
        'kind': 'observed' if reason is None else 'unavailable',
        'value': value,
        'reason': reason,
        'beta': beta_f,
        'unit': 'caller-supplied string',
        'policy': 'maximum-pairwise-f-beta',
        'formulaVersion': '1.0',
        'referenceCount': len(scores),
        'evaluatedReferenceCount': evaluated,
        'bestReferenceIndices': indices,
        'pairwise': scores,
    }


def rouge_l_pooled_recall(
    candidate: list[str], references: list[list[str]], beta: float = 1.0
) -> dict:
    """Pooled-reference ROUGE-L recall (plus pooled precision and F-beta) across references."""
    base = rouge_l_best_reference(candidate, references, beta)
    scores = base['pairwise']
    numerator = sum(score['lcsLength'] for score in scores)
    denominator = sum(score['referenceLength'] for score in scores)
    cand_total = sum(score['candidateLength'] for score in scores)
    if base['kind'] == 'observed':
        recall = numerator / denominator
        precision = numerator / cand_total
        f_beta = _f_beta_from_pr(precision, recall, base['beta']) if numerator else 0.0
    else:
        recall = precision = f_beta = None
    return {
        'kind': base['kind'],
        'value': recall,
        'reason': base['reason'],
        'beta': base['beta'],
        'unit': 'caller-supplied string',
        'policy': 'pooled-reference-recall',
        'formulaVersion': '1.0',
        'numerator': numerator,
        'denominator': denominator,
        'pooledPrecision': precision,
        'pooledFBeta': f_beta,
        'referenceCount': base['referenceCount'],
        'evaluatedReferenceCount': base['evaluatedReferenceCount'],
        'pairwise': scores,
    }


def rouge_l_jackknife(candidate: list[str], references: list[list[str]], beta: float = 1.0) -> dict:
    """Mean of leave-one-reference-out best pairwise ROUGE-L F-beta (and recall)."""
    base = rouge_l_best_reference(candidate, references, beta)
    scores = base['pairwise']
    reason = base['reason']
    if reason is None and len(scores) < 2:
        reason = 'At least two references required'
    leave_one_out = None
    leave_one_out_recall = None
    value = None
    recall_value = None
    if reason is None:

        def _loo(vals: list[float]) -> tuple[list[float], float]:
            first = second = -1.0
            best_idx = -1
            for i, x in enumerate(vals):
                if x >= first:
                    second, first, best_idx = first, x, i
                elif x > second:
                    second = x
            loo = [second if i == best_idx else first for i in range(len(vals))]
            total = 0.0
            for x in loo:
                total += x
            return loo, total / len(vals)

        leave_one_out, value = _loo([s['value'] for s in scores])
        leave_one_out_recall, recall_value = _loo([s['recall'] for s in scores])
    return {
        'kind': 'observed' if reason is None else 'unavailable',
        'value': value,
        'recallValue': recall_value,
        'reason': reason,
        'beta': base['beta'],
        'unit': 'caller-supplied string',
        'policy': 'jackknife-mean-best-pairwise-f-beta',
        'formulaVersion': '1.0',
        'referenceCount': base['referenceCount'],
        'evaluatedReferenceCount': base['evaluatedReferenceCount'],
        'leaveOneOutScores': leave_one_out,
        'leaveOneOutRecallScores': leave_one_out_recall,
        'pairwise': scores,
    }
