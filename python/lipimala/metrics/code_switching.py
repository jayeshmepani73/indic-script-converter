"""Mixed-script and code-switching rate metrics on caller-tagged tokens."""


def code_switch_rate(tokens: list[dict]) -> dict:
    """Compute language code-switch rate and independent script-transition rate.

    Each token dictionary accepts:
    - 'language': non-empty string or None
    - 'script': non-empty string or None
    - 'ambiguous': optional bool (default False)

    Language ambiguity excludes the token from language-switch comparisons,
    while script transitions are tracked independently over non-null scripts.
    """
    if not isinstance(tokens, list):
        raise TypeError('Expected a list of token dictionaries')
    langs: list[str | None] = []
    scripts: list[str | None] = []
    ambiguous_count = 0
    classified_lang_count = 0
    for token in tokens:
        if not isinstance(token, dict):
            raise TypeError('Each token must be a dictionary')
        lang = token.get('language')
        script = token.get('script')
        ambiguous = token.get('ambiguous', False)
        if type(ambiguous) is not bool:
            raise TypeError('Token ambiguous flag must be a boolean')
        if lang is not None and (not isinstance(lang, str) or not lang):
            raise ValueError('Token language must be a nonempty string or null')
        if script is not None and (not isinstance(script, str) or not script):
            raise ValueError('Token script must be a nonempty string or null')
        if ambiguous:
            ambiguous_count += 1
            langs.append(None)
        elif lang is not None:
            classified_lang_count += 1
            langs.append(lang)
        else:
            langs.append(None)
        scripts.append(script)
    comp_lang = 0
    lang_switches = 0
    comp_script = 0
    script_transitions = 0
    for i in range(len(tokens) - 1):
        if langs[i] is not None and langs[i + 1] is not None:
            comp_lang += 1
            if langs[i] != langs[i + 1]:
                lang_switches += 1
        if scripts[i] is not None and scripts[i + 1] is not None:
            comp_script += 1
            if scripts[i] != scripts[i + 1]:
                script_transitions += 1
    rate = lang_switches / comp_lang if comp_lang else None
    script_rate = script_transitions / comp_script if comp_script else None
    return {
        'kind': 'observed' if comp_lang else 'unavailable',
        'value': rate,
        'reason': None if comp_lang else 'No comparable adjacent classified language pairs',
        'scriptTransitionRate': script_rate,
        'tokenCount': len(tokens),
        'classifiedLanguageTokens': classified_lang_count,
        'ambiguousTokens': ambiguous_count,
        'comparableLanguagePairs': comp_lang,
        'languageSwitches': lang_switches,
        'comparableScriptPairs': comp_script,
        'scriptTransitions': script_transitions,
        'unit': 'adjacent token pair',
    }
