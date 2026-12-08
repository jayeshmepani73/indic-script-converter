import 'dart:convert';
import 'dart:math' as math;

/// Distinct-n and repeat rate over supplied string units.
Map<String, Object?> ngramStatistics(List<String> units, int n) {
  if (n <= 0 || n > 9007199254740991) {
    throw RangeError('n must be a positive safe integer');
  }
  final total = units.length < n ? 0 : units.length - n + 1;
  final seen = <String>{};
  for (var i = 0; i < total; i++) {
    seen.add(jsonEncode(units.sublist(i, i + n)));
  }
  final unique = seen.length;
  return {
    'n': n,
    'unit': 'caller-supplied string',
    'total': total,
    'unique': unique,
    'kind': total == 0 ? 'unavailable' : 'observed',
    'reason': total == 0 ? 'No n-grams available' : null,
    'distinctN': total == 0 ? null : unique / total,
    'repeatRate': total == 0 ? null : 1 - unique / total,
  };
}

/// Novelty of generated n-grams compared with an explicit reference.
Map<String, Object?> ngramNovelty(
  List<String> generated,
  List<String> reference,
  int n,
) {
  if (n <= 0 || n > 9007199254740991) {
    throw RangeError('n must be a positive safe integer');
  }
  final total = generated.length < n ? 0 : generated.length - n + 1;
  final referenceTotal = reference.length < n ? 0 : reference.length - n + 1;
  final reason = total == 0
      ? 'No generated n-grams available'
      : referenceTotal == 0
          ? 'No reference n-grams available'
          : null;
  var novelCount = 0;
  if (reason == null) {
    final seen = <String>{};
    for (var i = 0; i < referenceTotal; i++) {
      seen.add(jsonEncode(reference.sublist(i, i + n)));
    }
    for (var i = 0; i < total; i++) {
      if (!seen.contains(jsonEncode(generated.sublist(i, i + n)))) {
        novelCount++;
      }
    }
  }
  return {
    'n': n,
    'unit': 'caller-supplied string',
    'kind': reason == null ? 'observed' : 'unavailable',
    'reason': reason,
    'numerator': reason == null ? novelCount : null,
    'denominator': total,
    'referenceNgramCount': referenceTotal,
    'value': reason == null ? novelCount / total : null,
  };
}

/// Single-reference clipped n-gram recall over supplied units.
Map<String, Object?> rougeN(
  List<String> candidate,
  List<String> reference,
  int n,
) {
  if (n <= 0 || n > 9007199254740991) {
    throw RangeError('n must be a positive safe integer');
  }
  final candidateCount = candidate.length < n ? 0 : candidate.length - n + 1;
  final referenceCount = reference.length < n ? 0 : reference.length - n + 1;
  Map<String, int> counts(List<String> units, int total) {
    final result = <String, int>{};
    for (var i = 0; i < total; i++) {
      final key = jsonEncode(units.sublist(i, i + n));
      result[key] = (result[key] ?? 0) + 1;
    }
    return result;
  }

  final c = counts(candidate, candidateCount);
  final ref = counts(reference, referenceCount);
  var overlap = 0;
  for (final entry in ref.entries) {
    final x = c[entry.key] ?? 0;
    overlap += x < entry.value ? x : entry.value;
  }
  return {
    'kind': referenceCount == 0 ? 'unavailable' : 'observed',
    'value': referenceCount == 0 ? null : overlap / referenceCount,
    'reason': referenceCount == 0 ? 'No reference n-grams available' : null,
    'n': n,
    'unit': 'caller-supplied string',
    'numerator': overlap,
    'denominator': referenceCount,
    'candidateNgramCount': candidateCount,
  };
}

/// Single-reference clipped n-gram precision, recall and F1.
Map<String, Object?> rougeNScores(
  List<String> candidate,
  List<String> reference,
  int n,
) {
  final base = rougeN(candidate, reference, n);
  final overlap = base['numerator']! as int;
  final candidateCount = base['candidateNgramCount']! as int;
  final referenceCount = base['denominator']! as int;
  Map<String, Object?> measure(int numerator, int denominator, String reason) =>
      {
        'kind': denominator == 0 ? 'unavailable' : 'observed',
        'value': denominator == 0 ? null : numerator / denominator,
        'reason': denominator == 0 ? reason : null,
        'numerator': numerator,
        'denominator': denominator,
      };
  final precision = measure(
    overlap,
    candidateCount,
    'No candidate n-grams available',
  );
  final recall = measure(
    overlap,
    referenceCount,
    'No reference n-grams available',
  );
  final f1 = measure(
    2 * overlap,
    candidateCount + referenceCount,
    'No n-grams available',
  );
  if (candidateCount == 0 || referenceCount == 0) {
    f1['kind'] = 'unavailable';
    f1['value'] = null;
    f1['reason'] = 'Precision or recall is unavailable';
  }
  return {
    'n': n,
    'unit': 'caller-supplied string',
    'overlapCount': overlap,
    'candidateNgramCount': candidateCount,
    'referenceNgramCount': referenceCount,
    'precision': precision,
    'recall': recall,
    'f1': f1,
  };
}

/// Best pairwise ROUGE-N recall; every reference must be evaluable.
Map<String, Object?> rougeNBestReference(
  List<String> candidate,
  List<List<String>> references,
  int n,
) {
  rougeN(candidate, [], n);
  final scores = references.map((ref) => rougeN(candidate, ref, n)).toList();
  final evaluated = scores.where((score) => score['kind'] == 'observed').length;
  final reason = scores.isEmpty
      ? 'No references supplied'
      : evaluated < scores.length
          ? 'Reference n-grams unavailable'
          : null;
  double? value;
  List<int>? indices;
  if (reason == null) {
    var best = (scores.first['value']! as num).toDouble();
    for (final score in scores.skip(1)) {
      final x = (score['value']! as num).toDouble();
      if (x > best) best = x;
    }
    value = best;
    indices = [];
    for (var i = 0; i < scores.length; i++) {
      if (scores[i]['value'] == value) indices.add(i);
    }
  }
  return {
    'kind': reason == null ? 'observed' : 'unavailable',
    'value': value,
    'reason': reason,
    'n': n,
    'unit': 'caller-supplied string',
    'policy': 'maximum-pairwise-recall',
    'referenceCount': scores.length,
    'evaluatedReferenceCount': evaluated,
    'bestReferenceIndices': indices,
    'pairwise': scores,
  };
}

/// Pooled-reference ROUGE-N recall over fully evaluable references.
Map<String, Object?> rougeNPooledRecall(
  List<String> candidate,
  List<List<String>> references,
  int n,
) {
  final base = rougeNBestReference(candidate, references, n);
  final scores = base['pairwise']! as List<Map<String, Object?>>;
  var numerator = 0;
  var denominator = 0;
  for (final score in scores) {
    numerator += score['numerator']! as int;
    denominator += score['denominator']! as int;
  }
  return {
    'kind': base['kind'],
    'value': base['kind'] == 'observed' ? numerator / denominator : null,
    'reason': base['reason'],
    'n': n,
    'unit': 'caller-supplied string',
    'policy': 'pooled-reference-recall',
    'numerator': numerator,
    'denominator': denominator,
    'referenceCount': base['referenceCount'],
    'evaluatedReferenceCount': base['evaluatedReferenceCount'],
    'pairwise': scores,
  };
}

/// Mean of leave-one-reference-out best pairwise ROUGE-N recalls.
Map<String, Object?> rougeNJackknifeRecall(
  List<String> candidate,
  List<List<String>> references,
  int n,
) {
  final base = rougeNBestReference(candidate, references, n);
  final scores = base['pairwise']! as List<Map<String, Object?>>;
  final reason = base['reason'] ??
      (scores.length < 2 ? 'At least two references required' : null);
  List<double>? leaveOneOut;
  double? value;
  if (reason == null) {
    var first = -1.0;
    var second = -1.0;
    var bestIndex = -1;
    for (var i = 0; i < scores.length; i++) {
      final x = (scores[i]['value']! as num).toDouble();
      if (x >= first) {
        second = first;
        first = x;
        bestIndex = i;
      } else if (x > second) {
        second = x;
      }
    }
    leaveOneOut = List<double>.generate(
      scores.length,
      (i) => i == bestIndex ? second : first,
    );
    var total = 0.0;
    for (final x in leaveOneOut) {
      total += x;
    }
    value = total / scores.length;
  }
  return {
    'kind': reason == null ? 'observed' : 'unavailable',
    'value': value,
    'reason': reason,
    'n': n,
    'unit': 'caller-supplied string',
    'policy': 'jackknife-mean-best-pairwise-recall',
    'referenceCount': base['referenceCount'],
    'evaluatedReferenceCount': base['evaluatedReferenceCount'],
    'leaveOneOutScores': leaveOneOut,
    'pairwise': scores,
  };
}

/// Corpus BLEU for caller-supplied units and multiple references with optional smoothing.
Map<String, Object?> corpusBleu(
  List<List<String>> candidates,
  List<List<List<String>>> references, [
  int maxOrder = 4,
  String smoothing = 'none',
  double smoothingEpsilon = 0.1,
]) {
  if (maxOrder <= 0 || maxOrder > 9007199254740991) {
    throw RangeError('maxOrder must be a positive safe integer');
  }
  if (!const ['none', 'floor', 'add-one', 'exponential'].contains(smoothing)) {
    throw ArgumentError(
        "smoothing must be one of 'none', 'floor', 'add-one', 'exponential'");
  }
  if (!smoothingEpsilon.isFinite ||
      smoothingEpsilon <= 0.0 ||
      smoothingEpsilon > 1.0) {
    throw ArgumentError('smoothingEpsilon must be a finite number in (0, 1]');
  }
  if (candidates.length != references.length) {
    throw ArgumentError(
      'Candidates and references must be equally sized lists',
    );
  }
  var c = 0;
  var r = 0;
  var longest = 0;
  for (var i = 0; i < candidates.length; i++) {
    final candidate = candidates[i];
    final refs = references[i];
    if (refs.isEmpty) {
      throw ArgumentError('Each candidate requires at least one reference');
    }
    c += candidate.length;
    longest = math.max(longest, candidate.length);
    final lengths = refs.map((ref) => ref.length).toList()
      ..sort((a, b) {
        final cmp = (a - candidate.length).abs().compareTo(
              (b - candidate.length).abs(),
            );
        return cmp != 0 ? cmp : a.compareTo(b);
      });
    r += lengths.first;
  }
  final base = <String, Object?>{
    'maxOrder': maxOrder,
    'candidateLength': c,
    'referenceLength': r,
    'unit': 'caller-supplied string',
    'smoothing': smoothing,
    if (smoothing == 'floor') 'smoothingEpsilon': smoothingEpsilon,
  };
  if (c == 0 || maxOrder > longest) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'No candidate n-grams for at least one order',
      'orders': null,
      'brevityPenalty': null,
    };
  }
  Map<String, int> counts(List<String> units, int n) {
    final result = <String, int>{};
    for (var i = 0; i + n <= units.length; i++) {
      final key = jsonEncode(units.sublist(i, i + n));
      result[key] = (result[key] ?? 0) + 1;
    }
    return result;
  }

  final orders = <Map<String, Object>>[];
  var sumLog = 0.0;
  var zero = false;
  var invcnt = 1;
  for (var n = 1; n <= maxOrder; n++) {
    var numerator = 0;
    var denominator = 0;
    for (var i = 0; i < candidates.length; i++) {
      final cand = counts(candidates[i], n);
      final maxima = <String, int>{};
      for (final ref in references[i]) {
        for (final entry in counts(ref, n).entries) {
          maxima[entry.key] = math.max(maxima[entry.key] ?? 0, entry.value);
        }
      }
      for (final entry in cand.entries) {
        numerator += math.min(entry.value, maxima[entry.key] ?? 0);
      }
      denominator += math.max(0, candidates[i].length - n + 1);
    }
    double precision;
    if (smoothing == 'none') {
      precision = numerator / denominator;
      if (numerator == 0) {
        zero = true;
      } else {
        sumLog += math.log(precision);
      }
    } else if (smoothing == 'floor') {
      precision = numerator == 0
          ? smoothingEpsilon / denominator
          : numerator / denominator;
      sumLog += math.log(precision);
    } else if (smoothing == 'add-one') {
      if (n >= 2) {
        precision = (numerator + 1) / (denominator + 1);
        sumLog += math.log(precision);
      } else {
        precision = numerator / denominator;
        if (numerator == 0) {
          zero = true;
        } else {
          sumLog += math.log(precision);
        }
      }
    } else {
      if (numerator == 0) {
        invcnt *= 2;
        precision = 1.0 / (invcnt * denominator);
      } else {
        precision = numerator / denominator;
      }
      sumLog += math.log(precision);
    }
    orders.add({
      'n': n,
      'numerator': numerator,
      'denominator': denominator,
      'precision': precision,
    });
  }
  final bp = math.exp(math.min(0.0, 1.0 - r / c));
  return {
    ...base,
    'kind': 'observed',
    'value': zero ? 0.0 : bp * math.exp(sumLog / maxOrder),
    'reason': null,
    'orders': orders,
    'brevityPenalty': bp,
  };
}

/// Single-reference chrF over caller-supplied character units with optional smoothing.
Map<String, Object?> chrf(
  List<String> candidate,
  List<String> reference, [
  int maxOrder = 6,
  double beta = 2.0,
  String smoothing = 'none',
  double smoothingEpsilon = 0.1,
]) {
  if (maxOrder <= 0 || maxOrder > 9007199254740991) {
    throw RangeError('maxOrder must be a positive safe integer');
  }
  if (!beta.isFinite || beta <= 0) {
    throw ArgumentError('beta must be a positive finite number');
  }
  if (!const ['none', 'floor', 'add-one', 'laplace'].contains(smoothing)) {
    throw ArgumentError(
        "smoothing must be one of 'none', 'floor', 'add-one', 'laplace'");
  }
  if (!smoothingEpsilon.isFinite ||
      smoothingEpsilon <= 0.0 ||
      smoothingEpsilon > 1.0) {
    throw ArgumentError('smoothingEpsilon must be a finite number in (0, 1]');
  }
  final base = <String, Object?>{
    'maxOrder': maxOrder,
    'beta': beta,
    'unit': 'caller-supplied character unit',
    'whitespace': 'as supplied',
    'smoothing': smoothing,
    if (smoothing == 'floor') 'smoothingEpsilon': smoothingEpsilon,
  };
  if (maxOrder > math.min(candidate.length, reference.length)) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'An n-gram order is unavailable',
      'orders': null,
      'meanPrecision': null,
      'meanRecall': null
    };
  }
  final orders = <Map<String, Object>>[];
  var p = 0.0;
  var r = 0.0;
  for (var n = 1; n <= maxOrder; n++) {
    final score = rougeN(candidate, reference, n);
    final overlap = score['numerator']! as int;
    final ct = score['candidateNgramCount']! as int;
    final rt = score['denominator']! as int;
    double precision;
    double recall;
    if (smoothing == 'floor' && overlap == 0) {
      precision = smoothingEpsilon / ct;
      recall = smoothingEpsilon / rt;
    } else if ((smoothing == 'add-one' && n >= 2) || smoothing == 'laplace') {
      precision = (overlap + 1) / (ct + 1);
      recall = (overlap + 1) / (rt + 1);
    } else {
      precision = overlap / ct;
      recall = overlap / rt;
    }
    p += precision;
    r += recall;
    orders.add({
      'n': n,
      'overlap': overlap,
      'candidateCount': ct,
      'referenceCount': rt,
      'precision': precision,
      'recall': recall
    });
  }
  p /= maxOrder;
  r /= maxOrder;
  final inv = beta > 1 ? 1 / beta : beta;
  final square = inv * inv;
  final weight = beta > 1 ? 1 / (1 + square) : square / (1 + square);
  final value = p > 0 && r > 0 ? p * r / (weight * p + (1 - weight) * r) : 0.0;
  return {
    ...base,
    'kind': 'observed',
    'value': value,
    'reason': null,
    'orders': orders,
    'meanPrecision': p,
    'meanRecall': r
  };
}

/// Mean leave-one-out segment BLEU on supplied token sequences.
Map<String, Object?> selfBleu(
  List<List<String>> segments, [
  int maxOrder = 4,
  String smoothing = 'none',
  double smoothingEpsilon = 0.1,
]) {
  corpusBleu([], [], maxOrder, smoothing, smoothingEpsilon);
  final base = <String, Object?>{
    'maxOrder': maxOrder,
    'unit': 'caller-supplied string',
    'smoothing': smoothing,
    if (smoothing == 'floor') 'smoothingEpsilon': smoothingEpsilon,
    'segmentCount': segments.length,
    'referencePolicy': 'leave-one-out'
  };
  if (segments.length < 2) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'At least two segments required',
      'scores': <Map<String, Object?>>[],
      'evaluatedCount': 0
    };
  }
  final scores = <Map<String, Object?>>[];
  var evaluated = 0;
  var sum = 0.0;
  for (var i = 0; i < segments.length; i++) {
    final refs = <List<String>>[
      ...segments.sublist(0, i),
      ...segments.sublist(i + 1)
    ];
    final score = corpusBleu(
        [segments[i]], [refs], maxOrder, smoothing, smoothingEpsilon);
    scores.add(score);
    if (score['kind'] == 'observed') {
      evaluated++;
      sum += score['value']! as double;
    }
  }
  final complete = evaluated == segments.length;
  return {
    ...base,
    'kind': complete ? 'observed' : 'unavailable',
    'value': complete ? sum / segments.length : null,
    'reason': complete ? null : 'At least one segment score is unavailable',
    'scores': scores,
    'evaluatedCount': evaluated
  };
}

double _fBetaFromPr(double precision, double recall, double beta) {
  if (precision <= 0 || recall <= 0) return 0;
  final inv = beta > 1 ? 1 / beta : beta;
  final square = inv * inv;
  final weight = beta > 1 ? 1 / (1 + square) : square / (1 + square);
  return precision * recall / (weight * precision + (1 - weight) * recall);
}

/// Single-reference LCS-based ROUGE-L precision, recall, and F-beta (Lin 2004).
Map<String, Object?> rougeL(List<String> candidate, List<String> reference,
    [double beta = 1.0]) {
  if (!beta.isFinite || beta <= 0) {
    throw ArgumentError('beta must be a positive finite number');
  }
  final c = candidate.length;
  final r = reference.length;
  final base = <String, Object?>{
    'beta': beta,
    'candidateLength': c,
    'referenceLength': r,
    'unit': 'caller-supplied string',
    'formulaVersion': '1.0',
  };
  if (r == 0 || c == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': r == 0
          ? 'No reference tokens available'
          : 'No candidate tokens available',
      'lcsLength': 0,
      'precision': null,
      'recall': null,
      'fBeta': null,
    };
  }
  final a = c >= r ? candidate : reference;
  final b = c >= r ? reference : candidate;
  final dp = List<int>.filled(b.length + 1, 0);
  for (var i = 0; i < a.length; i++) {
    var prev = 0;
    final tokA = a[i];
    for (var j = 1; j <= b.length; j++) {
      final temp = dp[j];
      if (tokA == b[j - 1]) {
        dp[j] = prev + 1;
      } else if (dp[j - 1] > dp[j]) {
        dp[j] = dp[j - 1];
      }
      prev = temp;
    }
  }
  final lcs = dp[b.length];
  final precision = lcs / c;
  final recall = lcs / r;
  final fBeta = lcs > 0 ? _fBetaFromPr(precision, recall, beta) : 0.0;
  return {
    ...base,
    'kind': 'observed',
    'value': fBeta,
    'reason': null,
    'lcsLength': lcs,
    'precision': precision,
    'recall': recall,
    'fBeta': fBeta,
  };
}

/// Best pairwise ROUGE-L F-beta; requires candidate and every reference to be evaluable.
Map<String, Object?> rougeLBestReference(
  List<String> candidate,
  List<List<String>> references, [
  double beta = 1.0,
]) {
  rougeL(candidate, const <String>[], beta);
  final scores = references.map((ref) => rougeL(candidate, ref, beta)).toList();
  final evaluated = scores.where((s) => s['kind'] == 'observed').length;
  final reason = scores.isEmpty
      ? 'No references supplied'
      : evaluated < scores.length
          ? 'Pairwise ROUGE-L unavailable'
          : null;
  double? value;
  List<int>? indices;
  if (reason == null) {
    value = scores.map((s) => s['value']! as double).reduce(math.max);
    indices = [
      for (var i = 0; i < scores.length; i++)
        if (scores[i]['value'] == value) i
    ];
  }
  return {
    'kind': reason == null ? 'observed' : 'unavailable',
    'value': value,
    'reason': reason,
    'beta': beta,
    'unit': 'caller-supplied string',
    'policy': 'maximum-pairwise-f-beta',
    'formulaVersion': '1.0',
    'referenceCount': scores.length,
    'evaluatedReferenceCount': evaluated,
    'bestReferenceIndices': indices,
    'pairwise': scores,
  };
}

/// Pooled-reference ROUGE-L recall (plus pooled precision and F-beta) across references.
Map<String, Object?> rougeLPooledRecall(
  List<String> candidate,
  List<List<String>> references, [
  double beta = 1.0,
]) {
  final base = rougeLBestReference(candidate, references, beta);
  final scores = base['pairwise']! as List<Map<String, Object?>>;
  final numerator = scores.fold<int>(0, (a, s) => a + (s['lcsLength']! as int));
  final denominator =
      scores.fold<int>(0, (a, s) => a + (s['referenceLength']! as int));
  final candTotal =
      scores.fold<int>(0, (a, s) => a + (s['candidateLength']! as int));
  double? recall;
  double? precision;
  double? fBeta;
  if (base['kind'] == 'observed') {
    recall = numerator / denominator;
    precision = numerator / candTotal;
    fBeta = numerator > 0 ? _fBetaFromPr(precision, recall, beta) : 0.0;
  }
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
    'pooledFBeta': fBeta,
    'referenceCount': base['referenceCount'],
    'evaluatedReferenceCount': base['evaluatedReferenceCount'],
    'pairwise': scores,
  };
}

/// Mean of leave-one-reference-out best pairwise ROUGE-L F-beta (and recall).
Map<String, Object?> rougeLJackknife(
  List<String> candidate,
  List<List<String>> references, [
  double beta = 1.0,
]) {
  final base = rougeLBestReference(candidate, references, beta);
  final scores = base['pairwise']! as List<Map<String, Object?>>;
  final reason = base['reason'] ??
      (scores.length < 2 ? 'At least two references required' : null);
  List<double>? leaveOneOut;
  List<double>? leaveOneOutRecall;
  double? value;
  double? recallValue;
  if (reason == null) {
    (List<double>, double) loo(List<double> vals) {
      var first = -1.0;
      var second = -1.0;
      var bestIdx = -1;
      for (var i = 0; i < vals.length; i++) {
        final x = vals[i];
        if (x >= first) {
          second = first;
          first = x;
          bestIdx = i;
        } else if (x > second) {
          second = x;
        }
      }
      final out = List<double>.generate(
        vals.length,
        (i) => i == bestIdx ? second : first,
      );
      var total = 0.0;
      for (final x in out) {
        total += x;
      }
      return (out, total / vals.length);
    }

    (leaveOneOut, value) =
        loo(scores.map((s) => (s['value']! as num).toDouble()).toList());
    (leaveOneOutRecall, recallValue) =
        loo(scores.map((s) => (s['recall']! as num).toDouble()).toList());
  }
  return {
    'kind': reason == null ? 'observed' : 'unavailable',
    'value': value,
    'recallValue': recallValue,
    'reason': reason,
    'beta': base['beta'],
    'unit': 'caller-supplied string',
    'policy': 'jackknife-mean-best-pairwise-f-beta',
    'formulaVersion': '1.0',
    'referenceCount': base['referenceCount'],
    'evaluatedReferenceCount': base['evaluatedReferenceCount'],
    'leaveOneOutScores': leaveOneOut,
    'leaveOneOutRecallScores': leaveOneOutRecall,
    'pairwise': scores,
  };
}
