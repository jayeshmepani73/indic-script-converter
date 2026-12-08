import 'pmi.dart';
import 'dart:math' as math;

import '../../text_inspection.dart';

/// Count unordered position pairs with 0 < j-i <= window.
Map<String, Object?> cooccurrenceGraph(List<String> units, int window) {
  if (units
      .any((u) => inspectUnicodeScalars(u)['scalarStatus'] != 'observed')) {
    throw ArgumentError('Tokens must contain valid Unicode scalars');
  }
  if (window <= 0 || window > 9007199254740991) {
    throw RangeError('Window must be a positive safe integer');
  }
  final nodeIds = <String, int>{};
  final nodes = <Map<String, Object>>[];
  final ids = <int>[];
  for (final token in units) {
    if (!nodeIds.containsKey(token)) {
      nodeIds[token] = nodes.length;
      nodes.add({'id': nodes.length, 'unit': token, 'count': 0});
    }
    final index = nodeIds[token]!;
    nodes[index]['count'] = (nodes[index]['count']! as int) + 1;
    ids.add(index);
  }
  final edgeIds = <(int, int), int>{};
  final edges = <Map<String, int>>[];
  var total = 0;
  for (var i = 0; i < ids.length; i++) {
    for (var j = i + 1; j < math.min(ids.length, i + window + 1); j++) {
      final low = math.min(ids[i], ids[j]);
      final high = math.max(ids[i], ids[j]);
      final key = (low, high);
      if (total == 9007199254740991) {
        throw RangeError('Pair count exceeds the safe integer limit');
      }
      if (!edgeIds.containsKey(key)) {
        edgeIds[key] = edges.length;
        edges.add({'source': low, 'target': high, 'count': 0});
      }
      final edge = edges[edgeIds[key]!];
      edge['count'] = edge['count']! + 1;
      total++;
    }
  }
  return {
    'kind': 'observed',
    'unit': 'caller-supplied string',
    'directed': false,
    'window': window,
    'tokenCount': units.length,
    'totalPairs': total,
    'nodes': nodes,
    'edges': edges
  };
}

/// Undirected degree and count-weighted degree; self-loops contribute twice.
Map<String, Object?> cooccurrenceDegrees(List<String> units, int window) {
  final graph = cooccurrenceGraph(units, window);
  final graphNodes = graph['nodes']! as List<Map<String, Object>>;
  final edges = graph['edges']! as List<Map<String, int>>;
  final nodes = graphNodes
      .map((n) => <String, int>{
            'id': n['id']! as int,
            'degree': 0,
            'weightedDegree': 0
          })
      .toList();
  const limit = 9007199254740991;
  for (final edge in edges) {
    for (final index in [edge['source']!, edge['target']!]) {
      final stat = nodes[index];
      if (stat['degree'] == limit ||
          stat['weightedDegree']! > limit - edge['count']!) {
        throw RangeError('Degree exceeds the safe integer limit');
      }
      stat['degree'] = stat['degree']! + 1;
      stat['weightedDegree'] = stat['weightedDegree']! + edge['count']!;
    }
  }
  return {
    'kind': 'observed',
    'graph': graph,
    'nodes': nodes,
    'selfLoopContribution': 2
  };
}

/// Unweighted local clustering over distinct neighbors, excluding self-loops.
Map<String, Object?> cooccurrenceClustering(List<String> units, int window) {
  final graph = cooccurrenceGraph(units, window);
  final graphNodes = graph['nodes']! as List<Map<String, Object>>;
  final edges = graph['edges']! as List<Map<String, int>>;
  final neighbors = List.generate(graphNodes.length, (_) => <int>{});
  for (final edge in edges) {
    final a = edge['source']!;
    final b = edge['target']!;
    if (a != b) {
      neighbors[a].add(b);
      neighbors[b].add(a);
    }
  }
  final nodes = <Map<String, Object?>>[];
  for (var id = 0; id < neighbors.length; id++) {
    final list = neighbors[id].toList();
    final degree = list.length;
    final left = degree.isEven ? degree ~/ 2 : degree;
    final right = degree.isEven ? degree - 1 : (degree - 1) ~/ 2;
    if (degree >= 2 && left > 9007199254740991 ~/ right) {
      throw RangeError('Neighbor-pair count exceeds the safe integer limit');
    }
    final possible = degree >= 2 ? left * right : 0;
    var closed = 0;
    for (var i = 0; i < degree; i++) {
      for (var j = i + 1; j < degree; j++) {
        if (neighbors[list[i]].contains(list[j])) closed++;
      }
    }
    nodes.add({
      'id': id,
      'kind': possible > 0 ? 'observed' : 'unavailable',
      'value': possible > 0 ? closed / possible : null,
      'reason': possible > 0 ? null : 'Fewer than two distinct neighbors',
      'neighborCount': degree,
      'closedPairs': closed,
      'possiblePairs': possible
    });
  }
  return {
    'kind': 'observed',
    'graph': graph,
    'nodes': nodes,
    'weighting': 'unweighted',
    'selfLoops': 'excluded'
  };
}

/// PMI over both orientations of each position pair; self-loops are doubled.
Map<String, Object?> cooccurrencePmi(List<String> units, int window) {
  final report = cooccurrenceDegrees(units, window);
  final graph = report['graph']! as Map<String, Object?>;
  final pairs = graph['totalPairs']! as int;
  if (pairs > 9007199254740991 ~/ 2) {
    throw RangeError('Oriented pair count exceeds the safe integer limit');
  }
  final total = 2 * pairs;
  final nodes = report['nodes']! as List<Map<String, int>>;
  final graphEdges = graph['edges']! as List<Map<String, int>>;
  final edges = <Map<String, Object?>>[];
  for (final edge in graphEdges) {
    final a = edge['source']!;
    final b = edge['target']!;
    final count = edge['count']!;
    final joint = count * (a == b ? 2 : 1);
    final pmi = pointwiseMutualInformation(
        joint, nodes[a]['weightedDegree']!, nodes[b]['weightedDegree']!, total);
    edges.add({'source': a, 'target': b, 'pairCount': count, 'pmi': pmi});
  }
  return {
    'kind': total > 0 ? 'observed' : 'unavailable',
    'reason': total > 0 ? null : 'No co-occurrence pairs',
    'graph': graph,
    'sampleCount': total,
    'orientation': 'both directions',
    'edges': edges
  };
}

double _validateResolution(num resolution) {
  final res = resolution.toDouble();
  if (!res.isFinite || res <= 0.0) {
    throw RangeError('resolution must be a positive finite number');
  }
  return res;
}

(double?, List<Map<String, Object?>>) _modularityFromGraph(
  List<Map<String, int>> edges,
  List<int> degrees,
  int m,
  List<int> labels,
  double resolution,
) {
  final groups = <Map<String, Object?>>[];
  final indices = <int, int>{};
  for (var i = 0; i < labels.length; i++) {
    final label = labels[i];
    if (!indices.containsKey(label)) {
      indices[label] = groups.length;
      groups.add({
        'label': label,
        'nodeCount': 0,
        'internalWeight': 0,
        'weightedDegree': 0,
        'contribution': null
      });
    }
    final group = groups[indices[label]!];
    group['nodeCount'] = (group['nodeCount']! as int) + 1;
    group['weightedDegree'] = (group['weightedDegree']! as int) + degrees[i];
  }
  for (final edge in edges) {
    final a = edge['source']!;
    final b = edge['target']!;
    if (labels[a] == labels[b]) {
      final group = groups[indices[labels[a]]!];
      group['internalWeight'] =
          (group['internalWeight']! as int) + edge['count']!;
    }
  }
  double? value;
  if (m > 0) {
    var sum = 0.0;
    for (final group in groups) {
      final degree = group['weightedDegree']! as int;
      final internal = group['internalWeight']! as int;
      final fraction = degree / (2 * m);
      final term = internal / m - resolution * fraction * fraction;
      group['contribution'] = term;
      sum += term;
    }
    value = sum;
  }
  return (value, groups);
}

/// Count-weighted undirected modularity for an explicit node partition.
Map<String, Object?> cooccurrenceModularity(
  List<String> units,
  int window,
  List<int> labels, [
  num resolution = 1.0,
]) {
  final res = _validateResolution(resolution);
  final report = cooccurrenceDegrees(units, window);
  final graph = report['graph']! as Map<String, Object?>;
  final graphNodes = graph['nodes']! as List<Map<String, Object>>;
  if (labels.length != graphNodes.length) {
    throw ArgumentError('One community label is required for each node');
  }
  if (labels.any((x) => x < 0 || x > 9007199254740991)) {
    throw RangeError('Community labels must be nonnegative safe integers');
  }
  final m = graph['totalPairs']! as int;
  if (m > 9007199254740991 ~/ 2) {
    throw RangeError('Twice the graph weight exceeds the safe integer limit');
  }
  final stats = report['nodes']! as List<Map<String, int>>;
  final degrees = stats.map((s) => s['weightedDegree']!).toList();
  final edges = graph['edges']! as List<Map<String, int>>;
  final (value, groups) = _modularityFromGraph(edges, degrees, m, labels, res);
  return {
    'kind': m > 0 ? 'observed' : 'unavailable',
    'value': value,
    'reason': m > 0 ? null : 'Graph has no edge weight',
    'graph': graph,
    'totalEdgeWeight': m,
    'resolution': res,
    'communities': groups,
    'selfLoopDegreeContribution': 2
  };
}

/// Deterministic one-level positive modularity moves; aggregation is excluded.
(List<int>, int, int, bool) _weightedLocalMove(
  int n,
  List<Map<String, int>> edges,
  int m,
  int maxPasses, [
  double resolution = 1.0,
]) {
  final labels = List<int>.generate(n, (i) => i);
  final degrees = List<int>.filled(n, 0);
  for (final edge in edges) {
    degrees[edge['source']!] += edge['count']!;
    degrees[edge['target']!] += edge['count']!;
  }
  final volumes = List<int>.of(degrees);
  final adjacency = List.generate(n, (_) => <(int, int)>[]);
  for (final edge in edges) {
    final a = edge['source']!;
    final b = edge['target']!;
    final w = edge['count']!;
    if (a != b) {
      adjacency[a].add((b, w));
      adjacency[b].add((a, w));
    }
  }
  var passes = 0;
  var moves = 0;
  var converged = m == 0;
  final exactUnitRes = resolution == 1.0;
  while (m > 0 && passes < maxPasses) {
    var moved = false;
    for (var node = 0; node < n; node++) {
      final source = labels[node];
      final weights = <int, int>{};
      for (final (neighbor, weight) in adjacency[node]) {
        final target = labels[neighbor];
        weights[target] = (weights[target] ?? 0) + weight;
      }
      final own = weights[source] ?? 0;
      var best = source;
      var bestGain = exactUnitRes ? 0.0 : 1e-12;
      final candidates = weights.keys.toList()..sort();
      for (final target in candidates) {
        if (target == source) continue;
        final gain = exactUnitRes
            ? (2 * m * (weights[target]! - own) -
                    degrees[node] *
                        (volumes[target] - volumes[source] + degrees[node]))
                .toDouble()
            : 2.0 * m * (weights[target]! - own) -
                resolution *
                    degrees[node] *
                    (volumes[target] - volumes[source] + degrees[node]);
        if (gain > bestGain) {
          best = target;
          bestGain = gain;
        }
      }
      if (best != source) {
        if (moves == 9007199254740991) {
          throw RangeError('Move count exceeds the safe integer limit');
        }
        labels[node] = best;
        volumes[source] -= degrees[node];
        volumes[best] += degrees[node];
        moves++;
        moved = true;
      }
    }
    passes++;
    if (!moved) {
      converged = true;
      break;
    }
  }
  return (labels, passes, moves, converged);
}

Map<String, Object?> cooccurrenceLocalMove(
  List<String> units,
  int window,
  int maxPasses, [
  num resolution = 1.0,
]) {
  final res = _validateResolution(resolution);
  if (maxPasses <= 0 || maxPasses > 9007199254740991) {
    throw RangeError('max_passes must be a positive safe integer');
  }
  final report = cooccurrenceDegrees(units, window);
  final graph = report['graph']! as Map<String, Object?>;
  final m = graph['totalPairs']! as int;
  if (m > 33554431) {
    throw RangeError('Graph edge weight exceeds the exact-gain limit');
  }
  final n = (graph['nodes']! as List<Map<String, Object>>).length;
  final initial = m > 0
      ? cooccurrenceModularity(
          units, window, List<int>.generate(n, (i) => i), res)['value']
      : null;
  final (labels, passes, moves, converged) = _weightedLocalMove(
      n, graph['edges']! as List<Map<String, int>>, m, maxPasses, res);
  final finalScore = m > 0
      ? cooccurrenceModularity(units, window, labels, res)['value']
      : null;
  return {
    'kind': m > 0 ? 'observed' : 'unavailable',
    'reason': m > 0 ? null : 'Graph has no edge weight',
    'graph': graph,
    'partition': labels,
    'passes': passes,
    'moveCount': moves,
    'converged': converged,
    'maxPasses': maxPasses,
    'resolution': res,
    'initialModularity': initial,
    'finalModularity': finalScore,
    'maxTotalEdgeWeight': 33554431,
    'phase': 'local move only'
  };
}

/// Contract a supplied partition; edge weights and loops are retained.
Map<String, Object?> cooccurrenceAggregate(
    List<String> units, int window, List<int> labels) {
  final scored = cooccurrenceModularity(units, window, labels);
  final graph = scored['graph']! as Map<String, Object?>;
  final graphNodes = graph['nodes']! as List<Map<String, Object>>;
  final graphEdges = graph['edges']! as List<Map<String, int>>;
  final mapping = <int, int>{};
  final nodes = <Map<String, Object>>[];
  final nodeToAggregate = <int>[];
  for (var original = 0; original < labels.length; original++) {
    final label = labels[original];
    if (!mapping.containsKey(label)) {
      mapping[label] = nodes.length;
      nodes.add({
        'id': nodes.length,
        'label': label,
        'memberNodeIds': <int>[],
        'tokenCount': 0
      });
    }
    final index = mapping[label]!;
    nodeToAggregate.add(index);
    (nodes[index]['memberNodeIds']! as List<int>).add(original);
    nodes[index]['tokenCount'] = (nodes[index]['tokenCount']! as int) +
        (graphNodes[original]['count']! as int);
  }
  final edgeIds = <(int, int), int>{};
  final edges = <Map<String, int>>[];
  for (final edge in graphEdges) {
    final a = nodeToAggregate[edge['source']!];
    final b = nodeToAggregate[edge['target']!];
    final low = math.min(a, b);
    final high = math.max(a, b);
    final key = (low, high);
    if (!edgeIds.containsKey(key)) {
      edgeIds[key] = edges.length;
      edges.add({'source': low, 'target': high, 'count': 0});
    }
    final aggregate = edges[edgeIds[key]!];
    aggregate['count'] = aggregate['count']! + edge['count']!;
  }
  return {
    'kind': 'observed',
    'graph': graph,
    'nodes': nodes,
    'edges': edges,
    'nodeToAggregate': nodeToAggregate,
    'totalPairs': graph['totalPairs'],
    'partitionModularity': scored['value'],
    'directed': false
  };
}

(List<int>, List<Map<String, Object>>, bool, double?, double?) _runLouvainCore(
  int nodeCount,
  List<Map<String, int>> initialEdges,
  int m,
  int maxPasses,
  int maxLevels,
  double res,
) {
  final degrees = List<int>.filled(nodeCount, 0);
  for (final edge in initialEdges) {
    degrees[edge['source']!] += edge['count']!;
    degrees[edge['target']!] += edge['count']!;
  }
  var n = nodeCount;
  var partition = List<int>.generate(nodeCount, (i) => i);
  var edges = initialEdges;
  final initial = m > 0
      ? _modularityFromGraph(initialEdges, degrees, m, partition, res).$1
      : null;
  final levels = <Map<String, Object>>[];
  var converged = m == 0;
  for (var level = 0; m > 0 && level < maxLevels; level++) {
    final (labels, passes, moves, done) =
        _weightedLocalMove(n, edges, m, maxPasses, res);
    final ids = <int, int>{};
    final mapping = labels
        .map((label) => ids.putIfAbsent(label, () => ids.length))
        .toList();
    final groups = ids.length;
    levels.add({
      'nodeCount': n,
      'edgeCount': edges.length,
      'passes': passes,
      'moveCount': moves,
      'converged': done,
      'communityCount': groups,
      'nodeToCommunity': mapping
    });
    partition = partition.map((i) => mapping[i]).toList();
    if (!done) break;
    if (groups == n) {
      converged = true;
      break;
    }
    final merged = <(int, int), Map<String, int>>{};
    for (final edge in edges) {
      final x = mapping[edge['source']!];
      final y = mapping[edge['target']!];
      final a = x < y ? x : y;
      final b = x < y ? y : x;
      final key = (a, b);
      final item =
          merged.putIfAbsent(key, () => {'source': a, 'target': b, 'count': 0});
      item['count'] = item['count']! + edge['count']!;
    }
    edges = merged.values.toList();
    n = groups;
  }
  final finalScore = m > 0
      ? _modularityFromGraph(initialEdges, degrees, m, partition, res).$1
      : null;
  return (partition, levels, converged, initial, finalScore);
}

Map<String, Object?> cooccurrenceLouvain(
  List<String> units,
  int window,
  int maxPasses,
  int maxLevels, [
  num resolution = 1.0,
]) {
  final res = _validateResolution(resolution);
  if (maxPasses <= 0 ||
      maxPasses > 9007199254740991 ||
      maxLevels <= 0 ||
      maxLevels > 9007199254740991) {
    throw RangeError('Limits must be positive safe integers');
  }
  final graph = cooccurrenceGraph(units, window);
  final m = graph['totalPairs']! as int;
  if (m > 33554431) {
    throw RangeError('Graph edge weight exceeds the exact-gain limit');
  }
  final n = (graph['nodes']! as List<Map<String, Object>>).length;
  final (partition, levels, converged, initial, finalScore) = _runLouvainCore(
    n,
    graph['edges']! as List<Map<String, int>>,
    m,
    maxPasses,
    maxLevels,
    res,
  );
  return {
    'kind': m > 0 ? 'observed' : 'unavailable',
    'reason': m > 0 ? null : 'Graph has no edge weight',
    'graph': graph,
    'partition': partition,
    'levels': levels,
    'converged': converged,
    'maxPasses': maxPasses,
    'maxLevels': maxLevels,
    'resolution': res,
    'initialModularity': initial,
    'finalModularity': finalScore,
    'maxTotalEdgeWeight': 33554431,
    'phase': 'multilevel'
  };
}

class _CoocLecuyerRng {
  _CoocLecuyerRng(int seed)
      : s1 = seed,
        s2 = (seed % 2147483398) + 1;

  int s1;
  int s2;

  int nextInt() {
    final k1 = s1 ~/ 53668;
    s1 = 40014 * (s1 - k1 * 53668) - k1 * 12211;
    if (s1 < 0) s1 += 2147483563;
    final k2 = s2 ~/ 52774;
    s2 = 40692 * (s2 - k2 * 52774) - k2 * 3791;
    if (s2 < 0) s2 += 2147483399;
    var z = s1 - s2;
    if (z < 1) z += 2147483562;
    return z - 1;
  }

  int nextBelow(int bound) {
    final limit = 2147483562 - (2147483562 % bound);
    while (true) {
      final value = nextInt();
      if (value < limit) return value % bound;
    }
  }
}

/// Compare multilevel Louvain modularity against a deterministic matched null ensemble.
Map<String, Object?> cooccurrenceLouvainNullComparison(
  List<String> units,
  int window,
  int maxPasses,
  int maxLevels, {
  num resolution = 1.0,
  int nullIterations = 99,
  int seed = 1,
  String nullModel = 'configuration-model',
}) {
  if (nullIterations < 1 || nullIterations > 10000) {
    throw RangeError('nullIterations must be an integer in [1, 10000]');
  }
  if (seed < 1 || seed > 2147483562) {
    throw RangeError('seed must be an integer in [1, 2147483562]');
  }
  if (nullModel != 'configuration-model' &&
      nullModel != 'sequence-permutation') {
    throw ArgumentError(
        "nullModel must be 'configuration-model' or 'sequence-permutation'");
  }
  final observed =
      cooccurrenceLouvain(units, window, maxPasses, maxLevels, resolution);
  final res = observed['resolution']! as double;
  final base = <String, Object?>{
    'observed': observed,
    'resolution': res,
    'nullModel': nullModel,
    'nullIterations': nullIterations,
    'seed': seed,
    'pValueFormula': '(extremeCount + 1) / (nullIterations + 1)',
  };
  if (observed['kind'] != 'observed') {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': observed['reason'],
      'observedModularity': null,
      'nullMeanModularity': null,
      'nullSdModularity': null,
      'excessModularity': null,
      'zScore': null,
      'extremeCount': 0,
      'empiricalPValue': null,
      'nullModularities': <double>[],
    };
  }

  final rng = _CoocLecuyerRng(seed);
  final nullQs = <double>[];
  final graph = observed['graph']! as Map<String, Object?>;
  final m = graph['totalPairs']! as int;
  final n = (graph['nodes']! as List<Map<String, Object>>).length;

  if (nullModel == 'configuration-model') {
    final degrees = List<int>.filled(n, 0);
    for (final edge in graph['edges']! as List<Map<String, int>>) {
      degrees[edge['source']!] += edge['count']!;
      degrees[edge['target']!] += edge['count']!;
    }
    final baseStubs = <int>[];
    for (var nodeId = 0; nodeId < n; nodeId++) {
      for (var c = 0; c < degrees[nodeId]; c++) {
        baseStubs.add(nodeId);
      }
    }
    for (var it = 0; it < nullIterations; it++) {
      final stubs = List<int>.of(baseStubs);
      for (var idx = stubs.length - 1; idx > 0; idx--) {
        final j = rng.nextBelow(idx + 1);
        final tmp = stubs[idx];
        stubs[idx] = stubs[j];
        stubs[j] = tmp;
      }
      final merged = <(int, int), Map<String, int>>{};
      for (var k = 0; k < stubs.length; k += 2) {
        final u = stubs[k];
        final v = stubs[k + 1];
        final a = u < v ? u : v;
        final b = u < v ? v : u;
        final key = (a, b);
        final item = merged.putIfAbsent(
            key, () => {'source': a, 'target': b, 'count': 0});
        item['count'] = item['count']! + 1;
      }
      final (_, _, _, _, qVal) = _runLouvainCore(
        n,
        merged.values.toList(),
        m,
        maxPasses,
        maxLevels,
        res,
      );
      nullQs.add(qVal!);
    }
  } else {
    for (var it = 0; it < nullIterations; it++) {
      final perm = List<String>.of(units);
      for (var idx = perm.length - 1; idx > 0; idx--) {
        final j = rng.nextBelow(idx + 1);
        final tmp = perm[idx];
        perm[idx] = perm[j];
        perm[j] = tmp;
      }
      final nullRes =
          cooccurrenceLouvain(perm, window, maxPasses, maxLevels, res);
      nullQs.add(nullRes['finalModularity']! as double);
    }
  }

  final obsQ = observed['finalModularity']! as double;
  final nullMean = nullQs.reduce((a, b) => a + b) / nullIterations;
  final excess = obsQ - nullMean;
  double? nullSd;
  if (nullIterations >= 2) {
    final origin = nullQs[0];
    final shiftMean =
        nullQs.fold<double>(0, (a, q) => a + (q - origin)) / nullIterations;
    final ss = nullQs.fold<double>(0, (a, q) {
      final d = q - origin - shiftMean;
      return a + d * d;
    });
    nullSd = math.sqrt(ss / (nullIterations - 1));
  }
  final zScore =
      (nullSd != null && nullSd > 0.0) ? (obsQ - nullMean) / nullSd : null;
  final extreme = nullQs.where((q) => q >= obsQ - 1e-12).length;
  final pValue = (extreme + 1) / (nullIterations + 1);
  return {
    ...base,
    'kind': 'observed',
    'value': excess,
    'reason': null,
    'observedModularity': obsQ,
    'nullMeanModularity': nullMean,
    'nullSdModularity': nullSd,
    'excessModularity': excess,
    'zScore': zScore,
    'extremeCount': extreme,
    'empiricalPValue': pValue,
    'nullModularities': nullQs,
  };
}
