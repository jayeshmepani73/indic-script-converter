import 'dart:math' as math;

import '../../text_inspection.dart';

const Set<String> _ipaVowels = {
  'a',
  'e',
  'i',
  'o',
  'u',
  'y',
  'ø',
  'œ',
  'ɛ',
  'ɔ',
  'æ',
  'ɑ',
  'ɒ',
  'ʌ',
  'ə',
  'ɘ',
  'ɵ',
  'ɤ',
  'ɯ',
  'ɪ',
  'ʏ',
  'ʊ',
  'ɐ',
  'ɜ',
  'ɞ',
  'ɨ',
  'ʉ',
  'ɚ',
  'ɝ',
};
const Set<String> _ipaPlosives = {
  'p',
  'b',
  't',
  'd',
  'ʈ',
  'ɖ',
  'c',
  'ɟ',
  'k',
  'ɡ',
  'g',
  'q',
  'ɢ',
  'ʔ',
  'ɓ',
  'ɗ',
  'ʄ',
  'ɠ',
  'ʛ',
};
const Set<String> _ipaAffricateLigatures = {'ʧ', 'ʤ', 'ʦ', 'ʣ', 'ʨ', 'ʥ'};
const Set<String> _ipaSibilants = {'s', 'z', 'ʃ', 'ʒ', 'ʂ', 'ʐ', 'ɕ', 'ʑ'};
const Set<String> _ipaFricatives = {
  'ɸ',
  'β',
  'f',
  'v',
  'θ',
  'ð',
  's',
  'z',
  'ʃ',
  'ʒ',
  'ʂ',
  'ʐ',
  'ɕ',
  'ʑ',
  'ç',
  'ʝ',
  'x',
  'ɣ',
  'χ',
  'ʁ',
  'ħ',
  'ʕ',
  'h',
  'ɦ',
  'ɬ',
  'ɮ',
};
const Set<String> _ipaNasals = {'m', 'ɱ', 'n', 'ɳ', 'ɲ', 'ŋ', 'ɴ'};
const Set<String> _ipaLiquids = {'r', 'ɾ', 'ɽ', 'ʀ', 'l', 'ɭ', 'ʎ', 'ʟ'};
const Set<String> _ipaGlides = {'j', 'w', 'ʋ', 'ɰ', 'ɥ', 'ɹ', 'ɻ'};
const Set<String> _ipaModifierLetters = {
  'ʰ',
  'ʱ',
  'ʷ',
  'ʲ',
  'ˠ',
  'ˤ',
  'ː',
  'ˑ',
  'ʼ',
  'ⁿ',
  'ˡ',
};
const Set<int> _ipaTieBars = {0x0361, 0x035C};

bool _isIpaCombiningMark(int cp) =>
    (cp >= 0x0300 && cp <= 0x036F) ||
    (cp >= 0x1AB0 && cp <= 0x1AFF) ||
    (cp >= 0x1DC0 && cp <= 0x1DFF);

bool _isIpaBase(String ch) =>
    _ipaVowels.contains(ch) ||
    _ipaPlosives.contains(ch) ||
    _ipaAffricateLigatures.contains(ch) ||
    _ipaFricatives.contains(ch) ||
    _ipaNasals.contains(ch) ||
    _ipaLiquids.contains(ch) ||
    _ipaGlides.contains(ch);

bool _isIpaWhitespace(int cp) =>
    cp == 0x20 ||
    (cp >= 0x09 && cp <= 0x0D) ||
    cp == 0x85 ||
    cp == 0xA0 ||
    cp == 0x1680 ||
    (cp >= 0x2000 && cp <= 0x200A) ||
    cp == 0x2028 ||
    cp == 0x2029 ||
    cp == 0x202F ||
    cp == 0x205F ||
    cp == 0x3000;

String? _classifyIpaSegment(String seg) {
  if (seg.contains('͡') || seg.contains('͜')) return 'affricate';
  final base = String.fromCharCode(seg.runes.first);
  if (_ipaAffricateLigatures.contains(base)) return 'affricate';
  if (_ipaVowels.contains(base)) return 'vowel';
  if (_ipaPlosives.contains(base)) return 'plosive';
  if (_ipaSibilants.contains(base)) return 'sibilant';
  if (_ipaFricatives.contains(base)) return 'fricative';
  if (_ipaNasals.contains(base)) return 'nasal';
  if (_ipaLiquids.contains(base)) return 'liquid';
  if (_ipaGlides.contains(base)) return 'glide';
  return null;
}

/// Tokenizes IPA (`/phonemic/` or `[phonetic]`) text and computes natural-class and entropy stats.
Map<String, Object?> inspectIpa(String ipaText) {
  final scalarRes = inspectUnicodeScalars(ipaText);
  if (scalarRes['scalars'] == null) {
    return {
      'original': ipaText,
      'status': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'notation': null,
      'body': null,
      'segments': null,
      'unclassifiedTokens': null,
      'segmentCount': null,
      'classifiedCount': null,
      'vowelCount': null,
      'consonantCount': null,
      'syllabicConsonantCount': null,
      'vowelToConsonantRatio': null,
      'naturalClassCounts': null,
      'naturalClassDensities': null,
      'phonemeEntropyBits': null,
      'primaryStressCount': null,
      'secondaryStressCount': null,
      'syllableBoundaryCount': null,
      'lengthMarkCount': null,
      'provenance': 'International Phonetic Association (IPA) Chart',
    };
  }
  final trimmed = ipaText.trim();
  var notation = 'unspecified';
  var body = trimmed;
  if (trimmed.length >= 2 && trimmed.startsWith('/') && trimmed.endsWith('/')) {
    notation = 'phonemic';
    body = trimmed.substring(1, trimmed.length - 1);
  } else if (trimmed.length >= 2 &&
      trimmed.startsWith('[') &&
      trimmed.endsWith(']')) {
    notation = 'phonetic';
    body = trimmed.substring(1, trimmed.length - 1);
  }
  final chars = body.runes.map(String.fromCharCode).toList(growable: false);
  final n = chars.length;
  var i = 0;
  final segments = <Map<String, Object?>>[];
  final unclassified = <String>[];
  var primaryStress = 0;
  var secondaryStress = 0;
  var syllableBreaks = 0;
  var lengthMarks = 0;
  var syllabicConsonants = 0;
  while (i < n) {
    final ch = chars[i];
    final cp = ch.runes.first;
    if (_isIpaWhitespace(cp)) {
      i += 1;
      continue;
    }
    if (ch == 'ˈ') {
      primaryStress += 1;
      i += 1;
      continue;
    }
    if (ch == 'ˌ') {
      secondaryStress += 1;
      i += 1;
      continue;
    }
    if (ch == '.') {
      syllableBreaks += 1;
      i += 1;
      continue;
    }
    if (_isIpaBase(ch)) {
      final start = i;
      i += 1;
      while (i < n && _isIpaCombiningMark(chars[i].runes.first)) {
        if (_ipaTieBars.contains(chars[i].runes.first)) {
          i += 1;
          if (i < n && _isIpaBase(chars[i])) i += 1;
        } else {
          i += 1;
        }
      }
      while (i < n &&
          (_ipaModifierLetters.contains(chars[i]) ||
              _isIpaCombiningMark(chars[i].runes.first))) {
        if (chars[i] == 'ː' || chars[i] == 'ˑ') lengthMarks += 1;
        i += 1;
      }
      final seg = chars.sublist(start, i).join();
      final natClass = _classifyIpaSegment(seg);
      final isSyllabicCons = seg.contains('\u0329') && natClass != 'vowel';
      if (isSyllabicCons) syllabicConsonants += 1;
      segments.add({
        'segment': seg,
        'naturalClass': natClass,
        'isVowel': natClass == 'vowel',
        'isSyllabicConsonant': isSyllabicCons,
        'hasLengthMark': seg.contains('ː') || seg.contains('ˑ'),
      });
      continue;
    }
    unclassified.add(ch);
    i += 1;
  }
  if (segments.isEmpty && unclassified.isEmpty) {
    return {
      'original': ipaText,
      'status': 'unavailable',
      'reason': 'No IPA segments present',
      'notation': notation,
      'body': body,
      'segments': <Map<String, Object?>>[],
      'unclassifiedTokens': <String>[],
      'segmentCount': 0,
      'classifiedCount': 0,
      'vowelCount': 0,
      'consonantCount': 0,
      'syllabicConsonantCount': 0,
      'vowelToConsonantRatio': null,
      'naturalClassCounts': null,
      'naturalClassDensities': null,
      'phonemeEntropyBits': null,
      'primaryStressCount': primaryStress,
      'secondaryStressCount': secondaryStress,
      'syllableBoundaryCount': syllableBreaks,
      'lengthMarkCount': lengthMarks,
      'provenance': 'International Phonetic Association (IPA) Chart',
    };
  }
  final classCounts = <String, int>{
    'vowel': 0,
    'plosive': 0,
    'affricate': 0,
    'sibilant': 0,
    'fricative': 0,
    'nasal': 0,
    'liquid': 0,
    'glide': 0,
  };
  final freq = <String, int>{};
  for (final item in segments) {
    final nc = item['naturalClass'] as String?;
    if (nc != null) {
      classCounts[nc] = classCounts[nc]! + 1;
      if (nc == 'sibilant') {
        classCounts['fricative'] = classCounts['fricative']! + 1;
      }
      final seg = item['segment']! as String;
      freq[seg] = (freq[seg] ?? 0) + 1;
    }
  }
  final classified = segments.length;
  final vowels = classCounts['vowel']!;
  final consonants = classified - vowels;
  final vcRatio = consonants > 0 ? vowels / consonants : null;
  final densities = classified > 0
      ? {for (final e in classCounts.entries) e.key: e.value / classified}
      : null;
  double? entropy;
  if (classified > 0) {
    var h = 0.0;
    for (final count in freq.values) {
      final p = count / classified;
      h -= p * (math.log(p) / math.ln2);
    }
    entropy = h == 0.0 ? 0.0 : h;
  }
  final status = unclassified.isNotEmpty ? 'uncertain' : 'observed';
  final reason =
      unclassified.isNotEmpty ? 'Contains unclassified IPA symbols' : null;
  return {
    'original': ipaText,
    'status': status,
    'reason': reason,
    'notation': notation,
    'body': body,
    'segments': segments,
    'unclassifiedTokens': unclassified,
    'segmentCount': segments.length + unclassified.length,
    'classifiedCount': classified,
    'vowelCount': vowels,
    'consonantCount': consonants,
    'syllabicConsonantCount': syllabicConsonants,
    'vowelToConsonantRatio': vcRatio,
    'naturalClassCounts': classCounts,
    'naturalClassDensities': densities,
    'phonemeEntropyBits': entropy,
    'primaryStressCount': primaryStress,
    'secondaryStressCount': secondaryStress,
    'syllableBoundaryCount': syllableBreaks,
    'lengthMarkCount': lengthMarks,
    'provenance': 'International Phonetic Association (IPA) Chart',
  };
}
