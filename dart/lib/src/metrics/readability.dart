import 'dart:math' as math;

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
