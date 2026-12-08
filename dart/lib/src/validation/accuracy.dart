Map<String, Object?> _ratio(int numerator, int denominator, String reason) => {
      'kind': denominator == 0 ? 'unavailable' : 'observed',
      'value': denominator == 0 ? null : numerator / denominator,
      'reason': denominator == 0 ? reason : null,
      'numerator': numerator,
      'denominator': denominator,
    };

/// Binary item accuracy and positive-class precision, recall, and F1.
Map<String, Object?> binaryClassificationMetrics(
    List<bool?> expected, List<bool?> predicted) {
  if (expected.length != predicted.length) {
    throw ArgumentError('Label lists must have equal length');
  }
  var tp = 0;
  var fp = 0;
  var fn = 0;
  var tn = 0;
  for (var i = 0; i < expected.length; i++) {
    final actual = expected[i];
    final guess = predicted[i];
    if (actual == null || guess == null) continue;
    if (actual && guess) {
      tp++;
    } else if (guess) {
      fp++;
    } else if (actual) {
      fn++;
    } else {
      tn++;
    }
  }
  final evaluated = tp + fp + fn + tn;
  final f1Numerator = 2 * tp;
  final f1Denominator = 2 * tp + fp + fn;
  final f1 = tp + fp == 0 || tp + fn == 0
      ? <String, Object?>{
          'kind': 'unavailable',
          'value': null,
          'reason': 'Precision or recall is unavailable',
          'numerator': f1Numerator,
          'denominator': f1Denominator
        }
      : _ratio(f1Numerator, f1Denominator, 'No positive labels or predictions');
  return {
    'unit': 'item',
    'totalItems': expected.length,
    'evaluatedItems': evaluated,
    'excludedItems': expected.length - evaluated,
    'truePositive': tp,
    'falsePositive': fp,
    'falseNegative': fn,
    'trueNegative': tn,
    'accuracy': _ratio(tp + tn, evaluated, 'No evaluable items'),
    'precision': _ratio(tp, tp + fp, 'No predicted positives'),
    'recall': _ratio(tp, tp + fn, 'No positive reference labels'),
    'f1': f1
  };
}

/// Compare unique caller-selected Unicode scalar boundary offsets.
Map<String, Object?> boundaryMetrics(List<int> reference, List<int> predicted) {
  for (final offsets in [reference, predicted]) {
    if (offsets.any((x) => x < 0 || x > 9007199254740991)) {
      throw RangeError('Offsets must be nonnegative safe integers');
    }
    if (offsets.toSet().length != offsets.length) {
      throw ArgumentError('Boundary offsets must be unique');
    }
  }
  final ref = reference.toSet();
  final pred = predicted.toSet();
  final tp = ref.intersection(pred).length;
  final fp = pred.length - tp;
  final fn = ref.length - tp;
  final f1Num = 2 * tp;
  final f1Den = 2 * tp + fp + fn;
  final f1 = pred.isEmpty || ref.isEmpty
      ? <String, Object?>{
          'kind': 'unavailable',
          'value': null,
          'reason': 'Precision or recall is unavailable',
          'numerator': f1Num,
          'denominator': f1Den
        }
      : _ratio(f1Num, f1Den, 'No boundaries');
  return {
    'unit': 'Unicode scalar boundary',
    'referenceCount': ref.length,
    'predictedCount': pred.length,
    'truePositive': tp,
    'falsePositive': fp,
    'falseNegative': fn,
    'precision': _ratio(tp, pred.length, 'No predicted boundaries'),
    'recall': _ratio(tp, ref.length, 'No reference boundaries'),
    'f1': f1
  };
}

/// Mean squared probability error for evaluable binary outcomes.
Map<String, Object?> brierScore(
    List<bool?> expected, List<num?> probabilities) {
  for (final value in probabilities) {
    if (value != null && (!value.isFinite || value < 0 || value > 1)) {
      throw RangeError(
          'Probabilities must be finite numbers in [0, 1] or null');
    }
  }
  if (expected.length != probabilities.length) {
    throw ArgumentError('Lists must have equal length');
  }
  var squaredError = 0.0;
  var evaluated = 0;
  for (var i = 0; i < expected.length; i++) {
    final actual = expected[i];
    final probability = probabilities[i];
    if (actual == null || probability == null) continue;
    final difference = probability.toDouble() - (actual ? 1.0 : 0.0);
    squaredError += difference * difference;
    evaluated++;
  }
  return {
    'kind': evaluated == 0 ? 'unavailable' : 'observed',
    'value': evaluated == 0 ? null : squaredError / evaluated,
    'reason': evaluated == 0 ? 'No evaluable items' : null,
    'numerator': squaredError,
    'denominator': evaluated,
    'totalItems': expected.length,
    'excludedItems': expected.length - evaluated,
    'unit': 'item'
  };
}

/// Compare complete patterns exactly; null pairs are excluded.
Map<String, Object?> exactPatternMatch(
    List<String?> reference, List<String?> predicted) {
  if (reference.length != predicted.length) {
    throw ArgumentError('Pattern lists must have equal length');
  }
  var evaluated = 0;
  var matches = 0;
  for (var i = 0; i < reference.length; i++) {
    if (reference[i] == null || predicted[i] == null) continue;
    evaluated++;
    if (reference[i] == predicted[i]) matches++;
  }
  return {
    ..._ratio(matches, evaluated, 'No evaluable patterns'),
    'unit': 'pattern',
    'totalItems': reference.length,
    'excludedItems': reference.length - evaluated
  };
}

/// Micro/macro F1 from a square, unweighted single-label confusion matrix.
Map<String, Object?> multiclassConfusionMetrics(List<List<int>> matrix) {
  final n = matrix.length;
  if (matrix.any((row) => row.length != n)) {
    throw ArgumentError('Confusion matrix must be square');
  }
  var total = 0;
  final support = List<int>.filled(n, 0);
  final predicted = List<int>.filled(n, 0);
  for (var i = 0; i < n; i++) {
    for (var j = 0; j < n; j++) {
      final count = matrix[i][j];
      if (count < 0 || count > 9007199254740991 - total) {
        throw RangeError(
            'Counts must be nonnegative safe integers with a safe total');
      }
      total += count;
      support[i] += count;
      predicted[j] += count;
    }
  }
  var correct = 0;
  final classes = <Map<String, Object?>>[];
  for (var i = 0; i < n; i++) {
    final tp = matrix[i][i];
    final pred = predicted[i];
    final ref = support[i];
    correct += tp;
    classes.add({
      'index': i,
      'truePositive': tp,
      'falsePositive': pred - tp,
      'falseNegative': ref - tp,
      'support': ref,
      'predicted': pred,
      'precision': pred > 0 ? tp / pred : null,
      'recall': ref > 0 ? tp / ref : null,
      'f1': ref > 0 && pred > 0 ? tp / (ref / 2 + pred / 2) : null
    });
  }
  final complete = n > 0 && classes.every((c) => c['f1'] != null);
  var macro = 0.0;
  if (complete) {
    for (final c in classes) {
      macro += (c['f1']! as double) / n;
    }
  }
  return {
    'unit': 'item',
    'matrix': matrix,
    'classCount': n,
    'totalCount': total,
    'correctCount': correct,
    'classes': classes,
    'microF1': {
      'kind': total > 0 ? 'observed' : 'unavailable',
      'value': total > 0 ? correct / total : null,
      'reason': total > 0 ? null : 'No evaluated items'
    },
    'macroF1': {
      'kind': complete ? 'observed' : 'unavailable',
      'value': complete ? macro : null,
      'reason': complete
          ? null
          : n == 0
              ? 'No declared classes'
              : 'At least one declared class has undefined F1'
    }
  };
}

/// Uniform-bin ECE, MCE, Brier score, and calibration-in-the-large.
Map<String, Object?> probabilityCalibration(
    List<bool?> expected, List<num?> probabilities,
    {int numBins = 10}) {
  for (final value in probabilities) {
    if (value != null && (!value.isFinite || value < 0 || value > 1)) {
      throw RangeError(
          'Probabilities must be finite numbers in [0, 1] or null');
    }
  }
  if (expected.length != probabilities.length) {
    throw ArgumentError('Lists must have equal length');
  }
  if (numBins < 1 || numBins > 1000) {
    throw RangeError('Bin count must be an integer in [1, 1000]');
  }
  final counts = List<int>.filled(numBins, 0);
  final probSums = List<double>.filled(numBins, 0);
  final outcomeSums = List<int>.filled(numBins, 0);
  var evaluated = 0;
  var totalProb = 0.0;
  var totalOutcome = 0;
  var squaredError = 0.0;
  for (var i = 0; i < expected.length; i++) {
    final actual = expected[i];
    final probability = probabilities[i];
    if (actual == null || probability == null) continue;
    final p = probability.toDouble();
    final y = actual ? 1 : 0;
    var b = (p * numBins).floor();
    if (b >= numBins) b = numBins - 1;
    counts[b]++;
    probSums[b] += p;
    outcomeSums[b] += y;
    totalProb += p;
    totalOutcome += y;
    final diff = p - y;
    squaredError += diff * diff;
    evaluated++;
  }
  final total = expected.length;
  final excluded = total - evaluated;
  final coverage = total == 0 ? null : evaluated / total;
  if (evaluated == 0) {
    return {
      'kind': 'unavailable',
      'value': null,
      'reason': 'No evaluable items',
      'ece': null,
      'mce': null,
      'brierScore': null,
      'meanProbability': null,
      'empiricalRate': null,
      'calibrationInTheLarge': null,
      'numBins': numBins,
      'binningPolicy': 'uniform',
      'bins': <Map<String, Object?>>[],
      'totalItems': total,
      'evaluatedItems': 0,
      'excludedItems': excluded,
      'coverage': coverage,
      'unit': 'item',
    };
  }
  final bins = <Map<String, Object?>>[];
  var eceSum = 0.0;
  var mce = 0.0;
  for (var b = 0; b < numBins; b++) {
    final cnt = counts[b];
    final meanP = cnt == 0 ? null : probSums[b] / cnt;
    final empR = cnt == 0 ? null : outcomeSums[b] / cnt;
    final gap = meanP == null || empR == null ? null : (empR - meanP).abs();
    if (cnt > 0 && gap != null) {
      eceSum += cnt * gap;
      if (gap > mce) mce = gap;
    }
    bins.add({
      'index': b,
      'lower': b / numBins,
      'upper': (b + 1) / numBins,
      'count': cnt,
      'meanProbability': meanP,
      'empiricalRate': empR,
      'gap': gap,
    });
  }
  final ece = eceSum / evaluated;
  final meanProbability = totalProb / evaluated;
  final empiricalRate = totalOutcome / evaluated;
  return {
    'kind': 'observed',
    'value': ece,
    'reason': null,
    'ece': ece,
    'mce': mce,
    'brierScore': squaredError / evaluated,
    'meanProbability': meanProbability,
    'empiricalRate': empiricalRate,
    'calibrationInTheLarge': empiricalRate - meanProbability,
    'numBins': numBins,
    'binningPolicy': 'uniform',
    'bins': bins,
    'totalItems': total,
    'evaluatedItems': evaluated,
    'excludedItems': excluded,
    'coverage': coverage,
    'unit': 'item',
  };
}

/// Build confusion matrix from aligned string labels and compute micro/macro F1.
Map<String, Object?> multiclassClassificationMetrics(
    List<String?> expected, List<String?> predicted, List<String> labels) {
  if (labels.toSet().length != labels.length) {
    throw ArgumentError('Declared labels must be unique');
  }
  if (expected.length != predicted.length) {
    throw ArgumentError('Expected and predicted lists must have equal length');
  }
  final labelIndex = <String, int>{
    for (var i = 0; i < labels.length; i++) labels[i]: i
  };
  final k = labels.length;
  final matrix = List<List<int>>.generate(k, (_) => List<int>.filled(k, 0));
  var evaluated = 0;
  for (var i = 0; i < expected.length; i++) {
    final actual = expected[i];
    final guess = predicted[i];
    if (actual == null || guess == null) continue;
    final actualIdx = labelIndex[actual];
    final guessIdx = labelIndex[guess];
    if (actualIdx == null || guessIdx == null) {
      throw ArgumentError('Observed label is not in declared labels');
    }
    matrix[actualIdx][guessIdx]++;
    evaluated++;
  }
  final confusion = multiclassConfusionMetrics(matrix);
  final rawClasses = confusion['classes']! as List<Map<String, Object?>>;
  final classes = <Map<String, Object?>>[
    for (var i = 0; i < rawClasses.length; i++)
      {...rawClasses[i], 'label': labels[i]}
  ];
  final total = expected.length;
  final excluded = total - evaluated;
  return {
    ...confusion,
    'classes': classes,
    'labels': List<String>.of(labels),
    'totalItems': total,
    'evaluatedItems': evaluated,
    'excludedItems': excluded,
    'coverage': total > 0 ? evaluated / total : null,
  };
}
