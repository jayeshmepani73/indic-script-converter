const Set<String> _sonLowVowels = {'a', 'ɑ', 'ɒ', 'æ', 'ɐ'};
const Set<String> _sonMidVowels = {
  'e',
  'o',
  'ɛ',
  'ɔ',
  'ə',
  'ɘ',
  'ɵ',
  'ɤ',
  'ɜ',
  'ɞ',
  'ø',
  'œ',
};
const Set<String> _sonHighVowels = {
  'i',
  'u',
  'y',
  'ɪ',
  'ʏ',
  'ʊ',
  'ɨ',
  'ʉ',
  'ɯ'
};
const Set<String> _sonGlides = {'j', 'w', 'ʋ', 'ɰ', 'ɥ', 'ɹ', 'ɻ'};
const Set<String> _sonLiquids = {'r', 'ɾ', 'ɽ', 'ʀ', 'l', 'ɭ', 'ʎ', 'ʟ'};
const Set<String> _sonNasals = {'m', 'ɱ', 'n', 'ɳ', 'ɲ', 'ŋ', 'ɴ'};
const Set<String> _sonFricatives = {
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
const Set<String> _sonStops = {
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
  'ʧ',
  'ʤ',
  'ʦ',
  'ʣ',
  'ʨ',
  'ʥ',
};

/// Returns ordinal sonority rank (0=stop/affricate .. 7=low vowel) or null if unknown.
int? sonorityRank(String segment) {
  if (segment.isEmpty) return null;
  if (segment.contains('͡') || segment.contains('͜')) return 0;
  final base = String.fromCharCode(segment.runes.first);
  if (_sonLowVowels.contains(base)) return 7;
  if (_sonMidVowels.contains(base)) return 6;
  if (_sonHighVowels.contains(base)) return 5;
  if (_sonGlides.contains(base)) return 4;
  if (_sonLiquids.contains(base)) return 3;
  if (_sonNasals.contains(base)) return 2;
  if (_sonFricatives.contains(base)) return 1;
  if (_sonStops.contains(base)) return 0;
  return null;
}

/// Evaluates ordinal sonority rises, falls, and SSP violations over IPA syllables.
Map<String, Object?> inspectSonority(List<List<String>> syllables) {
  for (final syl in syllables) {
    if (syl.isEmpty) {
      throw ArgumentError(
          'Each syllable must be a non-empty list of IPA segment strings');
    }
  }
  if (syllables.isEmpty) {
    return {
      'status': 'unavailable',
      'reason': 'No syllables supplied',
      'syllableCount': 0,
      'totalRises': null,
      'totalFalls': null,
      'totalViolations': null,
      'sspCompliantSyllableCount': null,
      'syllables': <Map<String, Object?>>[],
      'provenance':
          'Clements (1990) / Parker (2002) Ordinal Sonority Hierarchy',
    };
  }
  final analyzed = <Map<String, Object?>>[];
  var totalRises = 0;
  var totalFalls = 0;
  var totalViolations = 0;
  var compliantCount = 0;
  var hasUncertain = false;
  for (final syl in syllables) {
    final ranks = syl.map(sonorityRank).toList(growable: false);
    if (ranks.any((r) => r == null)) {
      hasUncertain = true;
      final unknown = <String>[
        for (var i = 0; i < syl.length; i++)
          if (ranks[i] == null) syl[i],
      ];
      analyzed.add({
        'segments': List<String>.of(syl),
        'ranks': ranks,
        'status': 'uncertain',
        'reason': 'Contains unclassified IPA segment',
        'unclassifiedSegments': unknown,
        'peakIndex': null,
        'rises': null,
        'falls': null,
        'onsetViolations': null,
        'codaViolations': null,
        'isSspCompliant': null,
      });
      continue;
    }
    final intRanks = ranks.cast<int>();
    var peakVal = intRanks[0];
    var peakIdx = 0;
    for (var i = 1; i < intRanks.length; i++) {
      if (intRanks[i] > peakVal) {
        peakVal = intRanks[i];
        peakIdx = i;
      }
    }
    var rises = 0;
    var onsetViol = 0;
    for (var i = 0; i < peakIdx; i++) {
      if (intRanks[i] < intRanks[i + 1]) {
        rises += 1;
      } else {
        onsetViol += 1;
      }
    }
    var falls = 0;
    var codaViol = 0;
    for (var i = peakIdx; i < intRanks.length - 1; i++) {
      if (intRanks[i] > intRanks[i + 1]) {
        falls += 1;
      } else {
        codaViol += 1;
      }
    }
    final compliant = onsetViol == 0 && codaViol == 0;
    totalRises += rises;
    totalFalls += falls;
    totalViolations += onsetViol + codaViol;
    if (compliant) compliantCount += 1;
    analyzed.add({
      'segments': List<String>.of(syl),
      'ranks': intRanks,
      'status': 'observed',
      'reason': null,
      'unclassifiedSegments': <String>[],
      'peakIndex': peakIdx,
      'rises': rises,
      'falls': falls,
      'onsetViolations': onsetViol,
      'codaViolations': codaViol,
      'isSspCompliant': compliant,
    });
  }
  return {
    'status': hasUncertain ? 'uncertain' : 'observed',
    'reason': hasUncertain
        ? 'At least one syllable contains an unclassified IPA segment'
        : null,
    'syllableCount': syllables.length,
    'totalRises': hasUncertain ? null : totalRises,
    'totalFalls': hasUncertain ? null : totalFalls,
    'totalViolations': hasUncertain ? null : totalViolations,
    'sspCompliantSyllableCount': hasUncertain ? null : compliantCount,
    'syllables': analyzed,
    'provenance': 'Clements (1990) / Parker (2002) Ordinal Sonority Hierarchy',
  };
}
