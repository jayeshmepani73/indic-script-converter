import 'dart:convert';

import 'package:unorm_dart/unorm_dart.dart' as unorm;

import 'indic_data.dart';
import 'text_inspection.dart';

Map<String, dynamic>? _indicProperties;

Map<String, dynamic> _loadIndicProperties() =>
    _indicProperties ??= jsonDecode(indicData) as Map<String, dynamic>;

String? _lookupRange(int value, List<dynamic> ranges) {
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

const _whitespaceScalars = <int>{
  0x0009,
  0x000A,
  0x000B,
  0x000C,
  0x000D,
  0x0020,
  0x0085,
  0x00A0,
  0x1680,
  0x2000,
  0x2001,
  0x2002,
  0x2003,
  0x2004,
  0x2005,
  0x2006,
  0x2007,
  0x2008,
  0x2009,
  0x200A,
  0x2028,
  0x2029,
  0x202F,
  0x205F,
  0x3000,
};

const _indicPunctuationScalars = <int>{
  0x0964,
  0x0965,
  0x0970,
  0x0971,
  0x0AF0,
  0x0AF1,
  0x1CD3,
  0x1CE9,
  0x1CEA,
  0x1CEB,
  0x1CEC,
  0x1CEE,
  0x1CEF,
  0x1CF0,
  0x1CF1,
  0xA8F4,
  0xA8F5,
  0xA8F6,
  0xA8F7,
  0xA8F8,
  0xA8F9,
  0xA8FA,
  0xA8FB,
  0xA8FC,
  0x11B00,
  0x11B01,
  0x11B02,
  0x11B03,
  0x11B04,
  0x11B05,
  0x11B06,
  0x11B07,
  0x11B08,
  0x11B09,
};

const _omScalars = <int>{0x0950, 0x0AD0, 0xA8FD};
const _viramaScalars = <int>{0x094D, 0x0ACD};
const _longIndependentVowels = <int>{
  0x0906,
  0x0908,
  0x090A,
  0x0960,
  0x0961,
  0x090D,
  0x090F,
  0x0910,
  0x0911,
  0x0913,
  0x0914,
  0x0972,
  0x0973,
  0x0974,
  0x0975,
  0x0976,
  0x0977,
  0x0A86,
  0x0A88,
  0x0A8A,
  0x0AE0,
  0x0AE1,
  0x0A8D,
  0x0A8F,
  0x0A90,
  0x0A91,
  0x0A93,
  0x0A94,
};
const _shortDependentSigns = <int>{
  0x093A,
  0x093F,
  0x0941,
  0x0943,
  0x0946,
  0x094A,
  0x094F,
  0x0956,
  0x0962,
  0x0ABF,
  0x0AC1,
  0x0AC3,
  0x0AE2,
};
const _longDependentSigns = <int>{
  0x093B,
  0x093E,
  0x0940,
  0x0942,
  0x0944,
  0x0945,
  0x0947,
  0x0948,
  0x0949,
  0x094B,
  0x094C,
  0x094E,
  0x0955,
  0x0957,
  0x0963,
  0x0ABE,
  0x0AC0,
  0x0AC2,
  0x0AC4,
  0x0AC5,
  0x0AC7,
  0x0AC8,
  0x0AC9,
  0x0ACB,
  0x0ACC,
  0x0AE3,
  0xA8FE,
  0xA8FF,
};
const _anusvaraScalars = <int>{0x0902, 0x0A82};
const _visargaScalars = <int>{0x0903, 0x0A83};
const _candrabinduScalars = <int>{0x0900, 0x0901, 0x0A81};
const _unverifiedVowelScalars = <int>{
  0x0904,
  0x090D,
  0x090E,
  0x0911,
  0x0912,
  0x093A,
  0x093B,
  0x0945,
  0x0946,
  0x0949,
  0x094A,
  0x094E,
  0x094F,
  0x0955,
  0x0956,
  0x0957,
  0x0972,
  0x0973,
  0x0974,
  0x0975,
  0x0976,
  0x0977,
  0x0A8D,
  0x0A91,
  0x0AC5,
  0x0AC9,
  0x0AFC,
  0xA8FE,
  0xA8FF,
};
const _syllableLanguages = <String>{
  'sanskrit',
  'hindi',
  'gujarati',
  'awadhi',
  'braj',
  'prakrit',
};
const _schwaDeletingLanguages = <String>{'hindi', 'gujarati'};
const _vedicAccentScalars = <int>{
  0x0951,
  0x0952,
  0x0953,
  0x0954,
  0x1CDA,
  0x1CD0,
  0x1CD1,
  0x1CD2,
  0x1CD4,
  0x1CD5,
  0x1CD6,
  0x1CD7,
  0x1CD8,
  0x1CD9,
  0x1CDB,
  0x1CDC,
  0x1CDD,
  0x1CDE,
  0x1CDF,
  0x1CE0,
  0x1CE1,
  0x1CE2,
  0x1CE3,
  0x1CE4,
  0x1CE5,
  0x1CE6,
  0x1CE7,
  0x1CE8,
};
const _khojaMarkScalars = <int>{0x0AFA, 0x0AFB, 0x0AFC, 0x0AFD, 0x0AFE, 0x0AFF};
const _tailModifierIsc = <String>{
  'Nukta',
  'Bindu',
  'Visarga',
  'Cantillation_Mark',
  'Gemination_Mark',
};

final Set<String> _commonNeutral =
    " \t\n\r0123456789.,;:!?\"'()[]{}-–—/\\@#&*+=<>|`“”‘’′।॥॰०१२३४५६७८९૦૧૨૩૪૫૬૭૮૯"
        .runes
        .map(String.fromCharCode)
        .toSet();

final Set<String> _strictIastChars = 'abcdeghijklmnoprstuvyāīūṛṝḷḹṃḥṅñṭḍṇśṣ'
        'ABCDEGHIJKLMNOPRSTUVYĀĪŪṚṜḶḸṂḤṄÑṬḌṆŚṢ'
    .runes
    .map(String.fromCharCode)
    .toSet();

final Set<String> _iso15919Chars =
    'abcdefghijklmnopqrstuvwxyzāīūēōêôṛṝḷḹḻṁṃḥṅñṭḍṇśṣẏġṙṉẖḫḵẓṯḏṟ'
            'ABCDEFGHIJKLMNOPQRSTUVWXYZĀĪŪĒŌÊÔṚṜḶḸḺṀṂḤṄÑṬḌṆŚṢẎĠṘṈḪḴẒṮḎṞ'
            '\u0304\u0325\u0331'
        .runes
        .map(String.fromCharCode)
        .toSet();

final Set<String> _extendedIndicChars = {
  ..._iso15919Chars,
  ...'ĕŏæăǎžẑɗɓɠʄʔ'
          'ĔŎÆĂǍŽẐƊƁƓ\u0193'
          '\u0300\u0301\u0302\u0307\u030f\u0310\u0323\u0324'
      .runes
      .map(String.fromCharCode),
};

final Set<String> _asciiLetters =
    'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
        .runes
        .map(String.fromCharCode)
        .toSet();

final Set<String> _hkUpperTriggers =
    'AIURTDNSMHGJ'.runes.map(String.fromCharCode).toSet();

const _scriptedNames = <String>{'Devanagari', 'Gujarati', 'Latin', 'Other'};

bool _isVariationOrCgj(int cp) =>
    cp == 0x034F ||
    (cp >= 0xFE00 && cp <= 0xFE0F) ||
    (cp >= 0xE0100 && cp <= 0xE01EF);

bool _isIndicBlock(int cp) =>
    (cp >= 0x0900 && cp <= 0x097F) ||
    (cp >= 0x0A80 && cp <= 0x0AFF) ||
    (cp >= 0x1CD0 && cp <= 0x1CFF) ||
    (cp >= 0xA830 && cp <= 0xA839) ||
    (cp >= 0xA8E0 && cp <= 0xA8FF) ||
    (cp >= 0x11B00 && cp <= 0x11B5F);

bool _isTailModifier(int cp, String? iscCat, String rawScript) =>
    (iscCat != null && _tailModifierIsc.contains(iscCat)) ||
    rawScript == 'Inherited' ||
    _isVariationOrCgj(cp);

String _unitScript(List<String> unitScripts) {
  for (final sc in unitScripts) {
    if (sc != 'Inherited' && sc != 'Common') return sc;
  }
  if (unitScripts.isNotEmpty && unitScripts.every((sc) => sc == 'Inherited')) {
    return 'Inherited';
  }
  return 'Common';
}

Map<String, Object?> _ratioObj(
        int numerator, int denominator, String unit, String reason) =>
    {
      'kind': denominator > 0 ? 'observed' : 'unavailable',
      'value': denominator > 0 ? numerator / denominator : null,
      'numerator': numerator,
      'denominator': denominator,
      'unit': unit,
      'reason': denominator > 0 ? null : reason,
    };

/// Segments text into Devanagari/Gujarati orthographic aksaras (Unicode 18.0.0).
Map<String, Object?> inspectAksaras(String text) {
  final scalarRes = inspectUnicodeScalars(text);
  final scalars = scalarRes['scalars'] as List<int>?;
  if (scalars == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'policy': 'unicode-18.0-orthographic-aksara',
      'unicodeVersion': '18.0.0',
      'count': null,
      'unitCount': null,
      'boundaries': null,
      'aksaras': null,
      'units': null,
    };
  }
  final props = _loadIndicProperties();
  final iscRanges = props['isc'] as List<dynamic>;
  final scriptRanges = props['scripts'] as List<dynamic>;
  final n = scalars.length;
  final isc = scalars.map((cp) => _lookupRange(cp, iscRanges)).toList();
  final rawScripts =
      scalars.map((cp) => _lookupRange(cp, scriptRanges) ?? 'Other').toList();
  final gBounds = inspectGraphemes(text)['boundaries']! as List<int>;
  final graphemeEnd = List<int>.filled(n, 0);
  for (var k = 0; k < gBounds.length - 1; k++) {
    final s = gBounds[k];
    final e = gBounds[k + 1];
    for (var pos = s; pos < e; pos++) {
      graphemeEnd[pos] = e;
    }
  }
  final chars = scalars.map(String.fromCharCode).toList(growable: false);

  final units = <Map<String, Object?>>[];
  final boundaries = <int>[0];
  var i = 0;
  while (i < n) {
    final cp = scalars[i];
    final cat = isc[i];
    if (cat == 'Consonant' || cat == 'Consonant_With_Stacker') {
      final start = i;
      i++;
      var viramaBonds = 0;
      var stackerBonds = 0;
      var terminalVirama = false;
      var zwnjBroken = false;
      while (true) {
        while (i < n && (isc[i] == 'Nukta' || _isVariationOrCgj(scalars[i]))) {
          i++;
        }
        if (i < n && isc[i] == 'Virama') {
          var j = i + 1;
          if (j < n && scalars[j] == 0x200C) {
            i = j + 1;
            if (i < n &&
                (isc[i] == 'Consonant' || isc[i] == 'Consonant_With_Stacker')) {
              zwnjBroken = true;
            }
            terminalVirama = true;
            break;
          }
          if (j < n && scalars[j] == 0x200D) j++;
          if (j < n &&
              (isc[j] == 'Consonant' || isc[j] == 'Consonant_With_Stacker')) {
            viramaBonds++;
            i = j + 1;
            continue;
          }
          i++;
          if (i < n && scalars[i] == 0x200D) i++;
          terminalVirama = true;
          break;
        }
        if (isc[i - 1] == 'Consonant_With_Stacker' &&
            i < n &&
            (isc[i] == 'Consonant' || isc[i] == 'Consonant_With_Stacker')) {
          stackerBonds++;
          i++;
          continue;
        }
        break;
      }
      if (!terminalVirama) {
        while (i < n &&
            (isc[i] == 'Vowel_Dependent' ||
                isc[i] == 'Nukta' ||
                _isVariationOrCgj(scalars[i]))) {
          i++;
        }
      }
      while (i < n && _isTailModifier(scalars[i], isc[i], rawScripts[i])) {
        i++;
      }
      units.add({
        'text': chars.sublist(start, i).join(),
        'start': start,
        'end': i,
        'script': _unitScript(rawScripts.sublist(start, i)),
        'category': 'aksara',
        'isAksara': true,
        'conjunctBonds': viramaBonds + stackerBonds,
        'viramaBonds': viramaBonds,
        'hasTerminalVirama': terminalVirama,
        'zwnjBrokenVirama': zwnjBroken,
      });
      boundaries.add(i);
      continue;
    }

    if (cat == 'Vowel_Independent' || _omScalars.contains(cp)) {
      final start = i;
      final unitCat = _omScalars.contains(cp) ? 'om' : 'aksara';
      i++;
      while (i < n && _isTailModifier(scalars[i], isc[i], rawScripts[i])) {
        i++;
      }
      units.add({
        'text': chars.sublist(start, i).join(),
        'start': start,
        'end': i,
        'script': _unitScript(rawScripts.sublist(start, i)),
        'category': unitCat,
        'isAksara': true,
        'conjunctBonds': 0,
        'viramaBonds': 0,
        'hasTerminalVirama': false,
        'zwnjBrokenVirama': false,
      });
      boundaries.add(i);
      continue;
    }

    if (_isIndicBlock(cp)) {
      final start = i;
      i++;
      while (i < n &&
          (rawScripts[i] == 'Inherited' || _isVariationOrCgj(scalars[i]))) {
        i++;
      }
      var unitCat = 'other';
      if (cat == 'Consonant_Dead' || cat == 'Consonant_Placeholder') {
        unitCat = 'vedic-sign';
      } else if (cat == 'Avagraha') {
        unitCat = 'avagraha';
      } else if (cat == 'Number' || (cp >= 0xA830 && cp <= 0xA839)) {
        unitCat = 'number';
      } else if (_indicPunctuationScalars.contains(cp)) {
        unitCat = 'punctuation';
      }
      units.add({
        'text': chars.sublist(start, i).join(),
        'start': start,
        'end': i,
        'script': _unitScript(rawScripts.sublist(start, i)),
        'category': unitCat,
        'isAksara': false,
        'conjunctBonds': 0,
        'viramaBonds': 0,
        'hasTerminalVirama': false,
        'zwnjBrokenVirama': false,
      });
      boundaries.add(i);
      continue;
    }

    final start = i;
    i = graphemeEnd[start];
    var isWs = true;
    for (var pos = start; pos < i; pos++) {
      if (!_whitespaceScalars.contains(scalars[pos])) {
        isWs = false;
        break;
      }
    }
    units.add({
      'text': chars.sublist(start, i).join(),
      'start': start,
      'end': i,
      'script': _unitScript(rawScripts.sublist(start, i)),
      'category': isWs ? 'whitespace' : 'other',
      'isAksara': false,
      'conjunctBonds': 0,
      'viramaBonds': 0,
      'hasTerminalVirama': false,
      'zwnjBrokenVirama': false,
    });
    boundaries.add(i);
  }

  final aksaras = [
    for (final u in units)
      if (u['isAksara']! as bool) u['text']! as String
  ];
  return {
    'original': text,
    'status': 'observed',
    'policy': 'unicode-18.0-orthographic-aksara',
    'unicodeVersion': '18.0.0',
    'count': aksaras.length,
    'unitCount': units.length,
    'boundaries': boundaries,
    'aksaras': aksaras,
    'units': units,
  };
}

/// Reports raw virama counts separately from conjunct bonds and clusters.
Map<String, Object?> inspectConjuncts(String text) {
  final aksaraRes = inspectAksaras(text);
  if (aksaraRes['status'] != 'observed') {
    return {
      'original': text,
      'status': 'unavailable',
      'policy': 'unicode-18.0-virama-conjunct-analysis',
      'formulaVersion': '1.0',
      'wordBoundaryPolicy': 'whitespace-delimited-aksara-tokens',
      'rawViramaCount': null,
      'conjunctBondCount': null,
      'conjunctClusterCount': null,
      'terminalViramaCount': null,
      'zwnjBrokenViramaCount': null,
      'malformedViramaCount': null,
      'zwjCount': null,
      'zwnjCount': null,
      'aksaraCount': null,
      'wordCount': null,
      'whitespaceTokenCount': null,
      'conjunctBondsPerWord': null,
      'conjunctBondsPer100Words': null,
      'conjunctClustersPerAksara': null,
      'rawViramasPerAksara': null,
    };
  }
  final scalars = inspectUnicodeScalars(text)['scalars']! as List<int>;
  var rawVirama = 0;
  var zwjCount = 0;
  var zwnjCount = 0;
  for (final cp in scalars) {
    if (_viramaScalars.contains(cp)) {
      rawVirama++;
    } else if (cp == 0x200D) {
      zwjCount++;
    } else if (cp == 0x200C) {
      zwnjCount++;
    }
  }
  final units = aksaraRes['units']! as List<Map<String, Object?>>;
  var viramaBonds = 0;
  var conjunctBonds = 0;
  var conjunctClusters = 0;
  var terminalViramas = 0;
  var zwnjBroken = 0;
  for (final u in units) {
    final vb = u['viramaBonds']! as int;
    final cb = u['conjunctBonds']! as int;
    viramaBonds += vb;
    conjunctBonds += cb;
    if (cb > 0) conjunctClusters++;
    if (u['hasTerminalVirama']! as bool) terminalViramas++;
    if (u['zwnjBrokenVirama']! as bool) zwnjBroken++;
  }
  final malformedViramas = rawVirama - viramaBonds - terminalViramas;

  var whitespaceTokens = 0;
  var indicWords = 0;
  var inToken = false;
  var tokenHasAksara = false;
  for (final u in units) {
    if (u['category'] == 'whitespace') {
      if (inToken) {
        whitespaceTokens++;
        if (tokenHasAksara) indicWords++;
        inToken = false;
        tokenHasAksara = false;
      }
    } else {
      inToken = true;
      if (u['isAksara']! as bool) tokenHasAksara = true;
    }
  }
  if (inToken) {
    whitespaceTokens++;
    if (tokenHasAksara) indicWords++;
  }

  final aksaraCount = aksaraRes['count']! as int;
  final per100 = _ratioObj(conjunctBonds, indicWords,
      'conjunct-bonds-per-100-words', 'No Indic words supplied');
  if (per100['kind'] == 'observed') {
    per100['value'] = (per100['value']! as double) * 100.0;
  }
  return {
    'original': text,
    'status': 'observed',
    'policy': 'unicode-18.0-virama-conjunct-analysis',
    'formulaVersion': '1.0',
    'wordBoundaryPolicy': 'whitespace-delimited-aksara-tokens',
    'rawViramaCount': rawVirama,
    'conjunctBondCount': conjunctBonds,
    'conjunctClusterCount': conjunctClusters,
    'terminalViramaCount': terminalViramas,
    'zwnjBrokenViramaCount': zwnjBroken,
    'malformedViramaCount': malformedViramas,
    'zwjCount': zwjCount,
    'zwnjCount': zwnjCount,
    'aksaraCount': aksaraCount,
    'wordCount': indicWords,
    'whitespaceTokenCount': whitespaceTokens,
    'conjunctBondsPerWord': _ratioObj(conjunctBonds, indicWords,
        'conjunct-bonds-per-word', 'No Indic words supplied'),
    'conjunctBondsPer100Words': per100,
    'conjunctClustersPerAksara': _ratioObj(conjunctClusters, aksaraCount,
        'conjunct-clusters-per-aksara', 'No aksaras supplied'),
    'rawViramasPerAksara': _ratioObj(rawVirama, aksaraCount,
        'raw-viramas-per-aksara', 'No aksaras supplied'),
  };
}

/// Segments text into Unicode 18.0.0 Script runs without inferring language.
Map<String, Object?> inspectScriptSpans(String text) {
  final scalarRes = inspectUnicodeScalars(text);
  final scalars = scalarRes['scalars'] as List<int>?;
  if (scalars == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'unicodeVersion': '18.0.0',
      'spans': null,
      'spanCount': null,
      'scriptedSpanCount': null,
      'scriptTransitions': null,
      'scriptTransitionRate': null,
      'note':
          'Script spans identify Unicode Script properties only, not language or dialect',
    };
  }
  final scriptRanges = _loadIndicProperties()['scripts'] as List<dynamic>;
  final resolved = <String>[];
  String? lastExplicit;
  for (final cp in scalars) {
    final sc = _lookupRange(cp, scriptRanges) ?? 'Other';
    if (sc == 'Inherited') {
      resolved.add(lastExplicit ?? 'Inherited');
    } else {
      resolved.add(sc);
      if (sc != 'Common') lastExplicit = sc;
    }
  }
  final chars = scalars.map(String.fromCharCode).toList(growable: false);
  final spans = <Map<String, Object?>>[];
  var i = 0;
  final n = scalars.length;
  while (i < n) {
    final start = i;
    final sc = resolved[i];
    i++;
    while (i < n && resolved[i] == sc) {
      i++;
    }
    spans.add({
      'text': chars.sublist(start, i).join(),
      'start': start,
      'end': i,
      'script': sc,
    });
  }
  final scripted =
      spans.where((s) => _scriptedNames.contains(s['script'])).toList();
  var transitions = 0;
  for (var idx = 1; idx < scripted.length; idx++) {
    if (scripted[idx]['script'] != scripted[idx - 1]['script']) transitions++;
  }
  final pairCount = scripted.length > 1 ? scripted.length - 1 : 0;
  return {
    'original': text,
    'status': 'observed',
    'unicodeVersion': '18.0.0',
    'spans': spans,
    'spanCount': spans.length,
    'scriptedSpanCount': scripted.length,
    'scriptTransitions': transitions,
    'scriptTransitionRate': _ratioObj(
      transitions,
      pairCount,
      'transition-per-adjacent-scripted-span',
      'Fewer than two scripted spans',
    ),
    'note':
        'Script spans identify Unicode Script properties only, not language or dialect',
  };
}

/// Rule-based non-neural candidate identification over declared Latin schemes.
Map<String, Object?> detectLatinSchemes(String text) {
  final scalarRes = inspectUnicodeScalars(text);
  if (scalarRes['scalars'] == null) {
    return {
      'original': text,
      'kind': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'ambiguous': null,
      'bestCandidate': null,
      'compatibleSchemes': <String>[],
      'eliminatedSchemes': <String, List<String>>{},
      'evidence': <String>[],
    };
  }
  final nfc = unorm.nfc(text);
  final scriptSpans =
      (inspectScriptSpans(nfc)['spans'] as List<Map<String, Object?>>?) ?? [];
  final latinChars = <String>[];
  final nonNeutralNonLatin = <String>[];
  for (var idx = 0; idx < scriptSpans.length; idx++) {
    final span = scriptSpans[idx];
    final sc = span['script']! as String;
    final spanChars =
        (span['text']! as String).runes.map(String.fromCharCode).toList();
    if (sc == 'Latin') {
      for (final ch in spanChars) {
        if (!_commonNeutral.contains(ch)) latinChars.add(ch);
      }
    } else if (sc == 'Common') {
      final prevLat = idx > 0 && scriptSpans[idx - 1]['script'] == 'Latin';
      final nextLat = idx + 1 < scriptSpans.length &&
          scriptSpans[idx + 1]['script'] == 'Latin';
      for (final ch in spanChars) {
        if ((ch == '~' || ch == '^') && (prevLat || nextLat)) {
          latinChars.add(ch);
        } else if (!_commonNeutral.contains(ch)) {
          nonNeutralNonLatin.add(ch);
        }
      }
    } else {
      for (final ch in spanChars) {
        if (!_commonNeutral.contains(ch)) nonNeutralNonLatin.add(ch);
      }
    }
  }
  if (latinChars.isEmpty) {
    return {
      'original': text,
      'kind': 'unavailable',
      'reason': 'No Latin script characters supplied',
      'ambiguous': null,
      'bestCandidate': null,
      'compatibleSchemes': <String>[],
      'eliminatedSchemes': <String, List<String>>{},
      'evidence': <String>[],
    };
  }

  final eliminated = <String, List<String>>{};
  final evidence = <String>[];
  void checkRepertoire(String scheme, Set<String> allowed,
      {bool allowTildeCaret = false}) {
    final bad = <String>[];
    for (final ch in latinChars) {
      if (allowed.contains(ch)) continue;
      if (allowTildeCaret && (ch == '~' || ch == '^')) continue;
      if (!bad.contains(ch)) bad.add(ch);
    }
    if (bad.isNotEmpty) {
      eliminated[scheme] = ['Unsupported character(s): ${bad.join(' ')}'];
    }
  }

  checkRepertoire('strictIast', _strictIastChars);
  checkRepertoire('iso15919Core', _iso15919Chars);
  checkRepertoire('extendedIndic', _extendedIndicChars);
  checkRepertoire('harvardKyoto', _asciiLetters);
  checkRepertoire('itrans', _asciiLetters, allowTildeCaret: true);
  checkRepertoire('plainAscii', _asciiLetters);

  final chars = nfc.runes.map(String.fromCharCode).toList(growable: false);
  for (var idx = 1; idx < chars.length; idx++) {
    final prevCp = chars[idx - 1].codeUnitAt(0);
    if (prevCp >= 0x61 &&
        prevCp <= 0x7A &&
        _hkUpperTriggers.contains(chars[idx])) {
      evidence.add('mid-word uppercase ${chars[idx - 1]}${chars[idx]}');
      for (final nonHk in const [
        'strictIast',
        'iso15919Core',
        'extendedIndic',
        'plainAscii',
      ]) {
        eliminated
            .putIfAbsent(nonHk, () => [])
            .add('Mid-word Indic case marker: ${chars[idx - 1]}${chars[idx]}');
      }
      break;
    }
  }

  if (latinChars.any((ch) => ch.runes.first > 127)) {
    evidence.add('non-ASCII Latin diacritics present');
  }
  if (latinChars.any((ch) => ch == '~' || ch == '^')) {
    evidence.add('ITRANS tilde/caret marker present');
  }
  if (nonNeutralNonLatin.isNotEmpty) {
    evidence.add(
        'mixed non-Latin characters skipped: ${nonNeutralNonLatin.length}');
  }

  const allSchemes = <String>[
    'strictIast',
    'iso15919Core',
    'extendedIndic',
    'harvardKyoto',
    'itrans',
    'plainAscii',
  ];
  final compatible =
      allSchemes.where((s) => !eliminated.containsKey(s)).toList();
  if (compatible.isEmpty) {
    return {
      'original': text,
      'kind': 'unavailable',
      'reason':
          'No declared Latin transliteration scheme matches all characters',
      'ambiguous': false,
      'bestCandidate': null,
      'compatibleSchemes': <String>[],
      'eliminatedSchemes': eliminated,
      'evidence': evidence,
    };
  }
  if (compatible.length == 1) {
    return {
      'original': text,
      'kind': 'observed',
      'reason': null,
      'ambiguous': false,
      'bestCandidate': compatible[0],
      'compatibleSchemes': compatible,
      'eliminatedSchemes': eliminated,
      'evidence': evidence,
    };
  }
  return {
    'original': text,
    'kind': 'uncertain',
    'reason':
        'Multiple declared Latin schemes are compatible with the input characters',
    'ambiguous': true,
    'bestCandidate': null,
    'compatibleSchemes': compatible,
    'eliminatedSchemes': eliminated,
    'evidence': evidence,
  };
}

Map<String, Object> _analyzeAksaraPhonology(Map<String, Object?> unit) {
  final cps = (unit['text']! as String).runes.toList(growable: false);
  final hasAnusvara = cps.any(_anusvaraScalars.contains);
  final hasVisarga = cps.any(_visargaScalars.contains);
  final hasCandrabindu = cps.any(_candrabinduScalars.contains);
  final hasSukun = cps.contains(0x0AFA);
  final unverifiedVowel = cps.any(_unverifiedVowelScalars.contains);
  final iscRanges = _loadIndicProperties()['isc'] as List<dynamic>;
  var hasExplicitVowel = false;
  var baseWeight = 1;
  if (unit['category'] == 'om') {
    hasExplicitVowel = true;
    baseWeight = 2;
  } else if (cps.isNotEmpty && _longIndependentVowels.contains(cps[0])) {
    hasExplicitVowel = true;
    baseWeight = 2;
  } else if (cps.any(_longDependentSigns.contains)) {
    hasExplicitVowel = true;
    baseWeight = 2;
  } else if (cps.any(_shortDependentSigns.contains) ||
      (cps.isNotEmpty &&
          _lookupRange(cps[0], iscRanges) == 'Vowel_Independent')) {
    hasExplicitVowel = true;
    baseWeight = 1;
  }
  final hasTerm = unit['hasTerminalVirama']! as bool;
  final inherentVowel = !hasTerm &&
      !hasSukun &&
      !hasExplicitVowel &&
      unit['category'] == 'aksara';
  return {
    'hasAnusvara': hasAnusvara,
    'hasVisarga': hasVisarga,
    'hasCandrabindu': hasCandrabindu,
    'hasSukun': hasSukun,
    'hasExplicitVowel': hasExplicitVowel,
    'unverifiedVowel': unverifiedVowel,
    'inherentVowel': inherentVowel,
    'baseVowelWeight': (hasTerm || hasSukun) ? 0 : baseWeight,
  };
}

(
  Map<String, Object?>,
  List<Map<String, Object?>>,
  List<List<Map<String, Object?>>>
) _computeSyllablesAndMatras(
  String text, {
  String language = 'sanskrit',
  bool anusvaraAddsWeight = true,
  String schwaPolicy = 'language',
}) {
  if (!_syllableLanguages.contains(language)) {
    throw ArgumentError('Unsupported syllable language profile: $language');
  }
  final pol = schwaPolicy.toLowerCase();
  if (pol != 'language' && pol != 'final' && pol != 'none') {
    throw ArgumentError('Unsupported schwa policy: $schwaPolicy');
  }
  final aksRes = inspectAksaras(text);
  if (aksRes['status'] != 'observed') {
    return (aksRes, <Map<String, Object?>>[], <List<Map<String, Object?>>>[]);
  }
  final words = <List<Map<String, Object?>>>[];
  var curWord = <Map<String, Object?>>[];
  for (final u in aksRes['units']! as List<Map<String, Object?>>) {
    if (u['isAksara']! as bool) {
      curWord.add(u);
    } else if (curWord.isNotEmpty) {
      words.add(curWord);
      curWord = [];
    }
  }
  if (curWord.isNotEmpty) words.add(curWord);

  final syllables = <Map<String, Object?>>[];
  final wordSyllables = <List<Map<String, Object?>>>[];
  final delFinal = pol == 'final' ||
      (pol == 'language' && _schwaDeletingLanguages.contains(language));
  final delMedial =
      pol == 'language' && _schwaDeletingLanguages.contains(language);
  for (final wUnits in words) {
    final meta = wUnits.map(_analyzeAksaraPhonology).toList();
    final m = wUnits.length;
    final deleted = List<bool>.filled(m, false);
    if (delFinal && m >= 2) {
      final lastM = meta[m - 1];
      if ((lastM['inherentVowel']! as bool) &&
          (wUnits[m - 1]['conjunctBonds']! as int) == 0 &&
          !(lastM['hasAnusvara']! as bool) &&
          !(lastM['hasVisarga']! as bool) &&
          !(lastM['hasCandrabindu']! as bool)) {
        deleted[m - 1] = true;
      }
    }
    if (delMedial && m >= 3) {
      for (var idx = 1; idx < m - 1; idx++) {
        final curM = meta[idx];
        final prevM = meta[idx - 1];
        final nextM = meta[idx + 1];
        if ((curM['inherentVowel']! as bool) &&
            (wUnits[idx]['conjunctBonds']! as int) == 0 &&
            !(curM['hasAnusvara']! as bool) &&
            !(curM['hasVisarga']! as bool) &&
            !(curM['hasCandrabindu']! as bool) &&
            !deleted[idx - 1] &&
            (prevM['baseVowelWeight']! as int) > 0 &&
            (nextM['hasExplicitVowel']! as bool) &&
            !deleted[idx + 1]) {
          deleted[idx] = true;
        }
      }
    }
    final wSyls = <Map<String, Object?>>[];
    for (var idx = 0; idx < m; idx++) {
      final u = wUnits[idx];
      final curM = meta[idx];
      final isDead = (u['hasTerminalVirama']! as bool) ||
          (curM['hasSukun']! as bool) ||
          deleted[idx];
      if (isDead) {
        if (wSyls.isNotEmpty) {
          final prevS = wSyls.last;
          prevS['text'] = '${prevS['text']! as String}${u['text']! as String}';
          prevS['end'] = u['end'];
          prevS['closedByCoda'] = true;
          if (prevS['classified'] == true) {
            prevS['closureWeight'] = 1;
            final vw = prevS['vowelWeight']! as int;
            final mat = vw + 1 > 2 ? 2 : vw + 1;
            prevS['matra'] = mat;
            prevS['weight'] = mat == 2 ? 'G' : 'L';
          }
        } else {
          wSyls.add({
            'text': u['text'],
            'start': u['start'],
            'end': u['end'],
            'script': u['script'],
            'classified': false,
            'vowelWeight': null,
            'closureWeight': null,
            'matra': null,
            'weight': null,
            'closedByCoda': true,
          });
        }
        continue;
      }
      final vW = curM['baseVowelWeight']! as int;
      var cW = 0;
      if ((curM['hasVisarga']! as bool) ||
          (anusvaraAddsWeight && (curM['hasAnusvara']! as bool))) {
        cW = 1;
      } else if (idx + 1 < m &&
          (wUnits[idx + 1]['conjunctBonds']! as int) > 0) {
        cW = 1;
      }
      if (curM['unverifiedVowel'] == true) {
        wSyls.add({
          'text': u['text'],
          'start': u['start'],
          'end': u['end'],
          'script': u['script'],
          'classified': false,
          'vowelWeight': null,
          'closureWeight': null,
          'matra': null,
          'weight': null,
          'closedByCoda': cW > 0,
        });
        continue;
      }
      final matra = vW + cW > 2 ? 2 : vW + cW;
      wSyls.add({
        'text': u['text'],
        'start': u['start'],
        'end': u['end'],
        'script': u['script'],
        'classified': true,
        'vowelWeight': vW,
        'closureWeight': cW,
        'matra': matra,
        'weight': matra == 2 ? 'G' : 'L',
        'closedByCoda': cW > 0,
      });
    }
    wordSyllables.add(wSyls);
    syllables.addAll(wSyls);
  }
  return (aksRes, syllables, wordSyllables);
}

/// Segments Indic words into spoken/phonological syllables under a declared profile.
Map<String, Object?> inspectSyllables(
  String text, {
  String language = 'sanskrit',
  String schwaPolicy = 'language',
}) {
  final (aksRes, syllables, wordSyllables) = _computeSyllablesAndMatras(
    text,
    language: language,
    schwaPolicy: schwaPolicy,
  );
  if (aksRes['status'] != 'observed') {
    return {
      'original': text,
      'status': 'unavailable',
      'language': language,
      'policy': 'profile-syllabification-$language',
      'count': null,
      'wordCount': null,
      'polysyllabicWordCount': null,
      'syllables': null,
    };
  }
  final poly = wordSyllables
      .where((ws) => ws.where((s) => s['classified']! as bool).length > 2)
      .length;
  return {
    'original': text,
    'status': 'observed',
    'language': language,
    'policy': 'profile-syllabification-$language',
    'count': syllables.length,
    'wordCount': wordSyllables.length,
    'polysyllabicWordCount': poly,
    'syllables': [
      for (final s in syllables)
        {
          'text': s['text'],
          'start': s['start'],
          'end': s['end'],
          'script': s['script'],
          'classified': s['classified'],
        }
    ],
  };
}

/// Computes Laghu/Guru syllable weights and quantitative matra total M(w).
Map<String, Object?> inspectMatras(
  String text, {
  String language = 'sanskrit',
  bool anusvaraAddsWeight = true,
  String schwaPolicy = 'language',
}) {
  final (aksRes, syllables, _) = _computeSyllablesAndMatras(
    text,
    language: language,
    anusvaraAddsWeight: anusvaraAddsWeight,
    schwaPolicy: schwaPolicy,
  );
  if (aksRes['status'] != 'observed') {
    return {
      'original': text,
      'status': 'unavailable',
      'language': language,
      'anusvaraAddsWeight': anusvaraAddsWeight,
      'policy': 'panini-pingala-matra-weight',
      'formulaVersion': '1.0',
      'matraCount': null,
      'classifiedSyllableCount': null,
      'uncertainSyllableCount': null,
      'laghuCount': null,
      'guruCount': null,
      'pattern': null,
      'syllables': null,
    };
  }
  final classified = syllables.where((s) => s['classified']! as bool).toList();
  final uncertain = syllables.length - classified.length;
  final laghu = classified.where((s) => s['weight'] == 'L').length;
  final guru = classified.where((s) => s['weight'] == 'G').length;
  final matraTotal =
      classified.fold<int>(0, (acc, s) => acc + (s['matra']! as int));
  var status = 'observed';
  int? reportedTotal = matraTotal;
  if (syllables.isEmpty) {
    status = 'unavailable';
    reportedTotal = null;
  } else if (uncertain > 0) {
    status = 'uncertain';
    reportedTotal = null;
  }
  return {
    'original': text,
    'status': status,
    'language': language,
    'anusvaraAddsWeight': anusvaraAddsWeight,
    'policy': 'panini-pingala-matra-weight',
    'formulaVersion': '1.0',
    'matraCount': reportedTotal,
    'classifiedSyllableCount': classified.length,
    'uncertainSyllableCount': uncertain,
    'laghuCount': laghu,
    'guruCount': guru,
    'pattern': syllables.map((s) => (s['weight'] as String?) ?? '?').join(),
    'syllables': syllables,
  };
}

/// Identifies which roadmap offset-divergence causes occur between source and target.
Map<String, Object?> classifyOffsetDivergence(String source, String target) {
  final srcS = inspectUnicodeScalars(source)['scalars'] as List<int>?;
  final tgtS = inspectUnicodeScalars(target)['scalars'] as List<int>?;
  if (srcS == null || tgtS == null) {
    return {
      'source': source,
      'target': target,
      'status': 'unavailable',
      'sourceScalarCount': null,
      'targetScalarCount': null,
      'causes': <String>[],
    };
  }
  final causes = <String>[];
  if (srcS.length != tgtS.length) causes.add('scalar-length-divergence');
  if (srcS.any(_viramaScalars.contains) || tgtS.any(_viramaScalars.contains)) {
    causes.add('conjunct-expansion-contraction');
  }
  if (unorm.nfc(source) != source || unorm.nfc(target) != target) {
    causes.add('unicode-normalization-difference');
  }
  if (srcS.any(_khojaMarkScalars.contains) ||
      tgtS.any(_khojaMarkScalars.contains)) {
    causes.add('post-vowel-khoja-ordering');
  }
  if (srcS.any(_vedicAccentScalars.contains) ||
      tgtS.any((cp) => cp >= 0x0300 && cp <= 0x030F)) {
    causes.add('vedic-accent-reattachment');
  }
  if (tgtS.any((cp) => cp >= 0xE0001 && cp <= 0xE007F)) {
    causes.add('embedded-exact-source-metadata');
  }
  if (source.contains('  ') ||
      target.contains('  ') ||
      source.trim() != source ||
      target.trim() != target) {
    causes.add('whitespace-or-override-change');
  }
  final srcAks = (inspectAksaras(source)['count'] as int?) ?? 0;
  if (srcAks > 0 && RegExp('[a-zA-Z]').hasMatch(target)) {
    causes.add('schwa-or-vowel-length-rewriting');
  }
  return {
    'source': source,
    'target': target,
    'status': 'observed',
    'sourceScalarCount': srcS.length,
    'targetScalarCount': tgtS.length,
    'causes': causes,
  };
}

/// Reports declared conversion loss and exact-source recovery requirements.
Map<String, Object?> inspectConversionLoss(
  String source,
  String rendered,
  String profile, {
  String direction = 'brahmic_to_latin',
}) {
  final srcS = inspectUnicodeScalars(source)['scalars'] as List<int>?;
  final tgtS = inspectUnicodeScalars(rendered)['scalars'] as List<int>?;
  if (srcS == null || tgtS == null) {
    return {
      'source': source,
      'rendered': rendered,
      'profile': profile,
      'direction': direction,
      'kind': 'unavailable',
      'renderingIsInjective': null,
      'hasEmbeddedMetadata': null,
      'requiresEnvelopeForExactRecovery': null,
      'collapsedDistinctions': <String>[],
    };
  }
  final hasMeta = tgtS.any((cp) => cp >= 0xE0001 && cp <= 0xE007F);
  final collapsed = <String>[];
  var injective =
      const {'strictIast', 'iso15919Core', 'extendedIndic'}.contains(profile);
  if (const {'hunterian', 'plainEnglish'}.contains(profile)) {
    injective = false;
    collapsed.addAll(const [
      'vowel-length-neutralization',
      'diacritic-place-collapse',
      'schwa-deletion',
    ]);
  }
  if (direction == 'deva_to_gujr') {
    const fallbacks = <(int, String)>[
      (0x0900, 'inverted-candrabindu-fallback'),
      (0x0904, 'awadhi-short-a-fallback'),
      (0x094E, 'prishthamatra-e-fallback'),
      (0x0978, 'marwari-dda-fallback'),
      (0x097D, 'glottal-stop-to-avagraha-fallback'),
      (0xA8FD, 'jain-om-fallback'),
    ];
    for (final (cp, label) in fallbacks) {
      if (srcS.contains(cp)) {
        injective = false;
        collapsed.add(label);
      }
    }
  } else if (direction == 'gujr_to_deva') {
    if (srcS.any((cp) => cp >= 0x0AFB && cp <= 0x0AFF)) {
      injective = false;
      collapsed.add('khoja-mark-fallback');
    }
  } else if (direction == 'brahmic_to_latin') {
    const shared = <int>{
      0x0900,
      0xA8FD,
      0x094E,
      0x0953,
      0x0954,
      0x097D,
      0x0ABD,
    };
    if (srcS.any(shared.contains)) {
      injective = false;
      collapsed.add('shared-iast-token-overlap');
    }
    if (srcS.any((cp) => cp == 0x090B || cp == 0x090C || cp == 0x0933) &&
        profile == 'extendedIndic') {
      collapsed.add('vocalic-liquid-retroflex-overlap-unless-iso15919');
    }
  }
  return {
    'source': source,
    'rendered': rendered,
    'profile': profile,
    'direction': direction,
    'kind': 'observed',
    'renderingIsInjective': injective,
    'hasEmbeddedMetadata': hasMeta,
    'requiresEnvelopeForExactRecovery': !injective && !hasMeta,
    'collapsedDistinctions': collapsed,
  };
}

/// Groups Indic aksaras with Vedic/Khoja modifiers into atomic scalar intervals.
Map<String, Object?> inspectAtomicGroups(String text) {
  final aksRes = inspectAksaras(text);
  if (aksRes['status'] != 'observed') {
    return {
      'original': text,
      'status': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'groupCount': null,
      'atomicGroupCount': null,
      'vedicGroupCount': null,
      'khojaGroupCount': null,
      'groups': null,
      'identityPartition': null,
    };
  }
  final units = aksRes['units']! as List<Map<String, Object?>>;
  final groups = <Map<String, Object?>>[];
  final identityPartition = <List<int>>[];
  var atomicCount = 0;
  var vedicCount = 0;
  var khojaCount = 0;
  for (final unit in units) {
    final unitText = unit['text']! as String;
    final start = unit['start']! as int;
    final end = unit['end']! as int;
    final scalars = unitText.runes.toList(growable: false);
    final hasVedic = scalars.any(_vedicAccentScalars.contains);
    final hasKhoja = scalars.any(_khojaMarkScalars.contains);
    final requiresAtomic = (end - start > 1) || hasVedic || hasKhoja;
    if (requiresAtomic) atomicCount += 1;
    if (hasVedic) vedicCount += 1;
    if (hasKhoja) khojaCount += 1;
    String? reason;
    if (hasVedic && hasKhoja) {
      reason = 'vedic-and-khoja-reordering';
    } else if (hasVedic) {
      reason = 'vedic-accent-reattachment';
    } else if (hasKhoja) {
      reason = 'post-vowel-khoja-ordering';
    } else if (end - start > 1) {
      reason = 'multi-scalar-aksara-or-grapheme';
    }
    groups.add({
      'text': unitText,
      'start': start,
      'end': end,
      'script': unit['script'],
      'hasVedicMark': hasVedic,
      'hasKhojaMark': hasKhoja,
      'requiresAtomicGrouping': requiresAtomic,
      'reason': reason,
    });
    identityPartition.add([start, end, start, end]);
  }
  return {
    'original': text,
    'status': 'observed',
    'reason': null,
    'groupCount': groups.length,
    'atomicGroupCount': atomicCount,
    'vedicGroupCount': vedicCount,
    'khojaGroupCount': khojaCount,
    'groups': groups,
    'identityPartition': identityPartition,
  };
}

/// Parses opt-in delimiter-marked protected spans with escaping and scalar alignment.
Map<String, Object?> parseProtectedSpans(
  String text, {
  String openDelimiter = '[[',
  String closeDelimiter = ']]',
  String escape = r'\',
}) {
  if (openDelimiter.isEmpty ||
      closeDelimiter.isEmpty ||
      openDelimiter == closeDelimiter) {
    throw ArgumentError(
        'Open and close delimiters must be distinct non-empty strings');
  }
  if (escape.isNotEmpty &&
      (escape == openDelimiter || escape == closeDelimiter)) {
    throw ArgumentError('Escape token must differ from delimiters');
  }
  final srcRes = inspectUnicodeScalars(text);
  final openRes = inspectUnicodeScalars(openDelimiter);
  final closeRes = inspectUnicodeScalars(closeDelimiter);
  final escRes = inspectUnicodeScalars(escape);
  final openS = openRes['scalars'] as List<int>?;
  final closeS = closeRes['scalars'] as List<int>?;
  final escS = escRes['scalars'] as List<int>?;
  if (openS == null || closeS == null || escS == null) {
    throw ArgumentError(
        'Delimiters and escape must be valid Unicode scalar strings');
  }
  final scalars = srcRes['scalars'] as List<int>?;
  if (scalars == null) {
    return {
      'original': text,
      'strippedText': null,
      'status': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'issueOffset': null,
      'openDelimiter': openDelimiter,
      'closeDelimiter': closeDelimiter,
      'escape': escape,
      'spans': null,
      'scalarPartition': null,
    };
  }
  final n = scalars.length;
  final oLen = openS.length;
  final cLen = closeS.length;
  final eLen = escS.length;
  bool matches(int pos, List<int> seq) {
    if (pos + seq.length > n) return false;
    for (var k = 0; k < seq.length; k++) {
      if (scalars[pos + k] != seq[k]) return false;
    }
    return true;
  }

  final spans = <Map<String, Object?>>[];
  final partition = <List<int>>[];
  final strippedScalars = <int>[];
  var inProtected = false;
  var segOrigStart = 0;
  var segOutStart = 0;
  var segScalars = <int>[];
  var pos = 0;
  while (pos < n) {
    if (eLen > 0 && matches(pos, escS)) {
      final after = pos + eLen;
      List<int>? tok;
      for (final cand in [escS, openS, closeS]) {
        if (matches(after, cand)) {
          tok = cand;
          break;
        }
      }
      if (tok != null) {
        final outPos = strippedScalars.length;
        strippedScalars.addAll(tok);
        segScalars.addAll(tok);
        partition.add([pos, after + tok.length, outPos, outPos + tok.length]);
        pos = after + tok.length;
        continue;
      }
    }
    if (matches(pos, openS)) {
      if (inProtected) {
        return {
          'original': text,
          'strippedText': null,
          'status': 'unavailable',
          'reason': 'Nested protected delimiter',
          'issueOffset': pos,
          'openDelimiter': openDelimiter,
          'closeDelimiter': closeDelimiter,
          'escape': escape,
          'spans': null,
          'scalarPartition': null,
        };
      }
      if (segScalars.isNotEmpty || pos > segOrigStart) {
        spans.add({
          'kind': 'convertible',
          'text': String.fromCharCodes(segScalars),
          'originalStart': segOrigStart,
          'originalEnd': pos,
          'strippedStart': segOutStart,
          'strippedEnd': strippedScalars.length,
        });
      }
      final outPos = strippedScalars.length;
      partition.add([pos, pos + oLen, outPos, outPos]);
      inProtected = true;
      segOrigStart = pos;
      segOutStart = outPos;
      segScalars = <int>[];
      pos += oLen;
      continue;
    }
    if (matches(pos, closeS)) {
      if (!inProtected) {
        return {
          'original': text,
          'strippedText': null,
          'status': 'unavailable',
          'reason': 'Unexpected closing protected delimiter',
          'issueOffset': pos,
          'openDelimiter': openDelimiter,
          'closeDelimiter': closeDelimiter,
          'escape': escape,
          'spans': null,
          'scalarPartition': null,
        };
      }
      final outPos = strippedScalars.length;
      spans.add({
        'kind': 'protected',
        'text': String.fromCharCodes(segScalars),
        'originalStart': segOrigStart,
        'originalEnd': pos + cLen,
        'strippedStart': segOutStart,
        'strippedEnd': outPos,
      });
      partition.add([pos, pos + cLen, outPos, outPos]);
      inProtected = false;
      segOrigStart = pos + cLen;
      segOutStart = outPos;
      segScalars = <int>[];
      pos += cLen;
      continue;
    }
    final cp = scalars[pos];
    final outPos = strippedScalars.length;
    strippedScalars.add(cp);
    segScalars.add(cp);
    partition.add([pos, pos + 1, outPos, outPos + 1]);
    pos += 1;
  }
  if (inProtected) {
    return {
      'original': text,
      'strippedText': null,
      'status': 'unavailable',
      'reason': 'Unclosed protected delimiter',
      'issueOffset': segOrigStart,
      'openDelimiter': openDelimiter,
      'closeDelimiter': closeDelimiter,
      'escape': escape,
      'spans': null,
      'scalarPartition': null,
    };
  }
  if (segScalars.isNotEmpty || pos > segOrigStart) {
    spans.add({
      'kind': 'convertible',
      'text': String.fromCharCodes(segScalars),
      'originalStart': segOrigStart,
      'originalEnd': pos,
      'strippedStart': segOutStart,
      'strippedEnd': strippedScalars.length,
    });
  }
  return {
    'original': text,
    'strippedText': String.fromCharCodes(strippedScalars),
    'status': 'observed',
    'reason': null,
    'issueOffset': null,
    'openDelimiter': openDelimiter,
    'closeDelimiter': closeDelimiter,
    'escape': escape,
    'spans': spans,
    'scalarPartition': partition,
  };
}

const Map<String, (String, String)?> _accessibilityLangMap = {
  'auto': null,
  'sanskrit': ('sa', 'Devanagari'),
  'hindi': ('hi', 'Devanagari'),
  'awadhi': ('awa', 'Devanagari'),
  'braj': ('bra', 'Devanagari'),
  'prakrit': ('pra', 'Devanagari'),
  'gujarati': ('gu', 'Gujarati'),
  'english': ('en', 'Latin'),
};

bool _isRtlScalar(int cp) =>
    (cp >= 0x0590 && cp <= 0x05FF) ||
    (cp >= 0x0600 && cp <= 0x06FF) ||
    (cp >= 0x0750 && cp <= 0x077F) ||
    (cp >= 0x08A0 && cp <= 0x08FF) ||
    (cp >= 0xFB50 && cp <= 0xFDFF) ||
    (cp >= 0xFE70 && cp <= 0xFEFF);

/// Builds logical reading-order runs with script/BCP-47 metadata without bidi reordering.
Map<String, Object?> inspectAccessibilityMetadata(String text,
    [String language = 'auto']) {
  final langKey = language.toLowerCase();
  if (!_accessibilityLangMap.containsKey(langKey)) {
    throw ArgumentError(
        'Unsupported accessibility language declaration: $language');
  }
  final scalarRes = inspectUnicodeScalars(text);
  if (scalarRes['scalars'] == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'declaredLanguage': langKey,
      'bidiReorderingApplied': false,
      'hasMixedDirectionality': null,
      'paragraphCount': null,
      'lineCount': null,
      'runs': null,
    };
  }
  final lines = text.split('\n');
  final runs = <Map<String, Object?>>[];
  var paragraphIdx = 0;
  var inParagraph = false;
  var scalarCursor = 0;
  var readingIdx = 0;
  var hasLtr = false;
  var hasRtl = false;
  final langCfg = _accessibilityLangMap[langKey];
  for (var lineIdx = 0; lineIdx < lines.length; lineIdx++) {
    final line = lines[lineIdx];
    if (line.trim().isEmpty) {
      if (inParagraph) {
        paragraphIdx += 1;
        inParagraph = false;
      }
    } else {
      inParagraph = true;
      final spanRes = inspectScriptSpans(line);
      final lineSpans = spanRes['spans']! as List<Map<String, Object?>>;
      for (final span in lineSpans) {
        final runText = span['text']! as String;
        final runScalars = runText.runes;
        final hasRtlRun = runScalars.any(_isRtlScalar);
        final script = span['script']! as String;
        final hasLtrRun =
            script == 'Devanagari' || script == 'Gujarati' || script == 'Latin';
        var directionality = 'neutral';
        if (hasRtlRun && !hasLtrRun) {
          directionality = 'rtl';
          hasRtl = true;
        } else if (hasLtrRun && !hasRtlRun) {
          directionality = 'ltr';
          hasLtr = true;
        } else if (hasLtrRun && hasRtlRun) {
          directionality = 'mixed';
          hasLtr = true;
          hasRtl = true;
        }
        final bcp47 =
            langCfg != null && script == langCfg.$2 ? langCfg.$1 : 'und';
        runs.add({
          'readingOrderIndex': readingIdx,
          'paragraphIndex': paragraphIdx,
          'lineIndex': lineIdx,
          'text': runText,
          'start': scalarCursor + (span['start']! as int),
          'end': scalarCursor + (span['end']! as int),
          'script': script,
          'bcp47LanguageTag': bcp47,
          'directionality': directionality,
        });
        readingIdx += 1;
      }
    }
    scalarCursor += line.runes.length + (lineIdx + 1 < lines.length ? 1 : 0);
  }
  final paraCount = paragraphIdx + (inParagraph ? 1 : 0);
  return {
    'original': text,
    'status': 'observed',
    'reason': null,
    'declaredLanguage': langKey,
    'bidiReorderingApplied': false,
    'hasMixedDirectionality': hasLtr && hasRtl,
    'paragraphCount': paraCount,
    'lineCount': lines.length,
    'runs': runs,
  };
}
