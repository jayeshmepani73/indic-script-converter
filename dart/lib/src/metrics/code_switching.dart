/// Language code-switch rate and independent script-transition rate on tagged tokens.
Map<String, Object?> codeSwitchRate(List<Map<String, Object?>> tokens) {
  final langs = <String?>[];
  final scripts = <String?>[];
  var ambiguousCount = 0;
  var classifiedLangCount = 0;
  for (final token in tokens) {
    final lang = token['language'];
    final script = token['script'];
    final ambiguous = token['ambiguous'] ?? false;
    if (ambiguous is! bool) {
      throw ArgumentError('Token ambiguous flag must be a boolean');
    }
    if (lang != null && (lang is! String || lang.isEmpty)) {
      throw ArgumentError('Token language must be a nonempty string or null');
    }
    if (script != null && (script is! String || script.isEmpty)) {
      throw ArgumentError('Token script must be a nonempty string or null');
    }
    if (ambiguous) {
      ambiguousCount++;
      langs.add(null);
    } else if (lang != null) {
      classifiedLangCount++;
      langs.add(lang as String);
    } else {
      langs.add(null);
    }
    scripts.add(script as String?);
  }
  var compLang = 0;
  var langSwitches = 0;
  var compScript = 0;
  var scriptTransitions = 0;
  for (var i = 0; i < tokens.length - 1; i++) {
    if (langs[i] != null && langs[i + 1] != null) {
      compLang++;
      if (langs[i] != langs[i + 1]) langSwitches++;
    }
    if (scripts[i] != null && scripts[i + 1] != null) {
      compScript++;
      if (scripts[i] != scripts[i + 1]) scriptTransitions++;
    }
  }
  final rate = compLang > 0 ? langSwitches / compLang : null;
  final scriptRate = compScript > 0 ? scriptTransitions / compScript : null;
  return {
    'kind': compLang > 0 ? 'observed' : 'unavailable',
    'value': rate,
    'reason': compLang > 0
        ? null
        : 'No comparable adjacent classified language pairs',
    'scriptTransitionRate': scriptRate,
    'tokenCount': tokens.length,
    'classifiedLanguageTokens': classifiedLangCount,
    'ambiguousTokens': ambiguousCount,
    'comparableLanguagePairs': compLang,
    'languageSwitches': langSwitches,
    'comparableScriptPairs': compScript,
    'scriptTransitions': scriptTransitions,
    'unit': 'adjacent token pair',
  };
}
