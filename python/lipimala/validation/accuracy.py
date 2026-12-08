"""Binary classification accuracy from caller-supplied item labels."""

import math


def _ratio(numerator: int, denominator: int, reason: str) -> dict:
    return {
        'kind': 'observed' if denominator else 'unavailable',
        'value': numerator / denominator if denominator else None,
        'reason': None if denominator else reason,
        'numerator': numerator,
        'denominator': denominator,
    }


def binary_classification_metrics(
    expected: list[bool | None], predicted: list[bool | None]
) -> dict:
    """Compute item accuracy and positive-class precision, recall, and F1.

    Pairs containing null are excluded and reported. F1 is unavailable if
    either precision or recall is undefined; when both are defined and zero,
    F1 is zero using the standard equivalent count formula.
    """
    if (
        not isinstance(expected, list)
        or not isinstance(predicted, list)
        or any(item is not None and type(item) is not bool for item in expected + predicted)
    ):
        raise TypeError('Expected two lists of booleans or null labels')
    if len(expected) != len(predicted):
        raise ValueError('Label lists must have equal length')
    tp = fp = fn = tn = 0
    for actual, guess in zip(expected, predicted, strict=True):
        if actual is None or guess is None:
            continue
        if actual and guess:
            tp += 1
        elif guess:
            fp += 1
        elif actual:
            fn += 1
        else:
            tn += 1
    total = len(expected)
    evaluated = tp + fp + fn + tn
    f1_numerator, f1_denominator = 2 * tp, 2 * tp + fp + fn
    f1 = _ratio(f1_numerator, f1_denominator, 'No positive labels or predictions')
    if tp + fp == 0 or tp + fn == 0:
        f1 = {
            'kind': 'unavailable',
            'value': None,
            'reason': 'Precision or recall is unavailable',
            'numerator': f1_numerator,
            'denominator': f1_denominator,
        }
    return {
        'unit': 'item',
        'totalItems': total,
        'evaluatedItems': evaluated,
        'excludedItems': total - evaluated,
        'truePositive': tp,
        'falsePositive': fp,
        'falseNegative': fn,
        'trueNegative': tn,
        'accuracy': _ratio(tp + tn, evaluated, 'No evaluable items'),
        'precision': _ratio(tp, tp + fp, 'No predicted positives'),
        'recall': _ratio(tp, tp + fn, 'No positive reference labels'),
        'f1': f1,
    }


def boundary_metrics(reference: list[int], predicted: list[int]) -> dict:
    """Compare caller-selected Unicode scalar boundary offsets.

    Offsets are unique, nonnegative safe integers. Endpoint inclusion and
    validation against the original text are the caller's responsibility.
    """
    if not isinstance(reference, list) or not isinstance(predicted, list):
        raise TypeError('Expected two lists of scalar boundary offsets')
    for offsets in (reference, predicted):
        if any(type(x) is not int or x < 0 or x > 9007199254740991 for x in offsets):
            raise ValueError('Offsets must be nonnegative safe integers')
        if len(set(offsets)) != len(offsets):
            raise ValueError('Boundary offsets must be unique')
    ref, pred = set(reference), set(predicted)
    tp = len(ref & pred)
    fp = len(pred - ref)
    fn = len(ref - pred)
    f1_num, f1_den = 2 * tp, 2 * tp + fp + fn
    f1 = _ratio(f1_num, f1_den, 'No boundaries')
    if not pred or not ref:
        f1 = {
            'kind': 'unavailable',
            'value': None,
            'reason': 'Precision or recall is unavailable',
            'numerator': f1_num,
            'denominator': f1_den,
        }
    return {
        'unit': 'Unicode scalar boundary',
        'referenceCount': len(ref),
        'predictedCount': len(pred),
        'truePositive': tp,
        'falsePositive': fp,
        'falseNegative': fn,
        'precision': _ratio(tp, len(pred), 'No predicted boundaries'),
        'recall': _ratio(tp, len(ref), 'No reference boundaries'),
        'f1': f1,
    }


def brier_score(expected: list[bool | None], probabilities: list[float | None]) -> dict:
    """Mean squared probability error for evaluable binary outcomes."""
    if not isinstance(expected, list) or not isinstance(probabilities, list):
        raise TypeError('Expected two lists of labels and probabilities')
    if any(item is not None and type(item) is not bool for item in expected):
        raise TypeError('Labels must be booleans or null')
    if any(
        value is not None
        and (type(value) not in (int, float) or value < 0 or value > 1 or not math.isfinite(value))
        for value in probabilities
    ):
        raise ValueError('Probabilities must be finite numbers in [0, 1] or null')
    if len(expected) != len(probabilities):
        raise ValueError('Lists must have equal length')
    squared_error = 0.0
    evaluated = 0
    for actual, probability in zip(expected, probabilities, strict=True):
        if actual is None or probability is None:
            continue
        difference = float(probability) - (1.0 if actual else 0.0)
        squared_error += difference * difference
        evaluated += 1
    return {
        'kind': 'observed' if evaluated else 'unavailable',
        'value': squared_error / evaluated if evaluated else None,
        'reason': None if evaluated else 'No evaluable items',
        'numerator': squared_error,
        'denominator': evaluated,
        'totalItems': len(expected),
        'excludedItems': len(expected) - evaluated,
        'unit': 'item',
    }


def exact_pattern_match(reference: list[str | None], predicted: list[str | None]) -> dict:
    """Compare complete pattern strings exactly, without normalization.

    Missing pairs are excluded; empty strings are valid patterns.
    """
    if not isinstance(reference, list) or not isinstance(predicted, list):
        raise TypeError('Expected two lists of strings or null patterns')
    if any(item is not None and not isinstance(item, str) for item in reference + predicted):
        raise TypeError('Patterns must be strings or null')
    if len(reference) != len(predicted):
        raise ValueError('Pattern lists must have equal length')
    evaluated = matches = 0
    for actual, guess in zip(reference, predicted, strict=True):
        if actual is None or guess is None:
            continue
        evaluated += 1
        matches += actual == guess
    return {
        **_ratio(matches, evaluated, 'No evaluable patterns'),
        'unit': 'pattern',
        'totalItems': len(reference),
        'excludedItems': len(reference) - evaluated,
    }


def multiclass_confusion_metrics(matrix: list[list[int]]) -> dict:
    """Micro/macro F1 for a square, unweighted single-label confusion matrix.

    Rows are reference classes and columns predicted classes. F1 follows the
    binary API policy: it is unavailable if precision or recall is unavailable.
    Macro F1 requires every declared class to have an evaluable F1.
    """
    if not isinstance(matrix, list) or any(not isinstance(row, list) for row in matrix):
        raise TypeError('Expected a square list of count rows')
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError('Confusion matrix must be square')
    total = 0
    support = [0] * n
    predicted = [0] * n
    for i, row in enumerate(matrix):
        for j, count in enumerate(row):
            if type(count) is not int or count < 0 or count > 9007199254740991 - total:
                raise ValueError('Counts must be nonnegative safe integers with a safe total')
            total += count
            support[i] += count
            predicted[j] += count
    classes = []
    correct = 0
    for i in range(n):
        tp = matrix[i][i]
        correct += tp
        pred = predicted[i]
        ref = support[i]
        f1 = tp / (ref / 2 + pred / 2) if ref and pred else None
        classes.append(
            {
                'index': i,
                'truePositive': tp,
                'falsePositive': pred - tp,
                'falseNegative': ref - tp,
                'support': ref,
                'predicted': pred,
                'precision': tp / pred if pred else None,
                'recall': tp / ref if ref else None,
                'f1': f1,
            }
        )
    complete = bool(n) and all(c['f1'] is not None for c in classes)
    macro = sum(c['f1'] / n for c in classes) if complete else None
    return {
        'unit': 'item',
        'matrix': matrix,
        'classCount': n,
        'totalCount': total,
        'correctCount': correct,
        'classes': classes,
        'microF1': {
            'kind': 'observed' if total else 'unavailable',
            'value': correct / total if total else None,
            'reason': None if total else 'No evaluated items',
        },
        'macroF1': {
            'kind': 'observed' if complete else 'unavailable',
            'value': macro,
            'reason': None
            if complete
            else 'No declared classes'
            if not n
            else 'At least one declared class has undefined F1',
        },
    }


def _valid_prob_item(value: object) -> bool:
    if value is None:
        return True
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value) and 0.0 <= value <= 1.0
    except OverflowError:
        return False


def probability_calibration(
    expected: list[bool | None],
    probabilities: list[float | None],
    num_bins: int = 10,
) -> dict:
    """Compute uniform-bin ECE, MCE, Brier score, and calibration-in-the-large."""
    if not isinstance(expected, list) or not isinstance(probabilities, list):
        raise TypeError('Expected two lists of labels and probabilities')
    if any(item is not None and type(item) is not bool for item in expected):
        raise TypeError('Labels must be booleans or null')
    if any(not _valid_prob_item(value) for value in probabilities):
        raise ValueError('Probabilities must be finite numbers in [0, 1] or null')
    if len(expected) != len(probabilities):
        raise ValueError('Lists must have equal length')
    if type(num_bins) is not int or num_bins < 1 or num_bins > 1000:
        raise ValueError('Bin count must be an integer in [1, 1000]')
    counts = [0] * num_bins
    prob_sums = [0.0] * num_bins
    outcome_sums = [0] * num_bins
    evaluated = 0
    total_prob = 0.0
    total_outcome = 0
    squared_error = 0.0
    for actual, probability in zip(expected, probabilities, strict=True):
        if actual is None or probability is None:
            continue
        p = float(probability)
        y = 1 if actual else 0
        b = min(num_bins - 1, math.floor(p * num_bins))
        counts[b] += 1
        prob_sums[b] += p
        outcome_sums[b] += y
        total_prob += p
        total_outcome += y
        diff = p - y
        squared_error += diff * diff
        evaluated += 1
    total = len(expected)
    excluded = total - evaluated
    coverage = evaluated / total if total else None
    if not evaluated:
        return {
            'kind': 'unavailable',
            'value': None,
            'reason': 'No evaluable items',
            'ece': None,
            'mce': None,
            'brierScore': None,
            'meanProbability': None,
            'empiricalRate': None,
            'calibrationInTheLarge': None,
            'numBins': num_bins,
            'binningPolicy': 'uniform',
            'bins': [],
            'totalItems': total,
            'evaluatedItems': 0,
            'excludedItems': excluded,
            'coverage': coverage,
            'unit': 'item',
        }
    bins = []
    ece_sum = 0.0
    mce = 0.0
    for b in range(num_bins):
        cnt = counts[b]
        mean_p = prob_sums[b] / cnt if cnt else None
        emp_r = outcome_sums[b] / cnt if cnt else None
        gap = abs(emp_r - mean_p) if cnt else None
        if cnt:
            ece_sum += cnt * gap
            if gap > mce:
                mce = gap
        bins.append(
            {
                'index': b,
                'lower': b / num_bins,
                'upper': (b + 1) / num_bins,
                'count': cnt,
                'meanProbability': mean_p,
                'empiricalRate': emp_r,
                'gap': gap,
            }
        )
    ece = ece_sum / evaluated
    mean_probability = total_prob / evaluated
    empirical_rate = total_outcome / evaluated
    return {
        'kind': 'observed',
        'value': ece,
        'reason': None,
        'ece': ece,
        'mce': mce,
        'brierScore': squared_error / evaluated,
        'meanProbability': mean_probability,
        'empiricalRate': empirical_rate,
        'calibrationInTheLarge': empirical_rate - mean_probability,
        'numBins': num_bins,
        'binningPolicy': 'uniform',
        'bins': bins,
        'totalItems': total,
        'evaluatedItems': evaluated,
        'excludedItems': excluded,
        'coverage': coverage,
        'unit': 'item',
    }


def multiclass_classification_metrics(
    expected: list[str | None],
    predicted: list[str | None],
    labels: list[str],
) -> dict:
    """Build confusion matrix from aligned string labels and compute micro/macro F1."""
    if (
        not isinstance(expected, list)
        or not isinstance(predicted, list)
        or not isinstance(labels, list)
    ):
        raise TypeError('Expected lists of labels')
    if any(not isinstance(label, str) for label in labels):
        raise TypeError('Declared labels must be strings')
    if len(set(labels)) != len(labels):
        raise ValueError('Declared labels must be unique')
    if any(item is not None and not isinstance(item, str) for item in expected + predicted):
        raise TypeError('Labels must be strings or null')
    if len(expected) != len(predicted):
        raise ValueError('Expected and predicted lists must have equal length')
    label_index = {label: i for i, label in enumerate(labels)}
    k = len(labels)
    matrix = [[0] * k for _ in range(k)]
    evaluated = 0
    for actual, guess in zip(expected, predicted, strict=True):
        if actual is None or guess is None:
            continue
        if actual not in label_index or guess not in label_index:
            raise ValueError('Observed label is not in declared labels')
        matrix[label_index[actual]][label_index[guess]] += 1
        evaluated += 1
    confusion = multiclass_confusion_metrics(matrix)
    classes = [{**entry, 'label': labels[i]} for i, entry in enumerate(confusion['classes'])]
    total = len(expected)
    excluded = total - evaluated
    return {
        **confusion,
        'classes': classes,
        'labels': list(labels),
        'totalItems': total,
        'evaluatedItems': evaluated,
        'excludedItems': excluded,
        'coverage': evaluated / total if total else None,
    }
