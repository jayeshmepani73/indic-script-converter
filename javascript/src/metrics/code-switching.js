/** Language code-switch rate and independent script-transition rate on tagged tokens. */
export function codeSwitchRate(tokens) {
    if (!Array.isArray(tokens)) {
        throw new TypeError('Expected an array of token objects');
    }
    const langs = [];
    const scripts = [];
    let ambiguousCount = 0;
    let classifiedLangCount = 0;
    for (const token of tokens) {
        if (typeof token !== 'object' || token === null || Array.isArray(token)) {
            throw new TypeError('Each token must be an object');
        }
        const lang = token.language ?? null;
        const script = token.script ?? null;
        const ambiguous = token.ambiguous ?? false;
        if (typeof ambiguous !== 'boolean') {
            throw new TypeError('Token ambiguous flag must be a boolean');
        }
        if (lang !== null && (typeof lang !== 'string' || !lang)) {
            throw new RangeError('Token language must be a nonempty string or null');
        }
        if (script !== null && (typeof script !== 'string' || !script)) {
            throw new RangeError('Token script must be a nonempty string or null');
        }
        if (ambiguous) {
            ambiguousCount += 1;
            langs.push(null);
        } else if (lang !== null) {
            classifiedLangCount += 1;
            langs.push(lang);
        } else {
            langs.push(null);
        }
        scripts.push(script);
    }
    let compLang = 0;
    let langSwitches = 0;
    let compScript = 0;
    let scriptTransitions = 0;
    for (let i = 0; i < tokens.length - 1; i += 1) {
        if (langs[i] !== null && langs[i + 1] !== null) {
            compLang += 1;
            if (langs[i] !== langs[i + 1]) langSwitches += 1;
        }
        if (scripts[i] !== null && scripts[i + 1] !== null) {
            compScript += 1;
            if (scripts[i] !== scripts[i + 1]) scriptTransitions += 1;
        }
    }
    const rate = compLang ? langSwitches / compLang : null;
    const scriptRate = compScript ? scriptTransitions / compScript : null;
    return {
        kind: compLang ? 'observed' : 'unavailable',
        value: rate,
        reason: compLang ? null : 'No comparable adjacent classified language pairs',
        scriptTransitionRate: scriptRate,
        tokenCount: tokens.length,
        classifiedLanguageTokens: classifiedLangCount,
        ambiguousTokens: ambiguousCount,
        comparableLanguagePairs: compLang,
        languageSwitches: langSwitches,
        comparableScriptPairs: compScript,
        scriptTransitions,
        unit: 'adjacent token pair',
    };
}
export const code_switch_rate = codeSwitchRate;
