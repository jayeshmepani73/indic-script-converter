/** Rule-based non-neural Brahmic (Devanagari/Gujarati) to IPA G2P analyzer. */

import { inspectAksaras } from '../indic-inspection.js';
import { inspectUnicodeScalars } from '../text-inspection.js';

const SUPPORTED_LANGUAGES = new Set(['sanskrit', 'hindi', 'gujarati', 'awadhi', 'braj', 'prakrit']);
const SCHWA_POLICIES = new Set(['language', 'final', 'none']);
const SCHWA_DELETING_LANGUAGES = new Set(['hindi', 'gujarati']);

const CONSONANTS_IPA = {
    क: 'k',
    ख: 'kʰ',
    ग: 'ɡ',
    घ: 'ɡʱ',
    ङ: 'ŋ',
    च: 't͡ʃ',
    छ: 't͡ʃʰ',
    ज: 'd͡ʒ',
    झ: 'd͡ʒʱ',
    ञ: 'ɲ',
    ट: 'ʈ',
    ठ: 'ʈʰ',
    ड: 'ɖ',
    ढ: 'ɖʱ',
    ण: 'ɳ',
    त: 't̪',
    थ: 't̪ʰ',
    द: 'd̪',
    ध: 'd̪ʱ',
    न: 'n̪',
    प: 'p',
    फ: 'pʰ',
    ब: 'b',
    भ: 'bʱ',
    म: 'm',
    य: 'j',
    र: 'ɾ',
    ल: 'l',
    ळ: 'ɭ',
    ऴ: 'ɻ',
    व: 'ʋ',
    श: 'ʃ',
    ष: 'ʂ',
    स: 's',
    ह: 'ɦ',
    क़: 'q',
    ख़: 'x',
    ग़: 'ɣ',
    ज़: 'z',
    ड़: 'ɽ',
    ढ़: 'ɽʱ',
    फ़: 'f',
    य़: 'j',
    ऩ: 'n',
    ऱ: 'r',
    ॹ: 'ʒ',
    ॺ: 'j',
    ॸ: 'ɖ',
    ॻ: 'ɠ',
    ॼ: 'ʄ',
    ॾ: 'ᶑ',
    ॿ: 'ɓ',
    ક: 'k',
    ખ: 'kʰ',
    ગ: 'ɡ',
    ઘ: 'ɡʱ',
    ઙ: 'ŋ',
    ચ: 't͡ʃ',
    છ: 't͡ʃʰ',
    જ: 'd͡ʒ',
    ઝ: 'd͡ʒʱ',
    ઞ: 'ɲ',
    ટ: 'ʈ',
    ઠ: 'ʈʰ',
    ડ: 'ɖ',
    ઢ: 'ɖʱ',
    ણ: 'ɳ',
    ત: 't̪',
    થ: 't̪ʰ',
    દ: 'd̪',
    ધ: 'd̪ʱ',
    ન: 'n̪',
    પ: 'p',
    ફ: 'pʰ',
    બ: 'b',
    ભ: 'bʱ',
    મ: 'm',
    ય: 'j',
    ર: 'ɾ',
    લ: 'l',
    ળ: 'ɭ',
    વ: 'ʋ',
    શ: 'ʃ',
    ષ: 'ʂ',
    સ: 's',
    હ: 'ɦ',
    ૹ: 'ʒ',
};

const NUKTA_PAIRS = {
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

const KHOJA_MAP = {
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

const VIRAMAS = new Set(['्', '્']);
const NUKTAS = new Set(['़', '઼']);
const ANUSVARAS = new Set(['ं', 'ં']);
const VISARGAS = new Set(['ः', 'ઃ']);
const CANDRABINDUS = new Set(['ँ', 'ઁ', 'ऀ']);
const OM_CHARS = new Set(['ॐ', 'ૐ', 'ꣽ']);
const FORMAT_CONTROLS = new Set(['\u200c', '\u200d', '\u034f']);
const UNCERTAIN_VOWELS = new Set(Array.from('ऄऎऒऍऑॲॳॴॵॶॷꣾꣿऍॅऑॉऎॆऒॊऺऻॏॕॖॗઍૅઑૉ'));
const VOWEL_CHARS = new Set(
    Array.from('अआइईउऊऋॠऌएऐओऔऍऑऎऒॲऄॳॴॵॶॷꣾઅઆઇઈઉઊઋૠઌએઐઓઔઍઑािीुूृॄॢेैोौॅॉॆॊऺऻॏॕॖॗꣿાિીુૂૃૄૢેૈોૌૅૉ'),
);

function isViramaEnd(chars, idx) {
    for (let j = idx + 1; j < chars.length; j += 1) {
        if (!FORMAT_CONTROLS.has(chars[j])) return false;
    }
    return true;
}

function vowelIpa(ch, language) {
    const shortA = ['sanskrit', 'prakrit', 'awadhi', 'braj'].includes(language) ? 'a' : 'ə';
    if (ch === null) return [shortA, [], null];
    if (ch === 'अ' || ch === 'અ') return [shortA, [], null];
    if ('आाઆા'.includes(ch)) return ['aː', [], null];
    if ('इिઇિ'.includes(ch)) {
        if (language === 'gujarati') return ['i', ['ɪ'], 'gujarati-vowel-length-neutralization'];
        return [['sanskrit', 'prakrit'].includes(language) ? 'i' : 'ɪ', [], null];
    }
    if ('ईीઈી'.includes(ch)) {
        if (language === 'gujarati') return ['i', ['iː'], 'gujarati-vowel-length-neutralization'];
        return ['iː', [], null];
    }
    if ('उुઉુ'.includes(ch)) {
        if (language === 'gujarati') return ['u', ['ʊ'], 'gujarati-vowel-length-neutralization'];
        return [['sanskrit', 'prakrit'].includes(language) ? 'u' : 'ʊ', [], null];
    }
    if ('ऊूઊૂ'.includes(ch)) {
        if (language === 'gujarati') return ['u', ['uː'], 'gujarati-vowel-length-neutralization'];
        return ['uː', [], null];
    }
    if ('ऋृઋૃ'.includes(ch)) {
        if (language === 'sanskrit') return ['r̩', [], null];
        return ['ɾɪ', ['ɾʊ', 'r̩'], 'vocalic-r-modern-realization'];
    }
    if ('ॠॄૠૄ'.includes(ch)) return ['r̩ː', [], null];
    if ('ऌॢઌૢ'.includes(ch)) return ['l̩', [], null];
    if ('एेએે'.includes(ch)) return ['eː', [], null];
    if ('ऐैઐૈ'.includes(ch)) {
        if (['sanskrit', 'prakrit'].includes(language)) return ['aːi', ['əi'], null];
        return ['ɛː', ['əɪ'], 'diphthong-monophthong-variation'];
    }
    if ('ओोઓો'.includes(ch)) return ['oː', [], null];
    if ('औौઔૌ'.includes(ch)) {
        if (['sanskrit', 'prakrit'].includes(language)) return ['aːu', ['əu'], null];
        return ['ɔː', ['əʊ'], 'diphthong-monophthong-variation'];
    }
    if ('ऍॅॲઍ'.includes(ch)) return ['æ', ['ɛ'], 'candra-vowel-quality-depends-on-profile'];
    if ('ऑॉઑ'.includes(ch)) return ['ɔ', ['ɒ'], 'candra-vowel-quality-depends-on-profile'];
    if ('ऎॆऄ'.includes(ch)) return ['e', ['ɛ'], 'regional-short-e-profile-dependent'];
    if ('ऒॊ'.includes(ch)) return ['o', ['ɔ'], 'regional-short-o-profile-dependent'];
    return [shortA, [], 'unmapped-extended-vowel'];
}

function parseAksaraIpa(unitText, language) {
    const chars = Array.from(unitText.normalize('NFD'));
    if (chars.some((ch) => OM_CHARS.has(ch))) {
        return {
            onsetIpa: '',
            vowelIpa: 'oːm',
            hasInherent: false,
            hasExplicit: true,
            hasNasal: false,
            hasVisarga: false,
            alts: [],
            reasons: [],
        };
    }
    if (unitText === 'ऽ' || unitText === 'ઽ') {
        return {
            onsetIpa: '',
            vowelIpa: '',
            hasInherent: false,
            hasExplicit: false,
            hasNasal: false,
            hasVisarga: false,
            alts: [],
            reasons: [],
        };
    }
    const onsetParts = [];
    let vowelChar = null;
    let hasViramaEnd = false;
    const hasSukun = chars.includes('ૺ');
    const hasAnusvara = chars.some((ch) => ANUSVARAS.has(ch));
    const hasVisarga = chars.some((ch) => VISARGAS.has(ch));
    const hasCandrabindu = chars.some((ch) => CANDRABINDUS.has(ch));
    const alts = [];
    const reasons = [];
    let i = 0;
    const n = chars.length;
    let lastConsonantChar = null;
    let lastConsonantIdx = -1;
    while (i < n) {
        const ch = chars[i];
        if (FORMAT_CONTROLS.has(ch)) {
            i += 1;
            continue;
        }
        if (
            VIRAMAS.has(ch) ||
            NUKTAS.has(ch) ||
            ANUSVARAS.has(ch) ||
            VISARGAS.has(ch) ||
            CANDRABINDUS.has(ch)
        ) {
            if (VIRAMAS.has(ch) && isViramaEnd(chars, i)) hasViramaEnd = true;
            i += 1;
            continue;
        }
        if ('ૺૻૼ૽૾૿'.includes(ch)) {
            if (ch === 'ૻ' && onsetParts.length > 0) {
                onsetParts.push(onsetParts[onsetParts.length - 1]);
            } else if (ch === 'ૼ') {
                reasons.push('khoja-maddah-length-profile-dependent');
            } else if ('૽૾૿'.includes(ch)) {
                if (
                    lastConsonantChar !== null &&
                    Object.hasOwn(KHOJA_MAP, lastConsonantChar + ch)
                ) {
                    onsetParts[lastConsonantIdx] = KHOJA_MAP[lastConsonantChar + ch];
                    lastConsonantChar = null;
                }
                reasons.push('khoja-arabic-convention-dependent');
            }
            i += 1;
            continue;
        }
        if (Object.hasOwn(CONSONANTS_IPA, ch)) {
            let cIpa = CONSONANTS_IPA[ch];
            let nextUnmodified = false;
            if (
                i + 1 < n &&
                NUKTAS.has(chars[i + 1]) &&
                Object.hasOwn(NUKTA_PAIRS, ch + chars[i + 1])
            ) {
                cIpa = NUKTA_PAIRS[ch + chars[i + 1]];
                i += 2;
            } else if (
                i + 1 < n &&
                '૽૾૿'.includes(chars[i + 1]) &&
                Object.hasOwn(KHOJA_MAP, ch + chars[i + 1])
            ) {
                cIpa = KHOJA_MAP[ch + chars[i + 1]];
                reasons.push('khoja-arabic-convention-dependent');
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
            onsetParts.push(cIpa);
            if (i < n && VIRAMAS.has(chars[i])) {
                if (isViramaEnd(chars, i)) hasViramaEnd = true;
                i += 1;
            }
            continue;
        }
        if (UNCERTAIN_VOWELS.has(ch)) reasons.push('extended-vowel-profile-dependent');
        if (VOWEL_CHARS.has(ch)) vowelChar = ch;
        i += 1;
    }

    if (
        (chars.includes('ज') && chars.includes('ञ') && chars.includes('्')) ||
        (chars.includes('જ') && chars.includes('ઞ') && chars.includes('્'))
    ) {
        reasons.push('jnya-cluster-regional-variation');
        if (language === 'sanskrit') {
            alts.push('ɡj', 'd̪ɲ', 'ɡn');
        } else if (language === 'gujarati') {
            onsetParts.splice(0, onsetParts.length, 'ɡ', 'n');
            alts.push('ɟɲ', 'ɡj');
        } else {
            onsetParts.splice(0, onsetParts.length, 'ɡ', 'j');
            alts.push('ɟɲ', 'd̪ɲ');
        }
    }
    if (chars.includes('व') || chars.includes('વ')) {
        reasons.push('labiodental-approximant-allophony');
        alts.push('w');
    }

    const onsetIpa = onsetParts.join('');
    if (hasViramaEnd || hasSukun) {
        return {
            onsetIpa,
            vowelIpa: '',
            hasInherent: false,
            hasExplicit: false,
            hasNasal: hasAnusvara,
            hasVisarga,
            alts,
            reasons,
        };
    }

    const [vBase, vAlts, vReason] = vowelIpa(vowelChar, language);
    let vIpa = vBase;
    if (vReason) reasons.push(vReason);
    alts.push(...vAlts);
    if (hasCandrabindu) vIpa += '\u0303';
    if (hasAnusvara) {
        reasons.push('anusvara-nasal-realization');
        vIpa += '\u0303';
        alts.push('homorganic-nasal-stop');
    }
    if (hasVisarga) vIpa += 'h';
    return {
        onsetIpa,
        vowelIpa: vIpa,
        hasInherent: vowelChar === null && onsetParts.length > 0,
        hasExplicit: vowelChar !== null,
        hasNasal: hasAnusvara || hasCandrabindu,
        hasVisarga,
        alts,
        reasons,
    };
}

/** Rule-based non-neural G2P converting Devanagari/Gujarati text into phonemic IPA. */
export function brahmicToIpa(text, language = 'sanskrit', schwaPolicy = 'language') {
    if (typeof language !== 'string') throw new TypeError('language must be a string');
    if (typeof schwaPolicy !== 'string') throw new TypeError('schwaPolicy must be a string');
    const lang = language.toLowerCase();
    const pol = schwaPolicy.toLowerCase();
    if (!SUPPORTED_LANGUAGES.has(lang)) {
        throw new RangeError(`Unsupported G2P language: ${language}`);
    }
    if (!SCHWA_POLICIES.has(pol)) throw new RangeError(`Unsupported schwa policy: ${schwaPolicy}`);
    const scalarRes = inspectUnicodeScalars(text);
    if (scalarRes.scalars === null) {
        return {
            original: text,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            language: lang,
            schwaPolicy: pol,
            notation: 'phonemic',
            ipa: null,
            words: null,
            ambiguityCount: null,
            provenance: 'Panini Astadhyayi / Ohala (1977) / Cardona Gujarati Grammar',
        };
    }
    const aksRes = inspectAksaras(text);
    const rawWords = [];
    let cur = [];
    for (const u of aksRes.units) {
        if (u.script === 'Devanagari' || u.script === 'Gujarati') {
            cur.push(u);
        } else {
            if (cur.length > 0) {
                rawWords.push(cur);
                cur = [];
            }
        }
    }
    if (cur.length > 0) rawWords.push(cur);
    if (rawWords.length === 0) {
        return {
            original: text,
            status: 'unavailable',
            reason: 'No Devanagari or Gujarati words present',
            language: lang,
            schwaPolicy: pol,
            notation: 'phonemic',
            ipa: null,
            words: [],
            ambiguityCount: 0,
            provenance: 'Panini Astadhyayi / Ohala (1977) / Cardona Gujarati Grammar',
        };
    }

    const delFinal = pol === 'final' || (pol === 'language' && SCHWA_DELETING_LANGUAGES.has(lang));
    const delMedial = pol === 'language' && SCHWA_DELETING_LANGUAGES.has(lang);

    const wordEntries = [];
    const allIpaWords = [];
    let totalAmbiguities = 0;
    for (const wUnits of rawWords) {
        const parsed = wUnits.map((u) => parseAksaraIpa(u.text, lang));
        const m = wUnits.length;
        const deleted = Array(m).fill(false);
        if (delFinal && m >= 2) {
            const last = parsed[m - 1];
            if (
                last.hasInherent &&
                wUnits[m - 1].conjunctBonds === 0 &&
                !last.hasNasal &&
                !last.hasVisarga &&
                last.onsetIpa !== ''
            ) {
                deleted[m - 1] = true;
            }
        }
        if (delMedial && m >= 3) {
            for (let idx = 1; idx < m - 1; idx += 1) {
                const c = parsed[idx];
                const p = parsed[idx - 1];
                const nx = parsed[idx + 1];
                if (
                    c.hasInherent &&
                    wUnits[idx].conjunctBonds === 0 &&
                    !c.hasNasal &&
                    !c.hasVisarga &&
                    !deleted[idx - 1] &&
                    (p.hasInherent || p.hasExplicit) &&
                    nx.hasExplicit &&
                    !deleted[idx + 1]
                ) {
                    deleted[idx] = true;
                }
            }
        }

        const sylIpa = [];
        const wordAlts = [];
        const wordReasons = [];
        for (let idx = 0; idx < m; idx += 1) {
            const item = parsed[idx];
            wordAlts.push(...item.alts);
            wordReasons.push(...item.reasons);
            if (deleted[idx] || (item.vowelIpa === '' && item.onsetIpa !== '')) {
                if (sylIpa.length > 0) sylIpa[sylIpa.length - 1] += item.onsetIpa;
                else sylIpa.push(item.onsetIpa);
            } else {
                sylIpa.push(item.onsetIpa + item.vowelIpa);
            }
        }
        const joined = sylIpa.join('.');
        const uniqueReasons = Array.from(new Set(wordReasons));
        const uniqueAlts = Array.from(new Set(wordAlts));
        if (uniqueReasons.length > 0) totalAmbiguities += 1;
        wordEntries.push({
            word: wUnits.map((u) => u.text).join(''),
            ipa: `/${joined}/`,
            syllables: sylIpa,
            alternatives: uniqueAlts,
            ambiguousReasons: uniqueReasons,
        });
        allIpaWords.push(joined);
    }

    const hasAmbig = totalAmbiguities > 0;
    return {
        original: text,
        status: hasAmbig ? 'uncertain' : 'observed',
        reason: hasAmbig ? 'One or more segments carry profile or lexical ambiguity' : null,
        language: lang,
        schwaPolicy: pol,
        notation: 'phonemic',
        ipa: `/${allIpaWords.join(' ')}/`,
        words: wordEntries,
        ambiguityCount: totalAmbiguities,
        provenance: 'Panini Astadhyayi / Ohala (1977) / Cardona Gujarati Grammar',
    };
}
export const brahmic_to_ipa = brahmicToIpa;
