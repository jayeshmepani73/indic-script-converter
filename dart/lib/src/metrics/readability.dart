import 'dart:math' as math;

import '../../indic_inspection.dart';
import '../../text_inspection.dart';

const _maxCount = 9007199254740991;

void _validateCounts(List<int> counts) {
  for (final c in counts) {
    if (c < 0 || c > _maxCount) {
      throw RangeError('Counts must be nonnegative safe integers');
    }
  }
}

/// Flesch-Kincaid Grade Level (0.39 * W/S + 11.8 * Sy/W - 15.59).
Map<String, Object?> fleschKincaidGrade(
    int words, int sentences, int syllables) {
  _validateCounts([words, sentences, syllables]);
  final base = <String, Object?>{
    'formula': 'FKGL',
    'formulaVersion': '1.0',
    'language': 'en',
    'words': words,
    'sentences': sentences,
    'syllables': syllables,
    'unit': 'grade level',
  };
  if (words == 0 || sentences == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Words and sentences must be positive',
      'wordsPerSentence': null,
      'syllablesPerWord': null,
    };
  }
  final wps = words / sentences;
  final spw = syllables / words;
  return {
    ...base,
    'kind': 'observed',
    'value': 0.39 * wps + 11.8 * spw - 15.59,
    'reason': null,
    'wordsPerSentence': wps,
    'syllablesPerWord': spw,
  };
}

/// Flesch Reading Ease (206.835 - 1.015 * W/S - 84.6 * Sy/W).
Map<String, Object?> fleschReadingEase(
    int words, int sentences, int syllables) {
  _validateCounts([words, sentences, syllables]);
  final base = <String, Object?>{
    'formula': 'FRE',
    'formulaVersion': '1.0',
    'language': 'en',
    'words': words,
    'sentences': sentences,
    'syllables': syllables,
    'unit': 'ease score',
  };
  if (words == 0 || sentences == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Words and sentences must be positive',
      'wordsPerSentence': null,
      'syllablesPerWord': null,
    };
  }
  final wps = words / sentences;
  final spw = syllables / words;
  return {
    ...base,
    'kind': 'observed',
    'value': 206.835 - 1.015 * wps - 84.6 * spw,
    'reason': null,
    'wordsPerSentence': wps,
    'syllablesPerWord': spw,
  };
}

/// Gunning Fog Index (0.4 * (W/S + 100 * C/W)).
Map<String, Object?> gunningFogIndex(
    int words, int sentences, int complexWords) {
  _validateCounts([words, sentences, complexWords]);
  if (complexWords > words) {
    throw RangeError('Complex word count cannot exceed word count');
  }
  final base = <String, Object?>{
    'formula': 'GFI',
    'formulaVersion': '1.0',
    'language': 'en',
    'words': words,
    'sentences': sentences,
    'complexWords': complexWords,
    'unit': 'years of education',
  };
  if (words == 0 || sentences == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Words and sentences must be positive',
      'wordsPerSentence': null,
      'complexWordPercentage': null,
    };
  }
  final wps = words / sentences;
  final cwp = 100 * complexWords / words;
  return {
    ...base,
    'kind': 'observed',
    'value': 0.4 * (wps + cwp),
    'reason': null,
    'wordsPerSentence': wps,
    'complexWordPercentage': cwp,
  };
}

/// Coleman-Liau Index (0.0588 * L - 0.296 * S - 15.8).
Map<String, Object?> colemanLiauIndex(int words, int sentences, int letters) {
  _validateCounts([words, sentences, letters]);
  final base = <String, Object?>{
    'formula': 'CLI',
    'formulaVersion': '1.0',
    'language': 'en',
    'words': words,
    'sentences': sentences,
    'letters': letters,
    'unit': 'grade level',
  };
  if (words == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Word count must be positive',
      'lettersPer100Words': null,
      'sentencesPer100Words': null,
    };
  }
  final l100 = 100 * letters / words;
  final s100 = 100 * sentences / words;
  return {
    ...base,
    'kind': 'observed',
    'value': 0.0588 * l100 - 0.296 * s100 - 15.8,
    'reason': null,
    'lettersPer100Words': l100,
    'sentencesPer100Words': s100,
  };
}

/// Automated Readability Index (4.71 * Ch/W + 0.5 * W/S - 21.43).
Map<String, Object?> automatedReadabilityIndex(
    int words, int sentences, int characters) {
  _validateCounts([words, sentences, characters]);
  final base = <String, Object?>{
    'formula': 'ARI',
    'formulaVersion': '1.0',
    'language': 'en',
    'words': words,
    'sentences': sentences,
    'characters': characters,
    'unit': 'grade level',
  };
  if (words == 0 || sentences == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Words and sentences must be positive',
      'charactersPerWord': null,
      'wordsPerSentence': null,
    };
  }
  final cpw = characters / words;
  final wps = words / sentences;
  return {
    ...base,
    'kind': 'observed',
    'value': 4.71 * cpw + 0.5 * wps - 21.43,
    'reason': null,
    'charactersPerWord': cpw,
    'wordsPerSentence': wps,
  };
}

/// SMOG Index (1.0430 * sqrt(P * 30 / S) + 3.1291 or simplified 3 + sqrt(P)).
Map<String, Object?> smogIndex(int sentences, int complexWords,
    {bool simplified = false}) {
  _validateCounts([sentences, complexWords]);
  final base = <String, Object?>{
    'formula': 'SMOG',
    'formulaVersion': '1.0',
    'language': 'en',
    'sentences': sentences,
    'complexWords': complexWords,
    'simplified': simplified,
    'unit': 'grade level',
  };
  if (!simplified && sentences == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'Sentence count must be positive',
      'normalizedPolysyllables': null,
    };
  }
  if (simplified) {
    return {
      ...base,
      'kind': 'observed',
      'value': 3 + math.sqrt(complexWords),
      'reason': null,
      'normalizedPolysyllables': complexWords.toDouble(),
    };
  }
  final norm = complexWords * 30 / sentences;
  return {
    ...base,
    'kind': 'observed',
    'value': 1.043 * math.sqrt(norm) + 3.1291,
    'reason': null,
    'normalizedPolysyllables': norm,
  };
}

/// Computes Matra Complexity Index: 100 * heavy / classified (roadmap eq.).
Map<String, Object?> matraComplexityIndex(
  int heavySyllables,
  int classifiedSyllables, [
  int uncertainSyllables = 0,
]) {
  _validateCounts([heavySyllables, classifiedSyllables, uncertainSyllables]);
  if (heavySyllables > classifiedSyllables) {
    throw RangeError('heavySyllables cannot exceed classifiedSyllables');
  }
  final base = <String, Object?>{
    'formula': 'MCI',
    'formulaVersion': '1.0',
    'heavySyllables': heavySyllables,
    'classifiedSyllables': classifiedSyllables,
    'uncertainSyllables': uncertainSyllables,
    'numerator': heavySyllables,
    'denominator': classifiedSyllables,
    'unit': 'percentage',
  };
  if (classifiedSyllables == 0) {
    return {
      ...base,
      'kind': 'unavailable',
      'value': null,
      'reason': 'No classified syllables',
    };
  }
  return {
    ...base,
    'kind': 'observed',
    'value': 100 * heavySyllables / classifiedSyllables,
    'reason': null,
  };
}

/// Computes Sinha et al. (COLING 2012) Hindi readability RH1, RH2, AWL, PSW, JUK.
Map<String, Object?> hindiReadabilityFromCounts(
  int visualUnits,
  int words,
  int polysyllabicWords,
  int conjunctBonds,
  int sentences,
) {
  _validateCounts(
      [visualUnits, words, polysyllabicWords, conjunctBonds, sentences]);
  if (polysyllabicWords > words) {
    throw RangeError('polysyllabicWords cannot exceed words');
  }
  final awl = words > 0 ? visualUnits / words : null;
  final juk = sentences > 0 ? 50 * conjunctBonds / sentences : null;
  final rh1 =
      awl != null ? -2.34 + 2.14 * awl + 0.01 * polysyllabicWords : null;
  final rh2 =
      awl != null && juk != null ? 0.211 + 1.37 * awl + 0.005 * juk : null;
  return {
    'formula': 'Sinha-2012-Hindi',
    'formulaVersion': '1.0',
    'language': 'hi',
    'calibratedWordRange': [400, 1000],
    'rmse': {'rh1': 1.04, 'rh2': 0.81},
    'shortTextWarning': words < 400 || words > 1000,
    'visualUnits': visualUnits,
    'words': words,
    'polysyllabicWords': polysyllabicWords,
    'conjunctBonds': conjunctBonds,
    'sentences': sentences,
    'awl': {
      'kind': awl != null ? 'observed' : 'unavailable',
      'value': awl,
      'numerator': visualUnits,
      'denominator': words,
      'reason': awl != null ? null : 'No words supplied',
    },
    'psw': {'kind': 'observed', 'value': polysyllabicWords, 'unit': 'words'},
    'juk': {
      'kind': juk != null ? 'observed' : 'unavailable',
      'value': juk,
      'numerator': conjunctBonds * 50,
      'denominator': sentences,
      'reason': juk != null ? null : 'No sentences supplied',
    },
    'rh1': {
      'kind': rh1 != null ? 'observed' : 'unavailable',
      'value': rh1,
      'reason': rh1 != null ? null : 'No words supplied',
    },
    'rh2': {
      'kind': rh2 != null ? 'observed' : 'unavailable',
      'value': rh2,
      'reason': rh2 != null
          ? null
          : (words > 0 ? 'No sentences supplied' : 'No words supplied'),
    },
  };
}

const _syllableLanguages = {
  'sanskrit',
  'hindi',
  'gujarati',
  'awadhi',
  'braj',
  'prakrit',
};

int _polysyllabicWhitespaceWords(
    List<Map<String, Object?>> aksUnits, List<Map<String, Object?>> sylList) {
  final wordRanges = <(int, int)>[];
  int? curStart;
  var curEnd = 0;
  var hasAksara = false;
  for (final u in aksUnits) {
    if (u['category'] == 'whitespace') {
      if (curStart != null && hasAksara) {
        wordRanges.add((curStart, curEnd));
      }
      curStart = null;
      hasAksara = false;
    } else {
      curStart ??= u['start']! as int;
      curEnd = u['end']! as int;
      if (u['isAksara'] == true) {
        hasAksara = true;
      }
    }
  }
  if (curStart != null && hasAksara) {
    wordRanges.add((curStart, curEnd));
  }
  final classified = sylList.where((s) => s['classified'] == true).toList();
  var count = 0;
  var sIdx = 0;
  for (final range in wordRanges) {
    final wStart = range.$1;
    final wEnd = range.$2;
    while (sIdx < classified.length &&
        (classified[sIdx]['start']! as int) < wStart) {
      sIdx++;
    }
    var sylInWord = 0;
    var j = sIdx;
    while (j < classified.length && (classified[j]['start']! as int) < wEnd) {
      sylInWord++;
      j++;
    }
    sIdx = j;
    if (sylInWord > 2) {
      count++;
    }
  }
  return count;
}

/// Computes structural readability metrics from original Brahmic text.
Map<String, Object?> indicReadability(String text,
    {String language = 'hindi'}) {
  if (!_syllableLanguages.contains(language)) {
    throw RangeError('Unsupported syllable language profile: $language');
  }
  final aks = inspectAksaras(text);
  if (aks['status'] != 'observed') {
    return {
      'original': text,
      'language': language,
      'kind': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
    };
  }
  final conj = inspectConjuncts(text);
  final syl = inspectSyllables(text, language: language);
  final mat = inspectMatras(text, language: language);
  final counts = inspectTextCounts(text);
  final mci = matraComplexityIndex(
    mat['guruCount']! as int,
    mat['classifiedSyllableCount']! as int,
    mat['uncertainSyllableCount']! as int,
  );
  final visualUnits = aks['count']! as int;
  final words = conj['wordCount']! as int;
  final sentences = counts['sentenceCount']! as int;
  final polysyllabic = _polysyllabicWhitespaceWords(
    aks['units']! as List<Map<String, Object?>>,
    syl['syllables']! as List<Map<String, Object?>>,
  );
  final conjunctBonds = conj['conjunctBondCount']! as int;
  if (language == 'hindi') {
    return {
      'original': text,
      'language': language,
      'kind': 'observed',
      'mci': mci,
      ...hindiReadabilityFromCounts(
          visualUnits, words, polysyllabic, conjunctBonds, sentences),
    };
  }
  final awl = words > 0 ? visualUnits / words : null;
  final juk = sentences > 0 ? 50 * conjunctBonds / sentences : null;
  final naReason =
      'Hindi readability coefficients are not validated for $language';
  return {
    'original': text,
    'language': language,
    'kind': 'observed',
    'formula': 'Indic-Structural-Unvalidated-RH',
    'formulaVersion': '1.0',
    'visualUnits': visualUnits,
    'words': words,
    'polysyllabicWords': polysyllabic,
    'conjunctBonds': conjunctBonds,
    'sentences': sentences,
    'mci': mci,
    'awl': {
      'kind': awl != null ? 'observed' : 'unavailable',
      'value': awl,
      'numerator': visualUnits,
      'denominator': words,
      'reason': awl != null ? null : 'No words supplied',
    },
    'psw': {'kind': 'observed', 'value': polysyllabic, 'unit': 'words'},
    'juk': {
      'kind': juk != null ? 'observed' : 'unavailable',
      'value': juk,
      'numerator': conjunctBonds * 50,
      'denominator': sentences,
      'reason': juk != null ? null : 'No sentences supplied',
    },
    'rh1': {'kind': 'N/A', 'value': null, 'reason': naReason},
    'rh2': {'kind': 'N/A', 'value': null, 'reason': naReason},
  };
}

const _hrsLongMatras = {0x093E, 0x0940, 0x0942, 0x0947, 0x0948, 0x094B, 0x094C};
const _hrsSentenceTerminators = {0x0964, 0x0965, 0x2E, 0x21, 0x3F};
const _hrsWhitespace = {
  0x09,
  0x0A,
  0x0B,
  0x0C,
  0x0D,
  0x20,
  0x85,
  0xA0,
  0x1680,
  0x2028,
  0x2029,
  0x202F,
  0x205F,
  0x3000,
};

bool _isHrsWs(int cp) =>
    _hrsWhitespace.contains(cp) || (cp >= 0x2000 && cp <= 0x200A);

bool _isHrsIndVowel(int cp) => cp >= 0x0904 && cp <= 0x0914;

bool _isHrsConsonant(int cp) =>
    (cp >= 0x0915 && cp <= 0x0939) || (cp >= 0x0958 && cp <= 0x095F);

bool _isHrsMatra(int cp) =>
    (cp >= 0x093E && cp <= 0x094C) ||
    cp == 0x094E ||
    cp == 0x094F ||
    (cp >= 0x0955 && cp <= 0x0957);

double _hrsRoundHalfUp(double value, double factor) {
  final rounded = (value * factor + 0.5).floor() / factor;
  return rounded == 0.0 ? 0.0 : rounded;
}

const _hrsSources =
    'Chaudhary et al. (2026) IJCRM 5(3):702-705 (Zenodo 20522230) and '
    'hindi-readability v0.3.0 executable formulas.py/script.py';
const _hrsWarning =
    'Validated by original authors on a 49-sentence corpus (Pearson r=0.81, MAE=1.67 grades); '
    'not independent proof of broad generalization; matraComplexity is long-vowel sign ratio, '
    'distinct from heavy-syllable MCI';

/// Computes reconciled Hindi Readability Score (HRS), HGL, and HCI from Devanagari counts.
Map<String, Object?> hindiHrsFromCounts(
  int words,
  int sentences,
  int orthographicSyllables,
  int conjunctBonds,
  int totalMatras,
  int longMatras,
) {
  _validateCounts([
    words,
    sentences,
    orthographicSyllables,
    conjunctBonds,
    totalMatras,
    longMatras,
  ]);
  if (longMatras > totalMatras) {
    throw RangeError('Long matra count cannot exceed total matra count');
  }

  final base = <String, Object?>{
    'formula': 'Hindi-Readability-Score-HRS',
    'formulaVersion': 'hindi-readability-v0.3.0',
    'language': 'hi',
    'reconciledSources': _hrsSources,
    'calibrationWarning': _hrsWarning,
    'words': words,
    'sentences': sentences,
    'orthographicSyllables': orthographicSyllables,
    'conjunctBonds': conjunctBonds,
    'totalMatras': totalMatras,
    'longMatras': longMatras,
    'matraComplexityZeroFallback': totalMatras == 0,
  };

  String? unavailableReason;
  if (words == 0) {
    unavailableReason = 'No words supplied';
  } else if (sentences == 0) {
    unavailableReason = 'No sentences supplied';
  } else if (orthographicSyllables == 0) {
    unavailableReason = 'No Devanagari syllable nuclei supplied';
  }

  if (unavailableReason != null) {
    Map<String, Object?> naSub() => {
          'kind': 'unavailable',
          'value': null,
          'reason': unavailableReason,
        };
    return {
      ...base,
      'kind': 'unavailable',
      'reason': unavailableReason,
      'avgSyllablesPerWord': null,
      'avgWordsPerSentence': null,
      'conjunctsPerWord': null,
      'conjunctsPer100Words': null,
      'matraComplexity': null,
      'rawHrs': null,
      'clippedToBounds': null,
      'hrs': naSub(),
      'hgl': naSub(),
      'hci': naSub(),
    };
  }

  final asw = orthographicSyllables / words;
  final aws = words / sentences;
  final cpw = conjunctBonds / words;
  final cp100 = (conjunctBonds * 100.0) / words;
  final mc = totalMatras > 0 ? longMatras / totalMatras : 0.0;
  final rawHrs = 206.0 - 60.0 * asw - 1.8 * aws - 70.0 * cpw - 8.0 * mc;
  final clipped = rawHrs.clamp(0.0, 100.0);
  final hrsVal = _hrsRoundHalfUp(clipped, 100);
  final rawHgl = 10.083 - 0.1088 * hrsVal;
  final grade = math.max(
    1,
    math.min(13, rawHgl >= 0.0 ? (rawHgl + 0.5).floor() : 1),
  );
  final rawHci = 0.4 * (math.min(asw, 5) / 5.0) +
      0.2 * (math.min(aws, 30) / 30.0) +
      0.25 * math.min(cpw, 1.0) +
      0.15 * mc;
  final hciVal = _hrsRoundHalfUp(rawHci, 10000);

  return {
    ...base,
    'kind': 'observed',
    'reason': null,
    'avgSyllablesPerWord': asw,
    'avgWordsPerSentence': aws,
    'conjunctsPerWord': cpw,
    'conjunctsPer100Words': cp100,
    'matraComplexity': mc,
    'rawHrs': rawHrs,
    'clippedToBounds': rawHrs < 0.0 || rawHrs > 100.0,
    'hrs': {
      'kind': 'observed',
      'value': hrsVal,
      'rawValue': rawHrs,
      'unit': 'ease score (0-100)',
      'reason': null,
    },
    'hgl': {
      'kind': 'observed',
      'value': grade,
      'rawValue': rawHgl,
      'unit': 'CBSE grade (1-13)',
      'reason': null,
    },
    'hci': {
      'kind': 'observed',
      'value': hciVal,
      'rawValue': rawHci,
      'unit': 'complexity index (0-1)',
      'reason': null,
    },
  };
}

/// Computes opt-in reconciled Hindi-only HRS, HGL, and HCI from Devanagari text.
Map<String, Object?> hindiHrs(String text, {String language = 'hindi'}) {
  if (!_syllableLanguages.contains(language)) {
    throw RangeError('Unsupported syllable language profile: $language');
  }

  if (language != 'hindi') {
    final naReason =
        'HRS is calibrated for Hindi Devanagari only and does not apply to $language';
    Map<String, Object?> naSub() => {
          'kind': 'N/A',
          'value': null,
          'reason': naReason,
        };
    return {
      'original': text,
      'profile': language,
      'normalization': 'NFC',
      'kind': 'N/A',
      'reason': naReason,
      'formula': 'Hindi-Readability-Score-HRS',
      'formulaVersion': 'hindi-readability-v0.3.0',
      'language': 'hi',
      'reconciledSources': _hrsSources,
      'calibrationWarning': _hrsWarning,
      'hrs': naSub(),
      'hgl': naSub(),
      'hci': naSub(),
    };
  }

  final layer = inspectNormalizationLayers(text, 'NFC');
  if (layer['status'] != 'observed') {
    const unavailReason = 'Invalid Unicode scalar input';
    Map<String, Object?> naSub() => {
          'kind': 'unavailable',
          'value': null,
          'reason': unavailReason,
        };
    return {
      'original': text,
      'profile': language,
      'normalization': 'NFC',
      'kind': 'unavailable',
      'reason': unavailReason,
      'formula': 'Hindi-Readability-Score-HRS',
      'formulaVersion': 'hindi-readability-v0.3.0',
      'language': 'hi',
      'reconciledSources': _hrsSources,
      'calibrationWarning': _hrsWarning,
      'hrs': naSub(),
      'hgl': naSub(),
      'hci': naSub(),
    };
  }

  final cps = (layer['normalized']! as String).runes.toList();
  final n = cps.length;
  var words = 0;
  var inWord = false;
  var sentences = 0;
  var inSentence = false;
  var orthSyl = 0;
  var conjuncts = 0;
  var totalMatras = 0;
  var longMatras = 0;
  for (var i = 0; i < n; i++) {
    final cp = cps[i];
    final ws = _isHrsWs(cp);
    if (ws) {
      inWord = false;
    } else if (!inWord) {
      words++;
      inWord = true;
    }
    if (_hrsSentenceTerminators.contains(cp)) {
      if (inSentence) {
        sentences++;
        inSentence = false;
      }
    } else if (!ws) {
      inSentence = true;
    }

    if (_isHrsIndVowel(cp)) {
      orthSyl++;
    } else if (_isHrsConsonant(cp)) {
      if (!(i + 1 < n && cps[i + 1] == 0x094D)) {
        orthSyl++;
      }
    } else if (_isHrsMatra(cp)) {
      totalMatras++;
      if (_hrsLongMatras.contains(cp)) {
        longMatras++;
      }
    } else if (cp == 0x094D && i + 1 < n && _isHrsConsonant(cps[i + 1])) {
      conjuncts++;
    }
  }
  if (inSentence) {
    sentences++;
  }

  return {
    'original': text,
    'profile': language,
    'normalization': 'NFC',
    ...hindiHrsFromCounts(
      words,
      sentences,
      orthSyl,
      conjuncts,
      totalMatras,
      longMatras,
    ),
  };
}
