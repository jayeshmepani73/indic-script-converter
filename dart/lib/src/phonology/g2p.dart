import 'package:unorm_dart/unorm_dart.dart' as unorm;

import '../../indic_inspection.dart';
import '../../text_inspection.dart';

const Set<String> _g2pSupportedLanguages = {
  'sanskrit',
  'hindi',
  'gujarati',
  'awadhi',
  'braj',
  'prakrit',
};
const Set<String> _g2pSchwaPolicies = {'language', 'final', 'none'};
const Set<String> _g2pSchwaDeleting = {'hindi', 'gujarati'};

const Map<String, String> _g2pConsonantsIpa = {
  'क': 'k',
  'ख': 'kʰ',
  'ग': 'ɡ',
  'घ': 'ɡʱ',
  'ङ': 'ŋ',
  'च': 't͡ʃ',
  'छ': 't͡ʃʰ',
  'ज': 'd͡ʒ',
  'झ': 'd͡ʒʱ',
  'ञ': 'ɲ',
  'ट': 'ʈ',
  'ठ': 'ʈʰ',
  'ड': 'ɖ',
  'ढ': 'ɖʱ',
  'ण': 'ɳ',
  'त': 't̪',
  'थ': 't̪ʰ',
  'द': 'd̪',
  'ध': 'd̪ʱ',
  'न': 'n̪',
  'प': 'p',
  'फ': 'pʰ',
  'ब': 'b',
  'भ': 'bʱ',
  'म': 'm',
  'य': 'j',
  'र': 'ɾ',
  'ल': 'l',
  'ळ': 'ɭ',
  'ऴ': 'ɻ',
  'व': 'ʋ',
  'श': 'ʃ',
  'ष': 'ʂ',
  'स': 's',
  'ह': 'ɦ',
  'क़': 'q',
  'ख़': 'x',
  'ग़': 'ɣ',
  'ज़': 'z',
  'ड़': 'ɽ',
  'ढ़': 'ɽʱ',
  'फ़': 'f',
  'य़': 'j',
  'ऩ': 'n',
  'ऱ': 'r',
  'ॹ': 'ʒ',
  'ॺ': 'j',
  'ॸ': 'ɖ',
  'ॻ': 'ɠ',
  'ॼ': 'ʄ',
  'ॾ': 'ᶑ',
  'ॿ': 'ɓ',
  'ક': 'k',
  'ખ': 'kʰ',
  'ગ': 'ɡ',
  'ઘ': 'ɡʱ',
  'ઙ': 'ŋ',
  'ચ': 't͡ʃ',
  'છ': 't͡ʃʰ',
  'જ': 'd͡ʒ',
  'ઝ': 'd͡ʒʱ',
  'ઞ': 'ɲ',
  'ટ': 'ʈ',
  'ઠ': 'ʈʰ',
  'ડ': 'ɖ',
  'ઢ': 'ɖʱ',
  'ણ': 'ɳ',
  'ત': 't̪',
  'થ': 't̪ʰ',
  'દ': 'd̪',
  'ધ': 'd̪ʱ',
  'ન': 'n̪',
  'પ': 'p',
  'ફ': 'pʰ',
  'બ': 'b',
  'ભ': 'bʱ',
  'મ': 'm',
  'ય': 'j',
  'ર': 'ɾ',
  'લ': 'l',
  'ળ': 'ɭ',
  'વ': 'ʋ',
  'શ': 'ʃ',
  'ષ': 'ʂ',
  'સ': 's',
  'હ': 'ɦ',
  'ૹ': 'ʒ',
};

const Map<String, String> _g2pNuktaPairs = {
  'क\u093c': 'q',
  'ख\u093c': 'x',
  'ग\u093c': 'ɣ',
  'ज\u093c': 'z',
  'ड\u093c': 'ɽ',
  'ढ\u093c': 'ɽʱ',
  'फ\u093c': 'f',
  'ક\u0abc': 'q',
  'ખ\u0abc': 'x',
  'ગ\u0abc': 'ɣ',
  'જ\u0abc': 'z',
  'ડ\u0abc': 'ɽ',
  'ઢ\u0abc': 'ɽʱ',
  'ફ\u0abc': 'f',
  'બ\u0abc': 'ɓ',
};

const Map<String, String> _g2pKhojaMap = {
  'સ૾': 'θ',
  'ઝ૾': 'ð',
  'ઝ૿': 'zˤ',
  'ક૽': 'q',
  'ખ૽': 'x',
  'ગ૽': 'ɣ',
  'ત૽': 'tˤ',
  'સ૽': 'sˤ',
  'ઝ૽': 'dˤ',
  'હ૽': 'ħ',
};

const Set<String> _g2pViramas = {'्', '્'};
const Set<String> _g2pNuktas = {'़', '઼'};
const Set<String> _g2pAnusvaras = {'ं', 'ં'};
const Set<String> _g2pVisargas = {'ः', 'ઃ'};
const Set<String> _g2pCandrabindus = {'ँ', 'ઁ', 'ऀ'};
const Set<String> _g2pOmChars = {'ॐ', 'ૐ', 'ꣽ'};
const Set<String> _g2pFormatControls = {'\u200c', '\u200d', '\u034f'};
const Set<String> _g2pUncertainVowels = {
  'ऄ',
  'ऎ',
  'ऒ',
  'ऍ',
  'ऑ',
  'ॲ',
  'ॳ',
  'ॴ',
  'ॵ',
  'ॶ',
  'ॷ',
  'ꣾ',
  'ꣿ',
  'ॅ',
  'ॉ',
  'ॆ',
  'ॊ',
  'ऺ',
  'ऻ',
  'ॏ',
  'ॕ',
  'ॖ',
  'ॗ',
  'ઍ',
  'ૅ',
  'ઑ',
  'ૉ',
};
const Set<String> _g2pVowelChars = {
  'अ',
  'आ',
  'इ',
  'ई',
  'उ',
  'ऊ',
  'ऋ',
  'ॠ',
  'ऌ',
  'ए',
  'ऐ',
  'ओ',
  'औ',
  'ऍ',
  'ऑ',
  'ऎ',
  'ऒ',
  'ॲ',
  'ऄ',
  'ॳ',
  'ॴ',
  'ॵ',
  'ॶ',
  'ॷ',
  'ꣾ',
  'અ',
  'આ',
  'ઇ',
  'ઈ',
  'ઉ',
  'ઊ',
  'ઋ',
  'ૠ',
  'ઌ',
  'એ',
  'ઐ',
  'ઓ',
  'ઔ',
  'ઍ',
  'ઑ',
  'ा',
  'ि',
  'ी',
  'ु',
  'ू',
  'ृ',
  'ॄ',
  'ॢ',
  'े',
  'ै',
  'ो',
  'ौ',
  'ॅ',
  'ॉ',
  'ॆ',
  'ॊ',
  'ऺ',
  'ऻ',
  'ॏ',
  'ॕ',
  'ॖ',
  'ॗ',
  'ꣿ',
  'ા',
  'િ',
  'ી',
  'ુ',
  'ૂ',
  'ૃ',
  'ૄ',
  'ૢ',
  'ે',
  'ૈ',
  'ો',
  'ૌ',
  'ૅ',
  'ૉ',
};

bool _g2pIsViramaEnd(List<String> chars, int idx) {
  for (var j = idx + 1; j < chars.length; j++) {
    if (!_g2pFormatControls.contains(chars[j])) return false;
  }
  return true;
}

(String, List<String>, String?) _g2pVowelIpa(String? ch, String language) {
  final shortA =
      const {'sanskrit', 'prakrit', 'awadhi', 'braj'}.contains(language)
          ? 'a'
          : 'ə';
  if (ch == null || ch == 'अ' || ch == 'અ') return (shortA, <String>[], null);
  if ('आाઆા'.contains(ch)) return ('aː', <String>[], null);
  if ('इिઇિ'.contains(ch)) {
    if (language == 'gujarati') {
      return ('i', <String>['ɪ'], 'gujarati-vowel-length-neutralization');
    }
    return (
      const {'sanskrit', 'prakrit'}.contains(language) ? 'i' : 'ɪ',
      <String>[],
      null
    );
  }
  if ('ईीઈી'.contains(ch)) {
    if (language == 'gujarati') {
      return ('i', <String>['iː'], 'gujarati-vowel-length-neutralization');
    }
    return ('iː', <String>[], null);
  }
  if ('उुઉુ'.contains(ch)) {
    if (language == 'gujarati') {
      return ('u', <String>['ʊ'], 'gujarati-vowel-length-neutralization');
    }
    return (
      const {'sanskrit', 'prakrit'}.contains(language) ? 'u' : 'ʊ',
      <String>[],
      null
    );
  }
  if ('ऊूઊૂ'.contains(ch)) {
    if (language == 'gujarati') {
      return ('u', <String>['uː'], 'gujarati-vowel-length-neutralization');
    }
    return ('uː', <String>[], null);
  }
  if ('ऋृઋૃ'.contains(ch)) {
    if (language == 'sanskrit') return ('r̩', <String>[], null);
    return ('ɾɪ', <String>['ɾʊ', 'r̩'], 'vocalic-r-modern-realization');
  }
  if ('ॠॄૠૄ'.contains(ch)) return ('r̩ː', <String>[], null);
  if ('ऌॢઌૢ'.contains(ch)) return ('l̩', <String>[], null);
  if ('एेએે'.contains(ch)) return ('eː', <String>[], null);
  if ('ऐैઐૈ'.contains(ch)) {
    if (const {'sanskrit', 'prakrit'}.contains(language)) {
      return ('aːi', <String>['əi'], null);
    }
    return ('ɛː', <String>['əɪ'], 'diphthong-monophthong-variation');
  }
  if ('ओोઓો'.contains(ch)) return ('oː', <String>[], null);
  if ('औौઔૌ'.contains(ch)) {
    if (const {'sanskrit', 'prakrit'}.contains(language)) {
      return ('aːu', <String>['əu'], null);
    }
    return ('ɔː', <String>['əʊ'], 'diphthong-monophthong-variation');
  }
  if ('ऍॅॲઍ'.contains(ch)) {
    return ('æ', <String>['ɛ'], 'candra-vowel-quality-depends-on-profile');
  }
  if ('ऑॉઑ'.contains(ch)) {
    return ('ɔ', <String>['ɒ'], 'candra-vowel-quality-depends-on-profile');
  }
  if ('ऎॆऄ'.contains(ch)) {
    return ('e', <String>['ɛ'], 'regional-short-e-profile-dependent');
  }
  if ('ऒॊ'.contains(ch)) {
    return ('o', <String>['ɔ'], 'regional-short-o-profile-dependent');
  }
  return (shortA, <String>[], 'unmapped-extended-vowel');
}

class _G2pAksara {
  const _G2pAksara({
    required this.onsetIpa,
    required this.vowelIpa,
    required this.hasInherent,
    required this.hasExplicit,
    required this.hasNasal,
    required this.hasVisarga,
    required this.alts,
    required this.reasons,
  });

  final String onsetIpa;
  final String vowelIpa;
  final bool hasInherent;
  final bool hasExplicit;
  final bool hasNasal;
  final bool hasVisarga;
  final List<String> alts;
  final List<String> reasons;
}

_G2pAksara _parseAksaraIpa(String unitText, String language) {
  final chars = unorm
      .nfd(unitText)
      .runes
      .map(String.fromCharCode)
      .toList(growable: false);
  if (chars.any(_g2pOmChars.contains)) {
    return const _G2pAksara(
      onsetIpa: '',
      vowelIpa: 'oːm',
      hasInherent: false,
      hasExplicit: true,
      hasNasal: false,
      hasVisarga: false,
      alts: [],
      reasons: [],
    );
  }
  if (unitText == 'ऽ' || unitText == 'ઽ') {
    return const _G2pAksara(
      onsetIpa: '',
      vowelIpa: '',
      hasInherent: false,
      hasExplicit: false,
      hasNasal: false,
      hasVisarga: false,
      alts: [],
      reasons: [],
    );
  }
  final onsetParts = <String>[];
  String? vowelChar;
  var hasViramaEnd = false;
  final hasSukun = chars.contains('ૺ');
  final hasAnusvara = chars.any(_g2pAnusvaras.contains);
  final hasVisarga = chars.any(_g2pVisargas.contains);
  final hasCandrabindu = chars.any(_g2pCandrabindus.contains);
  final alts = <String>[];
  final reasons = <String>[];

  var i = 0;
  final n = chars.length;
  String? lastConsonantChar;
  var lastConsonantIdx = -1;
  while (i < n) {
    final ch = chars[i];
    if (_g2pFormatControls.contains(ch)) {
      i += 1;
      continue;
    }
    if (_g2pViramas.contains(ch) ||
        _g2pNuktas.contains(ch) ||
        _g2pAnusvaras.contains(ch) ||
        _g2pVisargas.contains(ch) ||
        _g2pCandrabindus.contains(ch)) {
      if (_g2pViramas.contains(ch) && _g2pIsViramaEnd(chars, i)) {
        hasViramaEnd = true;
      }
      i += 1;
      continue;
    }
    if ('ૺૻૼ૽૾૿'.contains(ch)) {
      if (ch == 'ૻ' && onsetParts.isNotEmpty) {
        onsetParts.add(onsetParts.last);
      } else if (ch == 'ૼ') {
        reasons.add('khoja-maddah-length-profile-dependent');
      } else if ('૽૾૿'.contains(ch)) {
        if (lastConsonantChar != null &&
            _g2pKhojaMap.containsKey(lastConsonantChar + ch)) {
          onsetParts[lastConsonantIdx] = _g2pKhojaMap[lastConsonantChar + ch]!;
          lastConsonantChar = null;
        }
        reasons.add('khoja-arabic-convention-dependent');
      }
      i += 1;
      continue;
    }
    if (_g2pConsonantsIpa.containsKey(ch)) {
      var cIpa = _g2pConsonantsIpa[ch]!;
      var nextUnmodified = false;
      if (i + 1 < n &&
          _g2pNuktas.contains(chars[i + 1]) &&
          _g2pNuktaPairs.containsKey(ch + chars[i + 1])) {
        cIpa = _g2pNuktaPairs[ch + chars[i + 1]]!;
        i += 2;
      } else if (i + 1 < n &&
          '૽૾૿'.contains(chars[i + 1]) &&
          _g2pKhojaMap.containsKey(ch + chars[i + 1])) {
        cIpa = _g2pKhojaMap[ch + chars[i + 1]]!;
        reasons.add('khoja-arabic-convention-dependent');
        i += 2;
      } else {
        nextUnmodified = true;
        i += 1;
      }
      if (nextUnmodified) {
        lastConsonantChar = ch;
        lastConsonantIdx = onsetParts.length;
      } else {
        lastConsonantChar = null;
      }
      onsetParts.add(cIpa);
      if (i < n && _g2pViramas.contains(chars[i])) {
        if (_g2pIsViramaEnd(chars, i)) hasViramaEnd = true;
        i += 1;
      }
      continue;
    }
    if (_g2pUncertainVowels.contains(ch)) {
      reasons.add('extended-vowel-profile-dependent');
    }
    if (_g2pVowelChars.contains(ch)) vowelChar = ch;
    i += 1;
  }

  if ((chars.contains('ज') && chars.contains('ञ') && chars.contains('्')) ||
      (chars.contains('જ') && chars.contains('ઞ') && chars.contains('્'))) {
    reasons.add('jnya-cluster-regional-variation');
    if (language == 'sanskrit') {
      alts.addAll(const ['ɡj', 'd̪ɲ', 'ɡn']);
    } else if (language == 'gujarati') {
      onsetParts
        ..clear()
        ..addAll(const ['ɡ', 'n']);
      alts.addAll(const ['ɟɲ', 'ɡj']);
    } else {
      onsetParts
        ..clear()
        ..addAll(const ['ɡ', 'j']);
      alts.addAll(const ['ɟɲ', 'd̪ɲ']);
    }
  }
  if (chars.contains('व') || chars.contains('વ')) {
    reasons.add('labiodental-approximant-allophony');
    alts.add('w');
  }

  final onsetIpa = onsetParts.join();
  if (hasViramaEnd || hasSukun) {
    return _G2pAksara(
      onsetIpa: onsetIpa,
      vowelIpa: '',
      hasInherent: false,
      hasExplicit: false,
      hasNasal: hasAnusvara,
      hasVisarga: hasVisarga,
      alts: alts,
      reasons: reasons,
    );
  }

  final (vBase, vAlts, vReason) = _g2pVowelIpa(vowelChar, language);
  var vIpa = vBase;
  if (vReason != null) reasons.add(vReason);
  alts.addAll(vAlts);
  if (hasCandrabindu) vIpa = '$vIpa\u0303';
  if (hasAnusvara) {
    reasons.add('anusvara-nasal-realization');
    vIpa = '$vIpa\u0303';
    alts.add('homorganic-nasal-stop');
  }
  if (hasVisarga) vIpa = '${vIpa}h';
  return _G2pAksara(
    onsetIpa: onsetIpa,
    vowelIpa: vIpa,
    hasInherent: vowelChar == null && onsetParts.isNotEmpty,
    hasExplicit: vowelChar != null,
    hasNasal: hasAnusvara || hasCandrabindu,
    hasVisarga: hasVisarga,
    alts: alts,
    reasons: reasons,
  );
}

/// Rule-based non-neural G2P converting Devanagari/Gujarati text into phonemic IPA.
Map<String, Object?> brahmicToIpa(
  String text, {
  String language = 'sanskrit',
  String schwaPolicy = 'language',
}) {
  final lang = language.toLowerCase();
  final pol = schwaPolicy.toLowerCase();
  if (!_g2pSupportedLanguages.contains(lang)) {
    throw ArgumentError('Unsupported G2P language: $language');
  }
  if (!_g2pSchwaPolicies.contains(pol)) {
    throw ArgumentError('Unsupported schwa policy: $schwaPolicy');
  }
  final scalarRes = inspectUnicodeScalars(text);
  if (scalarRes['scalars'] == null) {
    return {
      'original': text,
      'status': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'language': lang,
      'schwaPolicy': pol,
      'notation': 'phonemic',
      'ipa': null,
      'words': null,
      'ambiguityCount': null,
      'provenance':
          'Panini Astadhyayi / Ohala (1977) / Cardona Gujarati Grammar',
    };
  }
  final aksRes = inspectAksaras(text);
  final units = aksRes['units']! as List<Map<String, Object?>>;
  final rawWords = <List<Map<String, Object?>>>[];
  var cur = <Map<String, Object?>>[];
  for (final u in units) {
    final script = u['script']! as String;
    if (script == 'Devanagari' || script == 'Gujarati') {
      cur.add(u);
    } else {
      if (cur.isNotEmpty) {
        rawWords.add(cur);
        cur = <Map<String, Object?>>[];
      }
    }
  }
  if (cur.isNotEmpty) rawWords.add(cur);
  if (rawWords.isEmpty) {
    return {
      'original': text,
      'status': 'unavailable',
      'reason': 'No Devanagari or Gujarati words present',
      'language': lang,
      'schwaPolicy': pol,
      'notation': 'phonemic',
      'ipa': null,
      'words': <Map<String, Object?>>[],
      'ambiguityCount': 0,
      'provenance':
          'Panini Astadhyayi / Ohala (1977) / Cardona Gujarati Grammar',
    };
  }

  final delFinal =
      pol == 'final' || (pol == 'language' && _g2pSchwaDeleting.contains(lang));
  final delMedial = pol == 'language' && _g2pSchwaDeleting.contains(lang);

  final wordEntries = <Map<String, Object?>>[];
  final allIpaWords = <String>[];
  var totalAmbiguities = 0;
  for (final wUnits in rawWords) {
    final parsed = wUnits
        .map((u) => _parseAksaraIpa(u['text']! as String, lang))
        .toList(growable: false);
    final m = wUnits.length;
    final deleted = List<bool>.filled(m, false);
    if (delFinal && m >= 2) {
      final last = parsed.last;
      if (last.hasInherent &&
          (wUnits.last['conjunctBonds']! as int) == 0 &&
          !last.hasNasal &&
          !last.hasVisarga &&
          last.onsetIpa.isNotEmpty) {
        deleted[m - 1] = true;
      }
    }
    if (delMedial && m >= 3) {
      for (var idx = 1; idx < m - 1; idx++) {
        final c = parsed[idx];
        final p = parsed[idx - 1];
        final nx = parsed[idx + 1];
        if (c.hasInherent &&
            (wUnits[idx]['conjunctBonds']! as int) == 0 &&
            !c.hasNasal &&
            !c.hasVisarga &&
            !deleted[idx - 1] &&
            (p.hasInherent || p.hasExplicit) &&
            nx.hasExplicit &&
            !deleted[idx + 1]) {
          deleted[idx] = true;
        }
      }
    }

    final sylIpa = <String>[];
    final wordAlts = <String>[];
    final wordReasons = <String>[];
    for (var idx = 0; idx < m; idx++) {
      final item = parsed[idx];
      wordAlts.addAll(item.alts);
      wordReasons.addAll(item.reasons);
      if (deleted[idx] || (item.vowelIpa.isEmpty && item.onsetIpa.isNotEmpty)) {
        if (sylIpa.isNotEmpty) {
          sylIpa[sylIpa.length - 1] += item.onsetIpa;
        } else {
          sylIpa.add(item.onsetIpa);
        }
      } else {
        sylIpa.add('${item.onsetIpa}${item.vowelIpa}');
      }
    }
    final joined = sylIpa.join('.');
    final uniqueReasons = wordReasons.toSet().toList(growable: false);
    final uniqueAlts = wordAlts.toSet().toList(growable: false);
    if (uniqueReasons.isNotEmpty) totalAmbiguities += 1;
    wordEntries.add({
      'word': wUnits.map((u) => u['text']! as String).join(),
      'ipa': '/$joined/',
      'syllables': sylIpa,
      'alternatives': uniqueAlts,
      'ambiguousReasons': uniqueReasons,
    });
    allIpaWords.add(joined);
  }

  final hasAmbig = totalAmbiguities > 0;
  return {
    'original': text,
    'status': hasAmbig ? 'uncertain' : 'observed',
    'reason': hasAmbig
        ? 'One or more segments carry profile or lexical ambiguity'
        : null,
    'language': lang,
    'schwaPolicy': pol,
    'notation': 'phonemic',
    'ipa': '/${allIpaWords.join(' ')}/',
    'words': wordEntries,
    'ambiguityCount': totalAmbiguities,
    'provenance': 'Panini Astadhyayi / Ohala (1977) / Cardona Gujarati Grammar',
  };
}
