import 'package:unorm_dart/unorm_dart.dart' as unorm;

import '../../brahmic_to_latn_iast.dart';
import '../../indic_inspection.dart';
import '../../latn_iast_to_deva.dart';
import '../../text_inspection.dart';

const Set<String> _sandhiIastVowelsSingle = {
  'a',
  'ā',
  'i',
  'ī',
  'u',
  'ū',
  'ṛ',
  'ṝ',
  'ḷ',
  'e',
  'o',
};
const Map<String, String> _sandhiStopVoice = {
  'g': 'k',
  'j': 'c',
  'ḍ': 'ṭ',
  'd': 't',
  'b': 'p',
};
const Set<String> _sandhiVoicedConsonants = {
  'g',
  'h',
  'j',
  'ḍ',
  'd',
  'ṇ',
  'n',
  'b',
  'm',
  'y',
  'r',
  'l',
  'v',
};
const String _sandhiProvenance =
    'Panini Astadhyayi (rules 6.1.77, 6.1.78, 6.1.87, 6.1.88, 6.1.101, 6.1.109, 6.1.113, 6.1.114, 8.2.39, 8.4.40, 8.4.60)';

bool _sandhiHasVowel(String s) {
  for (final cp in s.runes) {
    if (_sandhiIastVowelsSingle.contains(String.fromCharCode(cp))) return true;
  }
  return false;
}

bool _isValidSandhiSplit(String left, String right) =>
    left.runes.length >= 2 &&
    right.runes.length >= 2 &&
    _sandhiHasVowel(left) &&
    _sandhiHasVowel(right);

/// Proposes Paninian sandhi-reversal split hypotheses (requires lexical validation).
Map<String, Object?> splitSanskritSandhi(String word) {
  final scalarRes = inspectUnicodeScalars(word);
  final scalars = scalarRes['scalars'] as List<int>?;
  if (scalars == null) {
    return {
      'original': word,
      'status': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'inputScript': null,
      'normalizedIast': null,
      'requiresLexicalValidation': true,
      'candidateCount': null,
      'candidates': null,
      'provenance': _sandhiProvenance,
    };
  }
  final trimmed = word.trim();
  if (trimmed.isEmpty || RegExp(r'\s').hasMatch(trimmed)) {
    return {
      'original': word,
      'status': 'unavailable',
      'reason': 'Expected a single non-empty Sanskrit word without whitespace',
      'inputScript': null,
      'normalizedIast': null,
      'requiresLexicalValidation': true,
      'candidateCount': null,
      'candidates': null,
      'provenance': _sandhiProvenance,
    };
  }
  final hasDeva = scalars.any((cp) => cp >= 0x0900 && cp <= 0x097F);
  final hasGujr = scalars.any((cp) => cp >= 0x0A80 && cp <= 0x0AFF);
  final hasLatn = scalars.any((cp) =>
      (cp >= 0x0041 && cp <= 0x007A) ||
      (cp >= 0x0100 && cp <= 0x024F) ||
      (cp >= 0x1E00 && cp <= 0x1EFF));
  if (hasDeva && hasLatn) {
    return {
      'original': word,
      'status': 'unavailable',
      'reason': 'Mixed Devanagari and Latin characters inside a single token',
      'inputScript': 'Mixed',
      'normalizedIast': null,
      'requiresLexicalValidation': true,
      'candidateCount': null,
      'candidates': null,
      'provenance': _sandhiProvenance,
    };
  }
  if (!hasDeva && !hasLatn) {
    return {
      'original': word,
      'status': 'unavailable',
      'reason': 'Expected Devanagari or IAST Latin Sanskrit input',
      'inputScript': hasGujr ? 'Gujarati' : 'Other',
      'normalizedIast': null,
      'requiresLexicalValidation': true,
      'candidateCount': null,
      'candidates': null,
      'provenance': _sandhiProvenance,
    };
  }
  final inputScript = hasDeva ? 'Devanagari' : 'Latin';
  final iast = unorm.nfc(hasDeva
      ? trimmed.toCanonicalIastFromDevanagari()
      : trimmed.toLowerCase());
  final chars = iast.runes.map(String.fromCharCode).toList(growable: false);
  final n = chars.length;
  String slice(int a, int b) => chars.sublist(a, b).join();
  final rawCands = <(String, String, String, String, String)>[];
  void addCand(
      String left, String right, String ruleId, String sutra, String category) {
    if (_isValidSandhiSplit(left, right)) {
      rawCands.add((left, right, ruleId, sutra, category));
    }
  }

  var i = 1;
  while (i < n - 1) {
    final ch = chars[i];
    final two = slice(i, i + 2);
    if (two == 'ai') {
      final pref = slice(0, i);
      final suf = slice(i + 2, n);
      for (final lv in const ['a', 'ā']) {
        for (final rv in const ['e', 'ai']) {
          addCand('$pref$lv', '$rv$suf', 'vrddhi', '6.1.88', 'vowel-sandhi');
        }
      }
      i += 2;
      continue;
    }
    if (two == 'au') {
      final pref = slice(0, i);
      final suf = slice(i + 2, n);
      for (final lv in const ['a', 'ā']) {
        for (final rv in const ['o', 'au']) {
          addCand('$pref$lv', '$rv$suf', 'vrddhi', '6.1.88', 'vowel-sandhi');
        }
      }
      i += 2;
      continue;
    }
    if (two == "e'" || two == "o'") {
      final pref = slice(0, i);
      final suf = slice(i + 2, n);
      addCand(
          '$pref${two[0]}', 'a$suf', 'purvarupa', '6.1.109', 'vowel-sandhi');
      if (two == "o'") {
        addCand(
            '${pref}aḥ', 'a$suf', 'visarga-utva', '6.1.113', 'visarga-sandhi');
      }
    }
    const longPairs = {
      'ā': ['a', 'ā'],
      'ī': ['i', 'ī'],
      'ū': ['u', 'ū'],
      'ṝ': ['ṛ', 'ṝ'],
    };
    if (longPairs.containsKey(ch)) {
      final pairs = longPairs[ch]!;
      final pref = slice(0, i);
      final suf = slice(i + 1, n);
      for (final lv in pairs) {
        for (final rv in pairs) {
          addCand('$pref$lv', '$rv$suf', 'savarnadirgha', '6.1.101',
              'vowel-sandhi');
        }
      }
    }
    if (ch == 'e' && two != "e'") {
      final pref = slice(0, i);
      final suf = slice(i + 1, n);
      for (final lv in const ['a', 'ā']) {
        for (final rv in const ['i', 'ī']) {
          addCand('$pref$lv', '$rv$suf', 'guna', '6.1.87', 'vowel-sandhi');
        }
      }
    }
    if (ch == 'o' && two != "o'") {
      final pref = slice(0, i);
      final suf = slice(i + 1, n);
      for (final lv in const ['a', 'ā']) {
        for (final rv in const ['u', 'ū']) {
          addCand('$pref$lv', '$rv$suf', 'guna', '6.1.87', 'vowel-sandhi');
        }
      }
      if (suf.isNotEmpty &&
          _sandhiVoicedConsonants
              .contains(String.fromCharCode(suf.runes.first))) {
        addCand('${pref}aḥ', suf, 'visarga-utva-voiced', '6.1.114',
            'visarga-sandhi');
      }
    }
    if ((ch == 'y' || ch == 'v') &&
        !_sandhiIastVowelsSingle.contains(chars[i - 1]) &&
        _sandhiIastVowelsSingle.contains(chars[i + 1])) {
      final pref = slice(0, i);
      final suf = slice(i + 1, n);
      final vowels = ch == 'y' ? const ['i', 'ī'] : const ['u', 'ū'];
      for (final lv in vowels) {
        addCand('$pref$lv', suf, 'yan', '6.1.77', 'vowel-sandhi');
      }
    }
    if ((two == 'ay' || two == 'av') &&
        i + 2 < n &&
        _sandhiIastVowelsSingle.contains(chars[i + 2])) {
      addCand('${slice(0, i)}${two == 'ay' ? 'e' : 'o'}', slice(i + 2, n),
          'ayavayava', '6.1.78', 'vowel-sandhi');
    }
    if ((two == 'āy' || two == 'āv') &&
        i + 2 < n &&
        _sandhiIastVowelsSingle.contains(chars[i + 2])) {
      addCand('${slice(0, i)}${two == 'āy' ? 'ai' : 'au'}', slice(i + 2, n),
          'ayavayava', '6.1.78', 'vowel-sandhi');
    }
    if (_sandhiStopVoice.containsKey(ch) &&
        (_sandhiIastVowelsSingle.contains(chars[i + 1]) ||
            _sandhiVoicedConsonants.contains(chars[i + 1])) &&
        chars[i + 1] != 'h') {
      addCand('${slice(0, i)}${_sandhiStopVoice[ch]}', slice(i + 1, n),
          'jashtva', '8.2.39', 'consonant-sandhi');
    }
    if (two == 'cc' || two == 'jj' || two == 'll') {
      addCand('${slice(0, i)}t', slice(i + 1, n), 'scutva-or-torli',
          '8.4.40/8.4.60', 'consonant-sandhi');
    }
    i += 1;
  }

  final seen = <String>{};
  final candidates = <Map<String, Object?>>[];
  for (final (left, right, ruleId, sutra, category) in rawCands) {
    final key = '$left|$right|$sutra';
    if (!seen.add(key)) continue;
    candidates.add({
      'left': hasDeva ? left.toDevanagariFromIast() : left,
      'right': hasDeva ? right.toDevanagariFromIast() : right,
      'leftIast': left,
      'rightIast': right,
      'ruleId': ruleId,
      'sutra': 'Panini $sutra',
      'category': category,
    });
  }

  return {
    'original': word,
    'status': candidates.isNotEmpty ? 'uncertain' : 'observed',
    'reason': candidates.isNotEmpty
        ? 'Sandhi split candidates are unverified structural hypotheses without lexical lookup'
        : null,
    'inputScript': inputScript,
    'normalizedIast': iast,
    'requiresLexicalValidation': true,
    'candidateCount': candidates.length,
    'candidates': candidates,
    'provenance': _sandhiProvenance,
  };
}

const Set<String> _morphHindiKaraka = {
  'ने',
  'को',
  'से',
  'का',
  'की',
  'के',
  'में',
  'पर'
};
const Set<String> _morphGujaratiPost = {
  'ને',
  'થી',
  'માં',
  'પર',
  'નો',
  'ની',
  'નું',
  'ના'
};
const Map<String, String> _morphGujaratiPronouns = {
  'આપણે': 'inclusive-we',
  'અમે': 'exclusive-we',
};
const Set<int> _morphDevaNuqta = {
  0x093C,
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

bool _isGujaratiEchoPair(String left, String right) {
  if (left.isEmpty || right.isEmpty || left == right) return false;
  final lAks = inspectAksaras(left)['units']! as List<Map<String, Object?>>;
  final rAks = inspectAksaras(right)['units']! as List<Map<String, Object?>>;
  if (lAks.isEmpty || lAks.length != rAks.length) return false;
  for (var k = 1; k < lAks.length; k++) {
    if (lAks[k]['text'] != rAks[k]['text']) return false;
  }
  final rFirst = rAks[0]['text']! as String;
  final lFirst = lAks[0]['text']! as String;
  return (rFirst.startsWith('બ') || rFirst.startsWith('વ')) &&
      !(lFirst.startsWith('બ') || lFirst.startsWith('વ'));
}

/// Detects surface orthographic morphological cues without full dictionary parsing.
Map<String, Object?> inspectMorphologyMarkers(String text,
    [String language = 'hindi']) {
  final lang = language.toLowerCase();
  if (!const {'hindi', 'gujarati', 'sanskrit'}.contains(lang)) {
    throw ArgumentError('Unsupported morphology language: $language');
  }
  final scalarRes = inspectUnicodeScalars(text);
  if (scalarRes['scalars'] == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'language': lang,
      'analysisScope': 'surface-orthographic-cues-only',
      'requiresLexicalValidation': true,
      'tokenCount': null,
      'markers': null,
    };
  }
  final tokens = text
      .trim()
      .split(RegExp(r'\s+'))
      .where((t) => t.isNotEmpty)
      .toList(growable: false);
  final markers = <Map<String, Object?>>[];
  final trimPunct = RegExp(r'''^[।॥.,;:!?"'()\[\]]+|[।॥.,;:!?"'()\[\]]+$''');
  for (var idx = 0; idx < tokens.length; idx++) {
    final tok = tokens[idx].replaceAll(trimPunct, '');
    if (tok.isEmpty) continue;
    if (tok.contains('-')) {
      final parts =
          tok.split('-').where((p) => p.isNotEmpty).toList(growable: false);
      if (parts.length == 2) {
        if (parts[0] == parts[1]) {
          markers.add(
              {'tokenIndex': idx, 'token': tok, 'cue': 'full-reduplication'});
        } else if (lang == 'gujarati' &&
            _isGujaratiEchoPair(parts[0], parts[1])) {
          markers.add({
            'tokenIndex': idx,
            'token': tok,
            'cue': 'gujarati-echo-reduplication',
          });
        }
      }
    }
    if (lang == 'hindi') {
      if (_morphHindiKaraka.contains(tok)) {
        markers.add(
            {'tokenIndex': idx, 'token': tok, 'cue': 'karaka-postposition'});
      }
      if (tok.runes.any(_morphDevaNuqta.contains)) {
        markers.add({
          'tokenIndex': idx,
          'token': tok,
          'cue': 'nuqta-loan-orthography',
        });
      }
      if (const ['क्ष', 'त्र', 'ज्ञ', 'श्र', 'ऋ', 'ृ', 'ः'].any(tok.contains)) {
        markers.add({
          'tokenIndex': idx,
          'token': tok,
          'cue': 'tatsama-orthography-cue',
        });
      }
    } else if (lang == 'gujarati') {
      if (_morphGujaratiPost.contains(tok)) {
        markers.add({
          'tokenIndex': idx,
          'token': tok,
          'cue': 'gujarati-postposition',
        });
      }
      if (_morphGujaratiPronouns.containsKey(tok)) {
        markers.add({
          'tokenIndex': idx,
          'token': tok,
          'cue': 'gujarati-pronoun-${_morphGujaratiPronouns[tok]}',
        });
      }
      if (tok.endsWith('ે') && tok.runes.length >= 2) {
        markers.add({
          'tokenIndex': idx,
          'token': tok,
          'cue': 'candidate-ergative-or-locative-e',
        });
      }
      if (const ['ક્ષ', 'જ્ઞ', 'ઋ', 'ૃ', 'ઃ'].any(tok.contains)) {
        markers.add({
          'tokenIndex': idx,
          'token': tok,
          'cue': 'tatsama-orthography-cue',
        });
      }
    } else {
      if (tok.contains('ऽ')) {
        markers.add({
          'tokenIndex': idx,
          'token': tok,
          'cue': 'avagraha-sandhi-elision',
        });
      }
      if (tok.endsWith('ः')) {
        markers.add({'tokenIndex': idx, 'token': tok, 'cue': 'visarga-ending'});
      }
      if (tok.endsWith('ं')) {
        markers.add({
          'tokenIndex': idx,
          'token': tok,
          'cue': 'anusvara-ending',
        });
      }
      if (tok.endsWith('्')) {
        markers
            .add({'tokenIndex': idx, 'token': tok, 'cue': 'terminal-halant'});
      }
    }
  }
  return {
    'original': text,
    'status': 'observed',
    'reason': null,
    'language': lang,
    'analysisScope': 'surface-orthographic-cues-only',
    'requiresLexicalValidation': true,
    'tokenCount': tokens.length,
    'markers': markers,
  };
}
