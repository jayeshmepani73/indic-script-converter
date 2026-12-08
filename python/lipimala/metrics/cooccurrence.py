"""Undirected window co-occurrence over caller-supplied string units."""

from ..text_inspection import inspect_unicode_scalars


def cooccurrence_graph(units: list[str], window: int) -> dict:
    """Count each pair of positions i < j with j - i <= window once.

    Vertex IDs follow first appearance; self-loops count position pairs, not
    individual tokens. No tokenization or Unicode normalization is performed.
    """
    if not isinstance(units, list) or any(not isinstance(u, str) for u in units):
        raise TypeError('Expected a list of strings')
    if any(inspect_unicode_scalars(u)['scalarStatus'] != 'observed' for u in units):
        raise ValueError('Tokens must contain valid Unicode scalars')
    if type(window) is not int or window <= 0 or window > 9007199254740991:
        raise ValueError('Window must be a positive safe integer')
    node_ids = {}
    nodes = []
    ids = []
    for token in units:
        if token not in node_ids:
            node_ids[token] = len(nodes)
            nodes.append({'id': len(nodes), 'unit': token, 'count': 0})
        index = node_ids[token]
        nodes[index]['count'] += 1
        ids.append(index)
    edge_ids = {}
    edges = []
    total = 0
    for i, source in enumerate(ids):
        for j in range(i + 1, min(len(ids), i + window + 1)):
            target = ids[j]
            key = (min(source, target), max(source, target))
            if total == 9007199254740991:
                raise ValueError('Pair count exceeds the safe integer limit')
            if key not in edge_ids:
                edge_ids[key] = len(edges)
                edges.append({'source': key[0], 'target': key[1], 'count': 0})
            edges[edge_ids[key]]['count'] += 1
            total += 1
    return {
        'kind': 'observed',
        'unit': 'caller-supplied string',
        'directed': False,
        'window': window,
        'tokenCount': len(units),
        'totalPairs': total,
        'nodes': nodes,
        'edges': edges,
    }


def cooccurrence_degrees(units: list[str], window: int) -> dict:
    """Report undirected degree and count-weighted degree, counting loops twice."""
    graph = cooccurrence_graph(units, window)
    stats = [{'id': node['id'], 'degree': 0, 'weightedDegree': 0} for node in graph['nodes']]
    limit = 9007199254740991
    for edge in graph['edges']:
        for index in (edge['source'], edge['target']):
            stat = stats[index]
            if stat['degree'] == limit or stat['weightedDegree'] > limit - edge['count']:
                raise ValueError('Degree exceeds the safe integer limit')
            stat['degree'] += 1
            stat['weightedDegree'] += edge['count']
    return {'kind': 'observed', 'graph': graph, 'nodes': stats, 'selfLoopContribution': 2}


def cooccurrence_clustering(units: list[str], window: int) -> dict:
    """Unweighted local clustering; self-loops are excluded from neighbors."""
    from itertools import combinations

    graph = cooccurrence_graph(units, window)
    neighbors = [set() for _ in graph['nodes']]
    for edge in graph['edges']:
        a, b = edge['source'], edge['target']
        if a != b:
            neighbors[a].add(b)
            neighbors[b].add(a)
    nodes = []
    for index, ns in enumerate(neighbors):
        degree = len(ns)
        possible = degree * (degree - 1) // 2
        if possible > 9007199254740991:
            raise ValueError('Neighbor-pair count exceeds the safe integer limit')
        closed = sum(b in neighbors[a] for a, b in combinations(ns, 2))
        nodes.append(
            {
                'id': index,
                'kind': 'observed' if possible else 'unavailable',
                'value': closed / possible if possible else None,
                'reason': None if possible else 'Fewer than two distinct neighbors',
                'neighborCount': degree,
                'closedPairs': closed,
                'possiblePairs': possible,
            }
        )
    return {
        'kind': 'observed',
        'graph': graph,
        'nodes': nodes,
        'weighting': 'unweighted',
        'selfLoops': 'excluded',
    }


def cooccurrence_pmi(units: list[str], window: int) -> dict:
    """PMI for existing edges using both orientations of each position pair.

    A self-loop contributes two identical oriented events. Missing edges are
    omitted; no smoothing, normalization or corpus boundary inference is done.
    """
    from .pmi import pointwise_mutual_information

    report = cooccurrence_degrees(units, window)
    graph = report['graph']
    pairs = graph['totalPairs']
    if pairs > 9007199254740991 // 2:
        raise ValueError('Oriented pair count exceeds the safe integer limit')
    total = 2 * pairs
    edges = []
    for edge in graph['edges']:
        a, b, count = edge['source'], edge['target'], edge['count']
        joint = count * (2 if a == b else 1)
        pmi = pointwise_mutual_information(
            joint, report['nodes'][a]['weightedDegree'], report['nodes'][b]['weightedDegree'], total
        )
        edges.append({'source': a, 'target': b, 'pairCount': count, 'pmi': pmi})
    return {
        'kind': 'observed' if total else 'unavailable',
        'reason': None if total else 'No co-occurrence pairs',
        'graph': graph,
        'sampleCount': total,
        'orientation': 'both directions',
        'edges': edges,
    }


def _validate_resolution(resolution: float) -> float:
    import math

    if isinstance(resolution, bool) or not isinstance(resolution, (int, float)):
        raise ValueError('resolution must be a positive finite number')
    try:
        res_f = float(resolution)
    except OverflowError as exc:
        raise ValueError('resolution must be a positive finite number') from exc
    if not math.isfinite(res_f) or res_f <= 0.0:
        raise ValueError('resolution must be a positive finite number')
    return res_f


def _modularity_from_graph(
    edges: list[dict], degrees: list[int], m: int, labels: list[int], resolution: float
) -> tuple[float | None, list[dict]]:
    groups = []
    indices = {}
    for node, label in enumerate(labels):
        if label not in indices:
            indices[label] = len(groups)
            groups.append(
                {
                    'label': label,
                    'nodeCount': 0,
                    'internalWeight': 0,
                    'weightedDegree': 0,
                    'contribution': None,
                }
            )
        group = groups[indices[label]]
        group['nodeCount'] += 1
        group['weightedDegree'] += degrees[node]
    for edge in edges:
        if labels[edge['source']] == labels[edge['target']]:
            groups[indices[labels[edge['source']]]]['internalWeight'] += edge['count']
    value = None
    if m:
        value = 0.0
        for group in groups:
            term = (
                group['internalWeight'] / m - resolution * (group['weightedDegree'] / (2 * m)) ** 2
            )
            group['contribution'] = term
            value += term
    return value, groups


def cooccurrence_modularity(
    units: list[str], window: int, labels: list[int], resolution: float = 1.0
) -> dict:
    """Score a caller-supplied partition of the count-weighted graph.

    Labels are nonnegative safe integers in first-appearance node order. A loop
    contributes once to internal weight and twice to weighted degree. No
    communities are detected and no significance claim is made.
    """
    res_f = _validate_resolution(resolution)
    report = cooccurrence_degrees(units, window)
    graph = report['graph']
    if not isinstance(labels, list) or len(labels) != len(graph['nodes']):
        raise ValueError('One community label is required for each node')
    if any(type(x) is not int or x < 0 or x > 9007199254740991 for x in labels):
        raise ValueError('Community labels must be nonnegative safe integers')
    m = graph['totalPairs']
    if m > 9007199254740991 // 2:
        raise ValueError('Twice the graph weight exceeds the safe integer limit')
    degrees = [node['weightedDegree'] for node in report['nodes']]
    value, groups = _modularity_from_graph(graph['edges'], degrees, m, labels, res_f)
    return {
        'kind': 'observed' if m else 'unavailable',
        'value': value,
        'reason': None if m else 'Graph has no edge weight',
        'graph': graph,
        'totalEdgeWeight': m,
        'resolution': res_f,
        'communities': groups,
        'selfLoopDegreeContribution': 2,
    }


def _weighted_local_move(n, edges, m, max_passes, resolution: float = 1.0):
    labels = list(range(n))
    degrees = [0] * n
    for edge in edges:
        degrees[edge['source']] += edge['count']
        degrees[edge['target']] += edge['count']
    volumes = degrees.copy()
    adjacency = [[] for _ in range(n)]
    for edge in edges:
        a, b, w = edge['source'], edge['target'], edge['count']
        if a != b:
            adjacency[a].append((b, w))
            adjacency[b].append((a, w))
    passes = 0
    moves = 0
    converged = m == 0
    exact_unit_res = resolution == 1.0
    while m and passes < max_passes:
        moved = False
        for node in range(n):
            source = labels[node]
            weights = {}
            for neighbor, weight in adjacency[node]:
                target = labels[neighbor]
                weights[target] = weights.get(target, 0) + weight
            own_weight = weights.get(source, 0)
            best, best_gain = source, (0 if exact_unit_res else 1e-12)
            for target in sorted(weights):
                if target == source:
                    continue
                if exact_unit_res:
                    gain = 2 * m * (weights[target] - own_weight) - degrees[node] * (
                        volumes[target] - volumes[source] + degrees[node]
                    )
                else:
                    gain = 2.0 * m * (weights[target] - own_weight) - resolution * degrees[node] * (
                        volumes[target] - volumes[source] + degrees[node]
                    )
                if gain > best_gain:
                    best, best_gain = target, gain
            if best != source:
                if moves == 9007199254740991:
                    raise ValueError('Move count exceeds the safe integer limit')
                labels[node] = best
                volumes[source] -= degrees[node]
                volumes[best] += degrees[node]
                moves += 1
                moved = True
        passes += 1
        if not moved:
            converged = True
            break
    return labels, passes, moves, converged


def cooccurrence_local_move(
    units: list[str], window: int, max_passes: int, resolution: float = 1.0
) -> dict:
    """Deterministic one-level modularity moves; this is not full Louvain.

    Visit nodes by first-appearance ID. Consider neighboring communities in
    ascending ID order; take the greatest strictly positive exact integer gain.
    Ties retain the earliest community ID. Self-loops affect weighted degree,
    but not weights from a node to its own or another community. Aggregation is
    intentionally absent, and a caller-provided pass limit may stop early.
    """
    res_f = _validate_resolution(resolution)
    if type(max_passes) is not int or max_passes <= 0 or max_passes > 9007199254740991:
        raise ValueError('max_passes must be a positive safe integer')
    report = cooccurrence_degrees(units, window)
    graph = report['graph']
    m = graph['totalPairs']
    if m > 33554431:
        raise ValueError('Graph edge weight exceeds the exact-gain limit')
    n = len(graph['nodes'])
    initial_labels = list(range(n))
    initial = (
        cooccurrence_modularity(units, window, initial_labels, resolution=res_f)['value']
        if m
        else None
    )
    labels, passes, moves, converged = _weighted_local_move(n, graph['edges'], m, max_passes, res_f)
    final = cooccurrence_modularity(units, window, labels, resolution=res_f)['value'] if m else None
    return {
        'kind': 'observed' if m else 'unavailable',
        'reason': None if m else 'Graph has no edge weight',
        'graph': graph,
        'partition': labels,
        'passes': passes,
        'moveCount': moves,
        'converged': converged,
        'maxPasses': max_passes,
        'resolution': res_f,
        'initialModularity': initial,
        'finalModularity': final,
        'maxTotalEdgeWeight': 33554431,
        'phase': 'local move only',
    }


def cooccurrence_aggregate(units: list[str], window: int, labels: list[int]) -> dict:
    """Contract a caller-supplied partition, retaining loops and original mapping."""
    scored = cooccurrence_modularity(units, window, labels)
    graph = scored['graph']
    mapping = {}
    nodes = []
    node_to_aggregate = []
    for original, label in enumerate(labels):
        if label not in mapping:
            mapping[label] = len(nodes)
            nodes.append({'id': len(nodes), 'label': label, 'memberNodeIds': [], 'tokenCount': 0})
        index = mapping[label]
        node_to_aggregate.append(index)
        nodes[index]['memberNodeIds'].append(original)
        nodes[index]['tokenCount'] += graph['nodes'][original]['count']
    edge_ids = {}
    edges = []
    for edge in graph['edges']:
        a, b = node_to_aggregate[edge['source']], node_to_aggregate[edge['target']]
        key = (min(a, b), max(a, b))
        if key not in edge_ids:
            edge_ids[key] = len(edges)
            edges.append({'source': key[0], 'target': key[1], 'count': 0})
        edges[edge_ids[key]]['count'] += edge['count']
    return {
        'kind': 'observed',
        'graph': graph,
        'nodes': nodes,
        'edges': edges,
        'nodeToAggregate': node_to_aggregate,
        'totalPairs': graph['totalPairs'],
        'partitionModularity': scored['value'],
        'directed': False,
    }


def _run_louvain_core(
    node_count: int,
    initial_edges: list[dict],
    m: int,
    max_passes: int,
    max_levels: int,
    res_f: float,
) -> tuple[list[int], list[dict], bool, float | None, float | None]:
    degrees = [0] * node_count
    for edge in initial_edges:
        degrees[edge['source']] += edge['count']
        degrees[edge['target']] += edge['count']
    partition = list(range(node_count))
    initial = _modularity_from_graph(initial_edges, degrees, m, partition, res_f)[0] if m else None
    edges = initial_edges
    n = node_count
    levels = []
    converged = not m
    for _ in range(max_levels if m else 0):
        labels, passes, moves, done = _weighted_local_move(n, edges, m, max_passes, res_f)
        ids = {}
        mapping = []
        for label in labels:
            if label not in ids:
                ids[label] = len(ids)
            mapping.append(ids[label])
        groups = len(ids)
        levels.append(
            {
                'nodeCount': n,
                'edgeCount': len(edges),
                'passes': passes,
                'moveCount': moves,
                'converged': done,
                'communityCount': groups,
                'nodeToCommunity': mapping,
            }
        )
        partition = [mapping[i] for i in partition]
        if not done:
            break
        if groups == n:
            converged = True
            break
        merged = {}
        for edge in edges:
            a, b = mapping[edge['source']], mapping[edge['target']]
            pair = (min(a, b), max(a, b))
            merged[pair] = merged.get(pair, 0) + edge['count']
        edges = [{'source': a, 'target': b, 'count': count} for (a, b), count in merged.items()]
        n = groups
    final = _modularity_from_graph(initial_edges, degrees, m, partition, res_f)[0] if m else None
    return partition, levels, converged, initial, final


def cooccurrence_louvain(
    units: list[str],
    window: int,
    max_passes: int,
    max_levels: int,
    resolution: float = 1.0,
) -> dict:
    """Run deterministic multilevel modularity optimisation with explicit resolution and limits."""
    res_f = _validate_resolution(resolution)
    for name, value in (('max_passes', max_passes), ('max_levels', max_levels)):
        if type(value) is not int or value <= 0 or value > 9007199254740991:
            raise ValueError(f'{name} must be a positive safe integer')
    graph = cooccurrence_graph(units, window)
    m = graph['totalPairs']
    if m > 33554431:
        raise ValueError('Graph edge weight exceeds the exact-gain limit')
    n = len(graph['nodes'])
    partition, levels, converged, initial, final = _run_louvain_core(
        n, graph['edges'], m, max_passes, max_levels, res_f
    )
    return {
        'kind': 'observed' if m else 'unavailable',
        'reason': None if m else 'Graph has no edge weight',
        'graph': graph,
        'partition': partition,
        'levels': levels,
        'converged': converged,
        'maxPasses': max_passes,
        'maxLevels': max_levels,
        'resolution': res_f,
        'initialModularity': initial,
        'finalModularity': final,
        'maxTotalEdgeWeight': 33554431,
        'phase': 'multilevel',
    }


def cooccurrence_louvain_null_comparison(
    units: list[str],
    window: int,
    max_passes: int,
    max_levels: int,
    resolution: float = 1.0,
    null_iterations: int = 99,
    seed: int = 1,
    null_model: str = 'configuration-model',
) -> dict:
    """Compare multilevel Louvain modularity against a deterministic matched null ensemble."""
    import math

    from ..validation.inference import _LecuyerRng

    if type(null_iterations) is not int or null_iterations < 1 or null_iterations > 10000:
        raise ValueError('null_iterations must be an integer in [1, 10000]')
    if type(seed) is not int or seed < 1 or seed > 2147483562:
        raise ValueError('seed must be an integer in [1, 2147483562]')
    if not isinstance(null_model, str) or null_model not in (
        'configuration-model',
        'sequence-permutation',
    ):
        raise ValueError("null_model must be 'configuration-model' or 'sequence-permutation'")
    observed = cooccurrence_louvain(units, window, max_passes, max_levels, resolution=resolution)
    res_f = observed['resolution']
    base = {
        'observed': observed,
        'resolution': res_f,
        'nullModel': null_model,
        'nullIterations': null_iterations,
        'seed': seed,
        'pValueFormula': '(extremeCount + 1) / (nullIterations + 1)',
    }
    if observed['kind'] != 'observed':
        return {
            **base,
            'kind': 'unavailable',
            'value': None,
            'reason': observed['reason'],
            'observedModularity': None,
            'nullMeanModularity': None,
            'nullSdModularity': None,
            'excessModularity': None,
            'zScore': None,
            'extremeCount': 0,
            'empiricalPValue': None,
            'nullModularities': [],
        }

    rng = _LecuyerRng(seed)
    null_qs: list[float] = []
    graph = observed['graph']
    m = graph['totalPairs']
    n = len(graph['nodes'])

    if null_model == 'configuration-model':
        degrees = [0] * n
        for edge in graph['edges']:
            degrees[edge['source']] += edge['count']
            degrees[edge['target']] += edge['count']
        base_stubs: list[int] = []
        for node_id, deg in enumerate(degrees):
            base_stubs.extend([node_id] * deg)
        for _ in range(null_iterations):
            stubs = base_stubs.copy()
            for idx in range(len(stubs) - 1, 0, -1):
                j = rng.next_below(idx + 1)
                stubs[idx], stubs[j] = stubs[j], stubs[idx]
            merged: dict[tuple[int, int], int] = {}
            for k in range(0, len(stubs), 2):
                a, b = stubs[k], stubs[k + 1]
                pair = (a, b) if a <= b else (b, a)
                merged[pair] = merged.get(pair, 0) + 1
            null_edges = [{'source': a, 'target': b, 'count': c} for (a, b), c in merged.items()]
            _, _, _, _, q_val = _run_louvain_core(n, null_edges, m, max_passes, max_levels, res_f)
            null_qs.append(float(q_val))
    else:
        for _ in range(null_iterations):
            perm = list(units)
            for idx in range(len(perm) - 1, 0, -1):
                j = rng.next_below(idx + 1)
                perm[idx], perm[j] = perm[j], perm[idx]
            null_res = cooccurrence_louvain(perm, window, max_passes, max_levels, resolution=res_f)
            null_qs.append(float(null_res['finalModularity']))

    obs_q = float(observed['finalModularity'])
    null_mean = sum(null_qs) / null_iterations
    excess = obs_q - null_mean
    if null_iterations >= 2:
        origin = null_qs[0]
        shift_mean = sum(q - origin for q in null_qs) / null_iterations
        ss = sum((q - origin - shift_mean) ** 2 for q in null_qs)
        null_sd: float | None = math.sqrt(ss / (null_iterations - 1))
    else:
        null_sd = None
    z_score = ((obs_q - null_mean) / null_sd) if (null_sd is not None and null_sd > 0.0) else None
    extreme = sum(1 for q in null_qs if q >= obs_q - 1e-12)
    p_value = (extreme + 1) / (null_iterations + 1)
    return {
        **base,
        'kind': 'observed',
        'value': excess,
        'reason': None,
        'observedModularity': obs_q,
        'nullMeanModularity': null_mean,
        'nullSdModularity': null_sd,
        'excessModularity': excess,
        'zScore': z_score,
        'extremeCount': extreme,
        'empiricalPValue': p_value,
        'nullModularities': null_qs,
    }
