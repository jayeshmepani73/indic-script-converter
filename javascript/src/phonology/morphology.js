/** Rule-based non-neural Sanskrit sandhi splitter and structural morphology cue inspector. */

import { toCanonicalIastFromDevanagari } from '../brahmic-to-latn-iast.js';
import { inspectAksaras } from '../indic-inspection.js';
import { toDevanagariFromIast } from '../latn-iast-to-deva.js';
import { inspectUnicodeScalars } from '../text-inspection.js';

const IAST_VOWELS_SINGLE = new Set(Array.from('aāiīuūṛṝḷeo'));
const IAST_CONSONANTS_STOP_VOICE = { g: 'k', j: 'c', ḍ: 'ṭ', d: 't', b: 'p' };
const VOICED_CONSONANTS = new Set(Array.from('gghjḍdṇnbmyrlv'));
const PROVENANCE =
    'Panini Astadhyayi (rules 6.1.77, 6.1.78, 6.1.87, 6.1.88, 6.1.101, 6.1.109, 6.1.113, 6.1.114, 8.2.39, 8.4.40, 8.4.60)';

function hasVowel(s) {
    for (const ch of s) {
        if (IAST_VOWELS_SINGLE.has(ch)) return true;
    }
    return false;
}

function isValidSplit(left, right) {
    return (
        Array.from(left).length >= 2 &&
        Array.from(right).length >= 2 &&
        hasVowel(left) &&
        hasVowel(right)
    );
}

/** Propose Paninian sandhi-reversal split hypotheses (requires lexical validation). */
export function splitSanskritSandhi(word) {
    const scalarRes = inspectUnicodeScalars(word);
    const scalars = scalarRes.scalars;
    if (scalars === null) {
        return {
            original: word,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            inputScript: null,
            normalizedIast: null,
            requiresLexicalValidation: true,
            candidateCount: null,
            candidates: null,
            provenance: PROVENANCE,
        };
    }
    const trimmed = word.trim();
    if (!trimmed || /\s/u.test(trimmed)) {
        return {
            original: word,
            status: 'unavailable',
            reason: 'Expected a single non-empty Sanskrit word without whitespace',
            inputScript: null,
            normalizedIast: null,
            requiresLexicalValidation: true,
            candidateCount: null,
            candidates: null,
            provenance: PROVENANCE,
        };
    }
    const hasDeva = scalars.some((cp) => cp >= 0x0900 && cp <= 0x097f);
    const hasGujr = scalars.some((cp) => cp >= 0x0a80 && cp <= 0x0aff);
    const hasLatn = scalars.some(
        (cp) =>
            (cp >= 0x0041 && cp <= 0x007a) ||
            (cp >= 0x0100 && cp <= 0x024f) ||
            (cp >= 0x1e00 && cp <= 0x1eff),
    );
    if (hasDeva && hasLatn) {
        return {
            original: word,
            status: 'unavailable',
            reason: 'Mixed Devanagari and Latin characters inside a single token',
            inputScript: 'Mixed',
            normalizedIast: null,
            requiresLexicalValidation: true,
            candidateCount: null,
            candidates: null,
            provenance: PROVENANCE,
        };
    }
    if (!hasDeva && !hasLatn) {
        return {
            original: word,
            status: 'unavailable',
            reason: 'Expected Devanagari or IAST Latin Sanskrit input',
            inputScript: hasGujr ? 'Gujarati' : 'Other',
            normalizedIast: null,
            requiresLexicalValidation: true,
            candidateCount: null,
            candidates: null,
            provenance: PROVENANCE,
        };
    }
    const inputScript = hasDeva ? 'Devanagari' : 'Latin';
    const iast = (
        hasDeva ? toCanonicalIastFromDevanagari(trimmed) : trimmed.toLowerCase()
    ).normalize('NFC');
    const chars = Array.from(iast);
    const n = chars.length;
    const slice = (a, b) => chars.slice(a, b).join('');
    const rawCands = [];
    const addCand = (left, right, ruleId, sutra, category) => {
        if (isValidSplit(left, right)) rawCands.push([left, right, ruleId, sutra, category]);
    };

    let i = 1;
    while (i < n - 1) {
        const ch = chars[i];
        const two = slice(i, i + 2);
        if (two === 'ai') {
            const pref = slice(0, i);
            const suf = slice(i + 2, n);
            for (const lv of ['a', 'ā']) {
                for (const rv of ['e', 'ai']) {
                    addCand(pref + lv, rv + suf, 'vrddhi', '6.1.88', 'vowel-sandhi');
                }
            }
            i += 2;
            continue;
        }
        if (two === 'au') {
            const pref = slice(0, i);
            const suf = slice(i + 2, n);
            for (const lv of ['a', 'ā']) {
                for (const rv of ['o', 'au']) {
                    addCand(pref + lv, rv + suf, 'vrddhi', '6.1.88', 'vowel-sandhi');
                }
            }
            i += 2;
            continue;
        }
        if (two === "e'" || two === "o'") {
            const pref = slice(0, i);
            const suf = slice(i + 2, n);
            addCand(pref + two[0], `a${suf}`, 'purvarupa', '6.1.109', 'vowel-sandhi');
            if (two === "o'") {
                addCand(`${pref}aḥ`, `a${suf}`, 'visarga-utva', '6.1.113', 'visarga-sandhi');
            }
        }
        if ('āīūṝ'.includes(ch)) {
            const pairs = {
                ā: ['a', 'ā'],
                ī: ['i', 'ī'],
                ū: ['u', 'ū'],
                ṝ: ['ṛ', 'ṝ'],
            }[ch];
            const pref = slice(0, i);
            const suf = slice(i + 1, n);
            for (const lv of pairs) {
                for (const rv of pairs) {
                    addCand(pref + lv, rv + suf, 'savarnadirgha', '6.1.101', 'vowel-sandhi');
                }
            }
        }
        if (ch === 'e' && two !== "e'") {
            const pref = slice(0, i);
            const suf = slice(i + 1, n);
            for (const lv of ['a', 'ā']) {
                for (const rv of ['i', 'ī']) {
                    addCand(pref + lv, rv + suf, 'guna', '6.1.87', 'vowel-sandhi');
                }
            }
        }
        if (ch === 'o' && two !== "o'") {
            const pref = slice(0, i);
            const suf = slice(i + 1, n);
            for (const lv of ['a', 'ā']) {
                for (const rv of ['u', 'ū']) {
                    addCand(pref + lv, rv + suf, 'guna', '6.1.87', 'vowel-sandhi');
                }
            }
            if (suf && VOICED_CONSONANTS.has(Array.from(suf)[0])) {
                addCand(`${pref}aḥ`, suf, 'visarga-utva-voiced', '6.1.114', 'visarga-sandhi');
            }
        }
        if (
            (ch === 'y' || ch === 'v') &&
            !IAST_VOWELS_SINGLE.has(chars[i - 1]) &&
            IAST_VOWELS_SINGLE.has(chars[i + 1])
        ) {
            const pref = slice(0, i);
            const suf = slice(i + 1, n);
            const vowels = ch === 'y' ? ['i', 'ī'] : ['u', 'ū'];
            for (const lv of vowels) addCand(pref + lv, suf, 'yan', '6.1.77', 'vowel-sandhi');
        }
        if ((two === 'ay' || two === 'av') && i + 2 < n && IAST_VOWELS_SINGLE.has(chars[i + 2])) {
            addCand(
                slice(0, i) + (two === 'ay' ? 'e' : 'o'),
                slice(i + 2, n),
                'ayavayava',
                '6.1.78',
                'vowel-sandhi',
            );
        }
        if ((two === 'āy' || two === 'āv') && i + 2 < n && IAST_VOWELS_SINGLE.has(chars[i + 2])) {
            addCand(
                slice(0, i) + (two === 'āy' ? 'ai' : 'au'),
                slice(i + 2, n),
                'ayavayava',
                '6.1.78',
                'vowel-sandhi',
            );
        }
        if (
            Object.hasOwn(IAST_CONSONANTS_STOP_VOICE, ch) &&
            (IAST_VOWELS_SINGLE.has(chars[i + 1]) || VOICED_CONSONANTS.has(chars[i + 1])) &&
            chars[i + 1] !== 'h'
        ) {
            addCand(
                slice(0, i) + IAST_CONSONANTS_STOP_VOICE[ch],
                slice(i + 1, n),
                'jashtva',
                '8.2.39',
                'consonant-sandhi',
            );
        }
        if (two === 'cc' || two === 'jj' || two === 'll') {
            addCand(
                `${slice(0, i)}t`,
                slice(i + 1, n),
                'scutva-or-torli',
                '8.4.40/8.4.60',
                'consonant-sandhi',
            );
        }
        i += 1;
    }

    const seen = new Set();
    const candidates = [];
    for (const [left, right, ruleId, sutra, category] of rawCands) {
        const key = `${left}|${right}|${sutra}`;
        if (seen.has(key)) continue;
        seen.add(key);
        candidates.push({
            left: hasDeva ? toDevanagariFromIast(left) : left,
            right: hasDeva ? toDevanagariFromIast(right) : right,
            leftIast: left,
            rightIast: right,
            ruleId,
            sutra: `Panini ${sutra}`,
            category,
        });
    }

    return {
        original: word,
        status: candidates.length > 0 ? 'uncertain' : 'observed',
        reason:
            candidates.length > 0
                ? 'Sandhi split candidates are unverified structural hypotheses without lexical lookup'
                : null,
        inputScript,
        normalizedIast: iast,
        requiresLexicalValidation: true,
        candidateCount: candidates.length,
        candidates,
        provenance: PROVENANCE,
    };
}
export const split_sanskrit_sandhi = splitSanskritSandhi;

const HINDI_KARAKA = new Set(['ने', 'को', 'से', 'का', 'की', 'के', 'में', 'पर']);
const GUJARATI_POSTPOSITIONS = new Set(['ને', 'થી', 'માં', 'પર', 'નો', 'ની', 'નું', 'ના']);
const GUJARATI_PRONOUNS = { આપણે: 'inclusive-we', અમે: 'exclusive-we' };
const DEVANAGARI_NUQTA = new Set([
    0x093c, 0x0929, 0x0931, 0x0934, 0x0958, 0x0959, 0x095a, 0x095b, 0x095c, 0x095d, 0x095e, 0x095f,
]);

function isGujaratiEchoPair(left, right) {
    if (!left || !right || left === right) return false;
    const lAks = inspectAksaras(left).units;
    const rAks = inspectAksaras(right).units;
    if (lAks.length < 1 || lAks.length !== rAks.length) return false;
    for (let k = 1; k < lAks.length; k += 1) {
        if (lAks[k].text !== rAks[k].text) return false;
    }
    const rFirst = rAks[0].text;
    const lFirst = lAks[0].text;
    return (
        (rFirst.startsWith('બ') || rFirst.startsWith('વ')) &&
        !(lFirst.startsWith('બ') || lFirst.startsWith('વ'))
    );
}

/** Detect surface orthographic morphological cues without full dictionary parsing. */
export function inspectMorphologyMarkers(text, language = 'hindi') {
    if (typeof language !== 'string') throw new TypeError('language must be a string');
    const lang = language.toLowerCase();
    if (!['hindi', 'gujarati', 'sanskrit'].includes(lang)) {
        throw new RangeError(`Unsupported morphology language: ${language}`);
    }
    const scalarRes = inspectUnicodeScalars(text);
    if (scalarRes.scalars === null) {
        return {
            original: text,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            language: lang,
            analysisScope: 'surface-orthographic-cues-only',
            requiresLexicalValidation: true,
            tokenCount: null,
            markers: null,
        };
    }
    const tokens = text
        .trim()
        .split(/\s+/u)
        .filter((t) => t.length > 0);
    const markers = [];
    for (let idx = 0; idx < tokens.length; idx += 1) {
        const tok = tokens[idx].replace(/^[।॥.,;:!?"'()[\]]+|[।॥.,;:!?"'()[\]]+$/gu, '');
        if (!tok) continue;
        if (tok.includes('-')) {
            const parts = tok.split('-').filter((p) => p.length > 0);
            if (parts.length === 2) {
                if (parts[0] === parts[1]) {
                    markers.push({ tokenIndex: idx, token: tok, cue: 'full-reduplication' });
                } else if (lang === 'gujarati' && isGujaratiEchoPair(parts[0], parts[1])) {
                    markers.push({
                        tokenIndex: idx,
                        token: tok,
                        cue: 'gujarati-echo-reduplication',
                    });
                }
            }
        }
        if (lang === 'hindi') {
            if (HINDI_KARAKA.has(tok)) {
                markers.push({ tokenIndex: idx, token: tok, cue: 'karaka-postposition' });
            }
            if (Array.from(tok, (ch) => ch.codePointAt(0)).some((cp) => DEVANAGARI_NUQTA.has(cp))) {
                markers.push({ tokenIndex: idx, token: tok, cue: 'nuqta-loan-orthography' });
            }
            if (['क्ष', 'त्र', 'ज्ञ', 'श्र', 'ऋ', 'ृ', 'ः'].some((sub) => tok.includes(sub))) {
                markers.push({ tokenIndex: idx, token: tok, cue: 'tatsama-orthography-cue' });
            }
        } else if (lang === 'gujarati') {
            if (GUJARATI_POSTPOSITIONS.has(tok)) {
                markers.push({ tokenIndex: idx, token: tok, cue: 'gujarati-postposition' });
            }
            if (Object.hasOwn(GUJARATI_PRONOUNS, tok)) {
                markers.push({
                    tokenIndex: idx,
                    token: tok,
                    cue: `gujarati-pronoun-${GUJARATI_PRONOUNS[tok]}`,
                });
            }
            if (tok.endsWith('ે') && Array.from(tok).length >= 2) {
                markers.push({
                    tokenIndex: idx,
                    token: tok,
                    cue: 'candidate-ergative-or-locative-e',
                });
            }
            if (['ક્ષ', 'જ્ઞ', 'ઋ', 'ૃ', 'ઃ'].some((sub) => tok.includes(sub))) {
                markers.push({ tokenIndex: idx, token: tok, cue: 'tatsama-orthography-cue' });
            }
        } else {
            if (tok.includes('ऽ')) {
                markers.push({ tokenIndex: idx, token: tok, cue: 'avagraha-sandhi-elision' });
            }
            if (tok.endsWith('ः')) {
                markers.push({ tokenIndex: idx, token: tok, cue: 'visarga-ending' });
            }
            if (tok.endsWith('ं')) {
                markers.push({ tokenIndex: idx, token: tok, cue: 'anusvara-ending' });
            }
            if (tok.endsWith('्')) {
                markers.push({ tokenIndex: idx, token: tok, cue: 'terminal-halant' });
            }
        }
    }
    return {
        original: text,
        status: 'observed',
        reason: null,
        language: lang,
        analysisScope: 'surface-orthographic-cues-only',
        requiresLexicalValidation: true,
        tokenCount: tokens.length,
        markers,
    };
}
export const inspect_morphology_markers = inspectMorphologyMarkers;
