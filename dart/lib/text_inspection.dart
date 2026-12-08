import 'dart:convert';

import 'package:unorm_dart/unorm_dart.dart' as unorm;

import 'grapheme_data.dart';

final Map<String, dynamic> _properties =
    jsonDecode(graphemeData) as Map<String, dynamic>;

String? _property(int value, List<dynamic> ranges) {
  var low = 0;
  var high = ranges.length;
  while (low < high) {
    final middle = (low + high) ~/ 2;
    if (((ranges[middle] as List<dynamic>)[0] as int) <= value) {
      low = middle + 1;
    } else {
      high = middle;
    }
  }
  if (low > 0 && value <= ((ranges[low - 1] as List<dynamic>)[1] as int)) {
    return (ranges[low - 1] as List<dynamic>)[2] as String;
  }
  return null;
}

List<int> _graphemeBoundaries(List<int> scalars) {
  if (scalars.isEmpty) return [0];
  final props = scalars
      .map((v) => _property(v, _properties['gcb'] as List<dynamic>) ?? 'Other')
      .toList();
  final indic = scalars
      .map((v) => _property(v, _properties['incb'] as List<dynamic>))
      .toList();
  final pict = scalars
      .map((v) => _property(v, _properties['ep'] as List<dynamic>) != null)
      .toList();
  final boundaries = <int>[0];
  var regionalRun = props[0] == 'Regional_Indicator' ? 1 : 0;
  for (var i = 1; i < scalars.length; i++) {
    final left = props[i - 1];
    final right = props[i];
    var join = false;
    if (left == 'CR' && right == 'LF') {
      join = true;
    } else if (['Control', 'CR', 'LF'].contains(left) ||
        ['Control', 'CR', 'LF'].contains(right)) {
      join = false;
    } else if (left == 'L' && ['L', 'V', 'LV', 'LVT'].contains(right)) {
      join = true;
    } else if (['LV', 'V'].contains(left) && ['V', 'T'].contains(right)) {
      join = true;
    } else if (['LVT', 'T'].contains(left) && right == 'T') {
      join = true;
    } else if (['Extend', 'ZWJ', 'SpacingMark'].contains(right) ||
        left == 'Prepend') {
      join = true;
    } else if (indic[i] == 'Consonant') {
      var j = i - 1;
      while (j >= 0 && indic[j] == 'Extend') {
        j--;
      }
      join = j >= 0 && indic[j] == 'Linker';
    }
    if (!join && pict[i] && left == 'ZWJ') {
      var j = i - 2;
      while (j >= 0 && props[j] == 'Extend') {
        j--;
      }
      join = j >= 0 && pict[j];
    }
    if (!join &&
        left == 'Regional_Indicator' &&
        right == 'Regional_Indicator') {
      join = regionalRun.isOdd;
    }
    if (!join) boundaries.add(i);
    regionalRun = right == 'Regional_Indicator' ? regionalRun + 1 : 0;
  }
  boundaries.add(scalars.length);
  return boundaries;
}

/// Returns the original text and its Unicode scalar values in logical order.
Map<String, Object?> inspectUnicodeScalars(String text) {
  final units = text.codeUnits;
  for (var i = 0; i < units.length; i++) {
    final unit = units[i];
    if (unit >= 0xD800 && unit <= 0xDBFF) {
      if (i + 1 >= units.length ||
          units[i + 1] < 0xDC00 ||
          units[i + 1] > 0xDFFF) {
        return <String, Object?>{
          'original': text,
          'scalarStatus': 'unavailable',
          'scalarCount': null,
          'scalars': null,
        };
      }
      i++;
    } else if (unit >= 0xDC00 && unit <= 0xDFFF) {
      return <String, Object?>{
        'original': text,
        'scalarStatus': 'unavailable',
        'scalarCount': null,
        'scalars': null,
      };
    }
  }
  final scalars = text.runes.toList(growable: false);
  return <String, Object>{
    'original': text,
    'scalarStatus': 'observed',
    'scalarCount': scalars.length,
    'scalars': scalars,
  };
}

/// Counts original Unicode scalars in first-appearance order.
Map<String, Object?> inspectScalarFrequencies(String text) {
  final scalars = inspectUnicodeScalars(text)['scalars'] as List<int>?;
  if (scalars == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'scalarCount': null,
      'frequencies': null
    };
  }
  final counts = <int, int>{};
  for (final scalar in scalars) {
    counts[scalar] = (counts[scalar] ?? 0) + 1;
  }
  return {
    'original': text,
    'status': 'observed',
    'scalarCount': scalars.length,
    'frequencies': counts.entries
        .map((entry) => {'scalar': entry.key, 'count': entry.value})
        .toList()
  };
}

/// Counts U+000A-separated fields, preserving the final empty field.
Map<String, Object?> inspectLfLines(String text) {
  final scalars = inspectUnicodeScalars(text)['scalars'] as List<int>?;
  if (scalars == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'lineCount': null,
      'lfCount': null,
      'separator': 'U+000A'
    };
  }
  var lfCount = 0;
  for (final scalar in scalars) {
    if (scalar == 10) {
      lfCount++;
    }
  }
  return {
    'original': text,
    'status': 'observed',
    'lineCount': lfCount + 1,
    'lfCount': lfCount,
    'separator': 'U+000A'
  };
}

/// Inspects Unicode 18.0 extended grapheme clusters in the original text.
Map<String, Object?> inspectGraphemes(String text) {
  final scalars = inspectUnicodeScalars(text)['scalars'] as List<int>?;
  if (scalars == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'count': null,
      'boundaries': null,
      'clusters': null,
    };
  }
  final boundaries = _graphemeBoundaries(scalars);
  final clusters = <String>[];
  for (var i = 0; i + 1 < boundaries.length; i++) {
    clusters.add(
      String.fromCharCodes(scalars.sublist(boundaries[i], boundaries[i + 1])),
    );
  }
  return {
    'original': text,
    'status': 'observed',
    'count': clusters.length,
    'boundaries': boundaries,
    'clusters': clusters,
  };
}

/// Counts original extended grapheme clusters in first-appearance order.
Map<String, Object?> inspectGraphemeFrequencies(String text) {
  final clusters = inspectGraphemes(text)['clusters'] as List<String>?;
  if (clusters == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'graphemeCount': null,
      'frequencies': null
    };
  }
  final counts = <String, int>{};
  for (final cluster in clusters) {
    counts[cluster] = (counts[cluster] ?? 0) + 1;
  }
  return {
    'original': text,
    'status': 'observed',
    'graphemeCount': clusters.length,
    'frequencies': counts.entries
        .map((entry) => {'grapheme': entry.key, 'count': entry.value})
        .toList()
  };
}

double _deterministicLog2(double probability) {
  var x = probability;
  var exponent = 0;
  while (x < 1) {
    x *= 2;
    exponent--;
  }
  final y = (x - 1) / (x + 1);
  final square = y * y;
  var term = y;
  var series = 0.0;
  for (var i = 0; i < 32; i++) {
    series += term / (2 * i + 1);
    term *= square;
  }
  return exponent + (2 * series) * 1.4426950408889634;
}

/// Measures type-token ratio and unigram entropy over caller-supplied tokens.
Map<String, Object?> inspectTokenStatistics(List<String> tokens) {
  final original = List<String>.of(tokens);
  final frequencies = <String, int>{};
  for (final token in original) {
    frequencies[token] = (frequencies[token] ?? 0) + 1;
  }
  final tokenCount = original.length;
  final typeCount = frequencies.length;
  if (tokenCount == 0) {
    return {
      'original': original,
      'tokenCount': 0,
      'typeCount': 0,
      'status': 'unavailable',
      'typeTokenRatio': null,
      'entropyBits': null,
      'hapaxCount': 0,
      'dislegomenaCount': 0,
      'hapaxTypeRatio': null,
      'hapaxTokenRatio': null,
      'dislegomenaTypeRatio': null,
      'yuleK': null,
      'simpsonConcentration': null,
      'simpsonDiversity': null,
    };
  }
  var entropy = 0.0;
  var hapaxCount = 0;
  var dislegomenaCount = 0;
  var frequencySquares = 0;
  for (final frequency in frequencies.values) {
    final probability = frequency / tokenCount;
    entropy -= probability * _deterministicLog2(probability);
    if (frequency == 1) hapaxCount++;
    if (frequency == 2) dislegomenaCount++;
    frequencySquares += frequency * frequency;
  }
  final concentration = tokenCount > 1
      ? (frequencySquares - tokenCount) / (tokenCount * (tokenCount - 1))
      : null;
  return {
    'original': original,
    'tokenCount': tokenCount,
    'typeCount': typeCount,
    'status': 'observed',
    'typeTokenRatio': typeCount / tokenCount,
    'entropyBits': entropy,
    'hapaxCount': hapaxCount,
    'dislegomenaCount': dislegomenaCount,
    'hapaxTypeRatio': hapaxCount / typeCount,
    'hapaxTokenRatio': hapaxCount / tokenCount,
    'dislegomenaTypeRatio': dislegomenaCount / typeCount,
    'yuleK':
        10000 * (frequencySquares - tokenCount) / (tokenCount * tokenCount),
    'simpsonConcentration': concentration,
    'simpsonDiversity': concentration == null ? null : 1 - concentration,
  };
}

/// Calculates moving-average type-token ratio for a selected window.
Map<String, Object?> inspectMovingAverageTtr(
  List<String> tokens,
  int windowSize,
) {
  if (windowSize <= 0 || windowSize > 9007199254740991) {
    throw RangeError('Window size must be a positive safe integer');
  }
  final original = List<String>.of(tokens);
  if (original.length < windowSize) {
    return {
      'original': original,
      'windowSize': windowSize,
      'windowCount': 0,
      'status': 'unavailable',
      'movingAverageTtr': null,
    };
  }
  final counts = <String, int>{};
  for (var i = 0; i < windowSize; i++) {
    counts[original[i]] = (counts[original[i]] ?? 0) + 1;
  }
  var total = counts.length / windowSize;
  final windowCount = original.length - windowSize + 1;
  for (var i = windowSize; i < original.length; i++) {
    final outgoing = original[i - windowSize];
    final remaining = counts[outgoing]! - 1;
    if (remaining == 0) {
      counts.remove(outgoing);
    } else {
      counts[outgoing] = remaining;
    }
    final incoming = original[i];
    counts[incoming] = (counts[incoming] ?? 0) + 1;
    total += counts.length / windowSize;
  }
  return {
    'original': original,
    'windowSize': windowSize,
    'windowCount': windowCount,
    'status': 'observed',
    'movingAverageTtr': total / windowCount,
  };
}

/// Validate a caller-supplied visible monotonic scalar-interval partition.
Map<String, Object?> validateScalarSpanPartition(
    String source, String target, List<List<int>> spans) {
  for (final span in spans) {
    if (span.length != 4) {
      throw ArgumentError('Each span must contain four offsets');
    }
    if (span.any((x) => x < 0 || x > 9007199254740991)) {
      throw RangeError('Offsets must be nonnegative safe integers');
    }
  }
  final s = inspectUnicodeScalars(source)['scalarCount'] as int?;
  final t = inspectUnicodeScalars(target)['scalarCount'] as int?;
  final base = <String, Object?>{
    'source': source,
    'target': target,
    'sourceScalarCount': s,
    'targetScalarCount': t,
    'spanCount': spans.length,
    'coordinateUnit': 'Unicode scalar',
    'interval': 'half-open'
  };
  if (s == null || t == null) {
    return {
      ...base,
      'kind': 'unavailable',
      'valid': null,
      'issue': {'code': 'invalid-scalar-input', 'index': null}
    };
  }
  var sourcePos = 0;
  var targetPos = 0;
  Map<String, Object?>? issue;
  for (var i = 0; i < spans.length; i++) {
    final span = spans[i];
    final ss = span[0];
    final se = span[1];
    final ts = span[2];
    final te = span[3];
    final code = ss != sourcePos || ts != targetPos
        ? 'noncontiguous'
        : se < ss || te < ts
            ? 'reversed'
            : se > s || te > t
                ? 'out-of-bounds'
                : ss == se && ts == te
                    ? 'empty-span'
                    : null;
    if (code != null) {
      issue = {'code': code, 'index': i};
      break;
    }
    sourcePos = se;
    targetPos = te;
  }
  if (issue == null && (sourcePos != s || targetPos != t)) {
    issue = {'code': 'incomplete', 'index': null};
  }
  return {...base, 'kind': 'observed', 'valid': issue == null, 'issue': issue};
}

/// Conservatively project a nonempty scalar interval through supplied groups.
Map<String, Object?> projectScalarSpan(
    String source, String target, List<List<int>> spans, int start, int end,
    [String direction = 'forward']) {
  if (!['forward', 'reverse'].contains(direction)) {
    throw ArgumentError('Unknown projection direction');
  }
  if (start < 0 || end <= start || end > 9007199254740991) {
    throw RangeError('Expected a nonempty nonnegative safe-integer interval');
  }
  final partition = validateScalarSpanPartition(source, target, spans);
  final base = <String, Object?>{
    'direction': direction,
    'inputInterval': [start, end],
    'coordinateUnit': 'Unicode scalar',
    'interval': 'half-open',
    'boundaryPolicy': 'exclude boundary insertions'
  };
  if (partition['kind'] != 'observed' || partition['valid'] != true) {
    return {
      ...base,
      'kind': 'unavailable',
      'reason': 'Partition is unavailable or invalid',
      'issue': partition['issue'],
      'outputInterval': null,
      'spanIndices': null
    };
  }
  final count = (direction == 'forward'
      ? partition['sourceScalarCount']
      : partition['targetScalarCount'])! as int;
  if (end > count) throw RangeError('Interval exceeds input scalar count');
  final groups = direction == 'forward'
      ? spans
      : spans.map((x) => <int>[x[2], x[3], x[0], x[1]]).toList();
  final selected = <int>[];
  for (var i = 0; i < groups.length; i++) {
    final g = groups[i];
    if (g[0] < end && g[1] > start && g[0] < g[1]) {
      selected.add(i);
    }
  }
  final first = selected.first;
  final last = selected.last;
  final partial = start > groups[first][0] || end < groups[last][1];
  return {
    ...base,
    'kind': partial ? 'uncertain' : 'observed',
    'reason': partial ? 'Input interval cuts through a supplied span' : null,
    'issue': null,
    'outputInterval': [groups[first][2], groups[last][3]],
    'spanIndices': List<int>.generate(last - first + 1, (i) => first + i)
  };
}

/// Counts words, sentences, LF lines, graphemes, and Unicode scalars deterministically.
Map<String, Object?> inspectTextCounts(String text) {
  final scalarRes = inspectUnicodeScalars(text);
  if (scalarRes['scalars'] == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'scalarCount': null,
      'graphemeCount': null,
      'wordCount': null,
      'sentenceCount': null,
      'lineCount': null,
      'nonEmptyLineCount': null,
      'wordBoundaryPolicy': 'whitespace-delimited-nonempty',
      'sentenceTerminatorPolicy': 'ascii-and-indic-danda-terminators',
    };
  }
  final graphemeRes = inspectGraphemes(text);
  final lfRes = inspectLfLines(text);
  final trimmed = text.trim();
  final words = trimmed.isEmpty ? <String>[] : trimmed.split(RegExp(r'\s+'));
  const terminators = <int>{0x2E, 0x21, 0x3F, 0x0964, 0x0965};
  var sentences = 0;
  var inSentence = false;
  for (final cp in text.runes) {
    if (terminators.contains(cp)) {
      if (inSentence) {
        sentences++;
        inSentence = false;
      }
    } else if (!_isWhitespaceCp(cp)) {
      inSentence = true;
    }
  }
  if (inSentence) sentences++;
  final nonEmptyLines =
      text.split('\n').where((line) => line.trim().isNotEmpty).length;
  return {
    'original': text,
    'status': 'observed',
    'scalarCount': scalarRes['scalarCount'],
    'graphemeCount': graphemeRes['count'],
    'wordCount': words.length,
    'sentenceCount': sentences,
    'lineCount': lfRes['lineCount'],
    'nonEmptyLineCount': nonEmptyLines,
    'wordBoundaryPolicy': 'whitespace-delimited-nonempty',
    'sentenceTerminatorPolicy': 'ascii-and-indic-danda-terminators',
  };
}

bool _isWhitespaceCp(int cp) =>
    cp == 0x09 ||
    cp == 0x0A ||
    cp == 0x0B ||
    cp == 0x0C ||
    cp == 0x0D ||
    cp == 0x20 ||
    cp == 0x85 ||
    cp == 0xA0 ||
    cp == 0x1680 ||
    (cp >= 0x2000 && cp <= 0x200A) ||
    cp == 0x2028 ||
    cp == 0x2029 ||
    cp == 0x202F ||
    cp == 0x205F ||
    cp == 0x3000;

/// Associatively composes two valid monotonic scalar-span partitions (A->B and B->C).
Map<String, Object?> composeScalarSpans(
  String firstSource,
  String firstTarget,
  List<List<int>> firstSpans,
  String secondTarget,
  List<List<int>> secondSpans,
) {
  final first =
      validateScalarSpanPartition(firstSource, firstTarget, firstSpans);
  final second =
      validateScalarSpanPartition(firstTarget, secondTarget, secondSpans);
  final base = <String, Object?>{
    'source': firstSource,
    'intermediate': firstTarget,
    'target': secondTarget,
    'sourceScalarCount': first['sourceScalarCount'],
    'targetScalarCount': second['targetScalarCount'],
    'coordinateUnit': 'Unicode scalar',
    'interval': 'half-open',
  };
  if (first['kind'] != 'observed' || first['valid'] != true) {
    return {
      ...base,
      'kind': 'unavailable',
      'reason': 'First partition is unavailable or invalid',
      'issue': first['issue'],
      'spanCount': null,
      'spans': null,
    };
  }
  if (second['kind'] != 'observed' || second['valid'] != true) {
    return {
      ...base,
      'kind': 'unavailable',
      'reason': 'Second partition is unavailable or invalid',
      'issue': second['issue'],
      'spanCount': null,
      'spans': null,
    };
  }
  final composed = <List<int>>[];
  var i = 0;
  var j = 0;
  final n1 = firstSpans.length;
  final n2 = secondSpans.length;
  var aPos = 0;
  var cPos = 0;
  while (i < n1 || j < n2) {
    if (i < n1 && firstSpans[i][2] == firstSpans[i][3]) {
      final a0 = firstSpans[i][0];
      final a1 = firstSpans[i][1];
      composed.add([a0, a1, cPos, cPos]);
      aPos = a1;
      i += 1;
      continue;
    }
    if (j < n2 && secondSpans[j][0] == secondSpans[j][1]) {
      final c0 = secondSpans[j][2];
      final c1 = secondSpans[j][3];
      composed.add([aPos, aPos, c0, c1]);
      cPos = c1;
      j += 1;
      continue;
    }
    final a0 = firstSpans[i][0];
    var a1 = firstSpans[i][1];
    var b1End = firstSpans[i][3];
    var b2End = secondSpans[j][1];
    final c0 = secondSpans[j][2];
    var c1 = secondSpans[j][3];
    i += 1;
    j += 1;
    while (b1End != b2End) {
      if (b1End < b2End) {
        a1 = firstSpans[i][1];
        b1End = firstSpans[i][3];
        i += 1;
      } else {
        b2End = secondSpans[j][1];
        c1 = secondSpans[j][3];
        j += 1;
      }
    }
    composed.add([a0, a1, c0, c1]);
    aPos = a1;
    cPos = c1;
  }
  return {
    ...base,
    'kind': 'observed',
    'reason': null,
    'issue': null,
    'spanCount': composed.length,
    'spans': composed,
  };
}

const Set<int> _devanagariNuqtaExclusions = <int>{
  0x0929,
  0x0931,
  0x0934,
  0x0958,
  0x0959,
  0x095A,
  0x095B,
  0x095C,
  0x095D,
  0x095E,
  0x095F,
};

/// Retains original diplomatic text alongside canonical UAX #15 form and scalar spans.
Map<String, Object?> inspectNormalizationLayers(String text,
    [String form = 'NFC']) {
  final normForm = form.toUpperCase();
  if (normForm != 'NFC' && normForm != 'NFD') {
    throw ArgumentError("Normalization form must be 'NFC' or 'NFD'");
  }
  final scalarRes = inspectUnicodeScalars(text);
  final origScalars = scalarRes['scalars'] as List<int>?;
  if (origScalars == null) {
    return {
      'original': text,
      'normalized': null,
      'form': normForm,
      'status': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'unicodeVersion': '18.0.0',
      'changed': null,
      'isCompatibilityForm': false,
      'hasDevanagariNuqtaExclusion': null,
      'sourceScalarCount': null,
      'normalizedScalarCount': null,
      'spans': null,
    };
  }
  final normalized = normForm == 'NFC' ? unorm.nfc(text) : unorm.nfd(text);
  final normScalars = normalized.runes.toList(growable: false);
  String nfdOf(List<int> slice) => unorm.nfd(String.fromCharCodes(slice));
  final spans = <List<int>>[];
  var i = 0;
  var j = 0;
  final nOrig = origScalars.length;
  final nNorm = normScalars.length;
  while (i < nOrig && j < nNorm) {
    if (origScalars[i] == normScalars[j]) {
      spans.add([i, i + 1, j, j + 1]);
      i += 1;
      j += 1;
      continue;
    }
    var ie = i + 1;
    var je = j + 1;
    var no = nfdOf(origScalars.sublist(i, ie));
    var nn = nfdOf(normScalars.sublist(j, je));
    while (no != nn) {
      final lo = no.runes.length;
      final ln = nn.runes.length;
      if (lo <= ln && ie < nOrig) {
        ie += 1;
        no = nfdOf(origScalars.sublist(i, ie));
      } else if (ln <= lo && je < nNorm) {
        je += 1;
        nn = nfdOf(normScalars.sublist(j, je));
      } else if (ie < nOrig) {
        ie += 1;
        no = nfdOf(origScalars.sublist(i, ie));
      } else if (je < nNorm) {
        je += 1;
        nn = nfdOf(normScalars.sublist(j, je));
      } else {
        break;
      }
    }
    spans.add([i, ie, j, je]);
    i = ie;
    j = je;
  }
  if (i < nOrig || j < nNorm) {
    spans.add([i, nOrig, j, nNorm]);
  }
  return {
    'original': text,
    'normalized': normalized,
    'form': normForm,
    'status': 'observed',
    'reason': null,
    'unicodeVersion': '18.0.0',
    'changed': text != normalized,
    'isCompatibilityForm': false,
    'hasDevanagariNuqtaExclusion':
        origScalars.any(_devanagariNuqtaExclusions.contains),
    'sourceScalarCount': nOrig,
    'normalizedScalarCount': nNorm,
    'spans': spans,
  };
}
