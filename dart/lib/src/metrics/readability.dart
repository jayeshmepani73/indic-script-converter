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
