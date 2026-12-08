/** Source-backed profile registry, script-trap catalog, and Latin-collision resolver. */

import { inspectUnicodeScalars } from './text-inspection.js';

const PROFILES = {
    sanskrit: {
        id: 'sanskrit',
        kind: 'language',
        status: 'observed',
        curatedRules: true,
        script: 'Devanagari',
        period: 'classical',
        schwaPolicy: 'none',
        anusvaraAddsWeight: true,
        vowelLengthContrast: true,
        primaryCitations: ['Panini Astadhyayi', 'Unicode 18.0.0 Ch. 12'],
    },
    hindi: {
        id: 'hindi',
        kind: 'language',
        status: 'observed',
        curatedRules: true,
        script: 'Devanagari',
        period: 'modern',
        schwaPolicy: 'language',
        anusvaraAddsWeight: true,
        vowelLengthContrast: true,
        primaryCitations: [
            'Ohala (1977)',
            'Narasimhan, Sproat & Kiraz',
            'Central Hindi Directorate',
        ],
    },
    gujarati: {
        id: 'gujarati',
        kind: 'language',
        status: 'observed',
        curatedRules: true,
        script: 'Gujarati',
        period: 'modern',
        schwaPolicy: 'language',
        anusvaraAddsWeight: true,
        vowelLengthContrast: false,
        primaryCitations: ['Cardona Gujarati Reference Grammar', 'Sarth Gujarati Jodanikosh'],
    },
    awadhi: {
        id: 'awadhi',
        kind: 'language',
        status: 'observed',
        curatedRules: true,
        script: 'Devanagari',
        period: 'historical-classical',
        schwaPolicy: 'none',
        anusvaraAddsWeight: true,
        vowelLengthContrast: true,
        primaryCitations: ['Unicode 18.0.0 Ch. 12', 'Classical Awadhi Orthography'],
    },
    braj: {
        id: 'braj',
        kind: 'language',
        status: 'observed',
        curatedRules: true,
        script: 'Devanagari',
        period: 'historical-classical',
        schwaPolicy: 'none',
        anusvaraAddsWeight: true,
        vowelLengthContrast: true,
        primaryCitations: ['Classical Braj Bhasha Orthography', 'Unicode 18.0.0 Ch. 12'],
    },
    prakrit: {
        id: 'prakrit',
        kind: 'language',
        status: 'observed',
        curatedRules: true,
        script: 'Devanagari',
        period: 'historical-classical',
        schwaPolicy: 'none',
        anusvaraAddsWeight: true,
        vowelLengthContrast: true,
        primaryCitations: ['Classical Prakrit Orthography', 'IAST/ISO 15919'],
    },
    strictIast: {
        id: 'strictIast',
        kind: 'latin-scheme',
        status: 'observed',
        curatedRules: true,
        script: 'Latin',
        period: 'scholarly-sanskrit',
        renderingIsInjective: true,
        primaryCitations: ['IAST (Geneva 1894 / Athens 1912)', 'ALA-LC Sanskrit 2012'],
    },
    iso15919Core: {
        id: 'iso15919Core',
        kind: 'latin-scheme',
        status: 'observed',
        curatedRules: true,
        script: 'Latin',
        period: 'modern-pan-indic',
        renderingIsInjective: true,
        primaryCitations: ['ISO 15919:2001'],
    },
    extendedIndic: {
        id: 'extendedIndic',
        kind: 'latin-scheme',
        status: 'observed',
        curatedRules: true,
        script: 'Latin',
        period: 'extended-indic-vedic-khoja',
        renderingIsInjective: true,
        primaryCitations: ['ISO 15919:2001', 'Unicode 18.0.0', 'L2/15-103'],
    },
    harvardKyoto: {
        id: 'harvardKyoto',
        kind: 'latin-scheme',
        status: 'observed',
        curatedRules: true,
        script: 'Latin',
        period: 'ascii-scholarly',
        renderingIsInjective: false,
        primaryCitations: ['Harvard-Kyoto ASCII Convention'],
    },
    itrans: {
        id: 'itrans',
        kind: 'latin-scheme',
        status: 'observed',
        curatedRules: true,
        script: 'Latin',
        period: 'ascii-transliteration',
        renderingIsInjective: false,
        primaryCitations: ['ITRANS 5.30 Specification'],
    },
    hunterian: {
        id: 'hunterian',
        kind: 'latin-scheme',
        status: 'observed',
        curatedRules: true,
        script: 'Latin',
        period: 'readable-colonial-standard',
        renderingIsInjective: false,
        primaryCitations: ['Hunterian / Survey of India Transliteration'],
    },
    plainEnglish: {
        id: 'plainEnglish',
        kind: 'latin-scheme',
        status: 'observed',
        curatedRules: true,
        script: 'Latin',
        period: 'readable-natural',
        renderingIsInjective: false,
        primaryCitations: ['lipimala Natural Readable Profile'],
    },
};

for (const [vid, vscript, vperiod] of [
    ['pali', 'Devanagari', 'historical-classical'],
    ['apabhramsha', 'Devanagari', 'historical-classical'],
    ['sadhukkari', 'Devanagari', 'historical-mixed'],
    ['rajasthani', 'Devanagari', 'regional-modern-historical'],
    ['bhojpuri', 'Devanagari', 'regional-modern'],
    ['maithili', 'Devanagari', 'regional-modern'],
    ['haryanvi', 'Devanagari', 'regional-modern'],
    ['bundeli', 'Devanagari', 'regional-modern'],
    ['magahi', 'Devanagari', 'regional-modern'],
    ['chhattisgarhi', 'Devanagari', 'regional-modern'],
    ['marathi', 'Devanagari', 'modern'],
    ['konkani', 'Devanagari', 'modern'],
    ['sindhi-devanagari', 'Devanagari', 'modern'],
    ['kashmiri-devanagari', 'Devanagari', 'modern'],
    ['nepali', 'Devanagari', 'modern'],
    ['gujarati-khoja', 'Gujarati', 'historical-islamic-liturgical'],
    ['gujarati-dialectal', 'Gujarati', 'regional-modern'],
]) {
    PROFILES[vid] = {
        id: vid,
        kind: 'language-variety',
        status: 'uncertain',
        curatedRules: false,
        reason: 'Curated dialect/period phonology and schwa rules pending sourced validation',
        script: vscript,
        period: vperiod,
        schwaPolicy: null,
        anusvaraAddsWeight: null,
        vowelLengthContrast: null,
        primaryCitations: ['Unicode 18.0.0 Ch. 12'],
    };
}

/** List all registered language, variety, and Latin scheme profiles. */
export function listProfiles() {
    const all = Object.values(PROFILES);
    return {
        status: 'observed',
        profileCount: all.length,
        curatedCount: all.filter((p) => p.curatedRules).length,
        uncuratedCount: all.filter((p) => !p.curatedRules).length,
        profiles: all.map((p) => ({ ...p, primaryCitations: [...p.primaryCitations] })),
    };
}
export const list_profiles = listProfiles;

/** Look up a formal Class B/C profile entry by name. */
export function getProfile(name) {
    if (typeof name !== 'string') throw new TypeError('Profile name must be a string');
    const key = name.trim();
    if (Object.hasOwn(PROFILES, key)) {
        const p = PROFILES[key];
        return { ...p, primaryCitations: [...p.primaryCitations] };
    }
    const lower = key.toLowerCase();
    for (const [pid, entry] of Object.entries(PROFILES)) {
        if (pid.toLowerCase() === lower) {
            return { ...entry, primaryCitations: [...entry.primaryCitations] };
        }
    }
    return {
        id: name,
        kind: null,
        status: 'unavailable',
        curatedRules: false,
        reason: `Unknown profile: ${name}`,
        primaryCitations: [],
    };
}
export const get_profile = getProfile;

function rangeSet(lo, hi) {
    const out = [];
    for (let cp = lo; cp <= hi; cp += 1) out.push(cp);
    return out;
}

const TRAP_DEFINITIONS = [
    [
        new Set([0x0979, 0x0af9]),
        'avestan-zha-zhe',
        'info',
        'Avestan ZHA/ZHE (/ʒ/) paired across Devanagari and Gujarati; outside classical IAST.',
        'Maps to zh in extended Latin and pairs U+0979 <-> U+0AF9.',
    ],
    [
        new Set([0x097a]),
        'heavy-ya-jjya',
        'warning',
        'Devanagari heavy YA (U+097A) has no universal Gujarati or IAST counterpart.',
        'Pragmatic fallback to Gujarati ય़ / ય when exact recovery is not active.',
    ],
    [
        new Set([0x097d, 0x093d, 0x0abd]),
        'glottal-stop-vs-avagraha',
        'warning',
        'U+097D is Limbu glottal stop /ʔ/, whereas U+093D/U+0ABD are Sanskrit avagraha elision signs.',
        'Gujarati has no dedicated glottal stop and falls back pragmatically to ઽ.',
    ],
    [
        new Set([0x0978]),
        'marwari-dda',
        'warning',
        'Marwari DDA (U+0978, /ɖ/) contrasts with flapped ड (/ɽ/) in Marwari orthography.',
        'Pragmatic Gujarati fallback is ડ, which collapses the Marwari contrast.',
    ],
    [
        new Set([0x097b, 0x097c, 0x097e, 0x097f, 0x11b0a]),
        'sindhi-implosives',
        'warning',
        'Sindhi implosives (U+097B..U+097F, U+11B0A) have no dedicated Gujarati atomic code points.',
        'Pragmatic fallback uses Gujarati base + nukta (ગ઼, જ઼, ડ઼, બ઼).',
    ],
    [
        new Set([
            0x0904, 0x090d, 0x090e, 0x0911, 0x0912, 0x0945, 0x0946, 0x0949, 0x094a, 0x0972, 0x0a8d,
            0x0a91, 0x0ac5, 0x0ac9,
        ]),
        'candra-vs-short-e-o',
        'warning',
        'Candra E/O (ऍ/ॅ/ઍ/ૅ = ê, ऑ/ॉ/ઑ/ૉ = ô) mark vowel quality, unlike Dravidian/Kashmiri short ऎ/ऒ (e/o) and Awadhi ऄ (short e).',
        'Short ऎ/ऒ fall back pragmatically to એ/ઓ in Gujarati.',
    ],
    [
        new Set(rangeSet(0xa8e0, 0xa8e9)),
        'samaveda-combining-digits',
        'warning',
        'U+A8E0..U+A8E9 are combining Samaveda cantillation marks, never cardinal numerals.',
        'Preserved as Vedic annotations; never converted as digits.',
    ],
    [
        new Set([...rangeSet(0x0966, 0x096f), ...rangeSet(0x0ae6, 0x0aef)]),
        'script-numerals',
        'info',
        'Script-specific cardinal digits (०-९ / ૦-૯) follow explicit digit conversion policy.',
        'Converted or preserved according to IndicScriptDigitPolicy.',
    ],
    [
        new Set(rangeSet(0xa8f2, 0xa8f7)),
        'extended-nasalization-signs',
        'warning',
        'Devanagari Extended nasalization signs (U+A8F2..U+A8F7) encode recitational distinctions not 1:1 with ઁ/ં.',
        'Pragmatic fallback to Gujarati ં / ઁ when converting directly.',
    ],
    [
        new Set([0x0951, 0x0952, 0x1cda, ...rangeSet(0x1cd0, 0x1ce8)]),
        'shared-vedic-marks',
        'info',
        'U+0951/U+0952 and Vedic Extensions are shared across Devanagari and Gujarati; Samavedic melody is not recoverable from plain text alone.',
        'Preserved across Devanagari and Gujarati; mapped to combining accents in IAST.',
    ],
    [
        new Set([0x0950, 0x0ad0, 0xa8fd]),
        'om-sign-vs-syllable',
        'info',
        'Dedicated Om signs (ॐ/ૐ/ꣽ) are distinct from ordinary oṃ sequences unless edition policy equates them.',
        'Jain Om (ꣽ) falls back to ૐ/oṃ.',
    ],
    [
        new Set([0x0929, 0x0931, 0x0934, ...rangeSet(0x0958, 0x095f)]),
        'nuqta-canonical-exclusion',
        'info',
        'Precomposed Devanagari nukta code points decompose under UAX #15 NFC/NFD and never recompose in NFC.',
        'Use exact-source metadata when precomposed vs decomposed code-point identity matters.',
    ],
    [
        new Set(rangeSet(0x0afa, 0x0aff)),
        'gujarati-khoja-signs',
        'warning',
        'Khoja Arabic-transliteration signs (U+0AFA..U+0AFF) depend on declared Arabic convention; shadda (ૻ) does not delete inherent vowel.',
        'Functional analogues only outside Gujarati Khoja texts.',
    ],
    [
        new Set([0x0900]),
        'inverted-candrabindu',
        'info',
        'Devanagari inverted candrabindu (U+0900) shares Latin nasalization token with U+0901.',
        'Pragmatic Gujarati fallback to ઁ.',
    ],
];

/** Detect all cataloged character-level script traps and non-1:1 Unicode extensions. */
export function inspectScriptTraps(text) {
    const scalarRes = inspectUnicodeScalars(text);
    const scalars = scalarRes.scalars;
    if (scalars === null) {
        return {
            original: text,
            status: 'unavailable',
            reason: 'Invalid Unicode scalar input',
            trapCount: null,
            traps: null,
            provenance: 'Unicode 18.0.0 / ISO 15919 / ALA-LC / L2-15-103',
        };
    }
    const traps = [];
    for (let idx = 0; idx < scalars.length; idx += 1) {
        const cp = scalars[idx];
        const script =
            cp >= 0x0a80 && cp <= 0x0aff
                ? 'Gujarati'
                : (cp >= 0x0900 && cp <= 0x097f) ||
                    (cp >= 0xa8e0 && cp <= 0xa8ff) ||
                    (cp >= 0x11b00 && cp <= 0x11b5f)
                  ? 'Devanagari'
                  : 'Inherited';
        for (const [cps, trapId, severity, summary, fallback] of TRAP_DEFINITIONS) {
            if (cps.has(cp)) {
                traps.push({
                    trapId,
                    scalarOffset: idx,
                    scalar: String.fromCodePoint(cp),
                    hex: `U+${cp.toString(16).toUpperCase().padStart(4, '0')}`,
                    script,
                    severity,
                    summary,
                    pragmaticFallback: fallback,
                });
            }
        }
        if ((cp === 0x093c || cp === 0x0abc) && idx > 0) {
            const prev = scalars[idx - 1];
            traps.push({
                trapId: 'decomposed-nuqta',
                scalarOffset: idx - 1,
                scalar: String.fromCodePoint(prev) + String.fromCodePoint(cp),
                hex: `U+${prev.toString(16).toUpperCase().padStart(4, '0')}+U+${cp.toString(16).toUpperCase().padStart(4, '0')}`,
                script,
                severity: 'info',
                summary:
                    'Decomposed base + nukta sequence; preserve sequence when bibliographic identity matters.',
                pragmaticFallback:
                    'Canonical UAX #15 form equals decomposed sequence for U+0958..U+095F.',
            });
        }
    }
    return {
        original: text,
        status: 'observed',
        reason: null,
        trapCount: traps.length,
        traps,
        provenance: 'Unicode 18.0.0 / ISO 15919 / ALA-LC / L2-15-103',
    };
}
export const inspect_script_traps = inspectScriptTraps;

const LATIN_COLLISIONS = {
    ṛ: {
        strictIast: { devanagari: 'ऋ', gujarati: 'ઋ', role: 'vocalic-r' },
        iso15919Core: { devanagari: 'ड़', gujarati: 'ડ઼', role: 'retroflex-flap' },
        alaLcSanskrit: { devanagari: 'ऋ', gujarati: 'ઋ', role: 'vocalic-r' },
    },
    ḷ: {
        strictIast: { devanagari: 'ऌ', gujarati: 'ઌ', role: 'vocalic-l' },
        iso15919Core: { devanagari: 'ळ', gujarati: 'ળ', role: 'retroflex-lateral' },
        alaLcSanskrit: { devanagari: 'ऌ', gujarati: 'ઌ', role: 'vocalic-l' },
    },
    ḻ: {
        strictIast: null,
        iso15919Core: { devanagari: 'ऴ', gujarati: 'ળ઼', role: 'retroflex-approximant' },
        alaLcSanskrit: { devanagari: 'ळ', gujarati: 'ળ', role: 'retroflex-lateral' },
    },
    e: {
        strictIast: { devanagari: 'ए', gujarati: 'એ', role: 'standard-long-e' },
        iso15919Core: { devanagari: 'ऎ', gujarati: 'એ', role: 'short-e' },
        alaLcSanskrit: { devanagari: 'ए', gujarati: 'એ', role: 'standard-long-e' },
    },
    o: {
        strictIast: { devanagari: 'ओ', gujarati: 'ઓ', role: 'standard-long-o' },
        iso15919Core: { devanagari: 'ऒ', gujarati: 'ઓ', role: 'short-o' },
        alaLcSanskrit: { devanagari: 'ओ', gujarati: 'ઓ', role: 'standard-long-o' },
    },
    k͟h: {
        strictIast: null,
        iso15919Core: { devanagari: 'ख़', gujarati: 'ખ઼', role: 'velar-fricative' },
        alaLcSanskrit: null,
    },
    ġ: {
        strictIast: null,
        iso15919Core: { devanagari: 'ग़', gujarati: 'ગ઼', role: 'uvular-fricative' },
        alaLcSanskrit: null,
    },
    ẏ: {
        strictIast: null,
        iso15919Core: { devanagari: 'य़', gujarati: 'ય઼', role: 'heavy-ya-yya' },
        alaLcSanskrit: null,
    },
    ṃ: {
        strictIast: { devanagari: 'ं', gujarati: 'ં', role: 'anusvara' },
        iso15919Core: { devanagari: 'ं', gujarati: 'ં', role: 'anusvara' },
        alaLcSanskrit: { devanagari: 'ं', gujarati: 'ં', role: 'anusvara' },
    },
    ṁ: {
        strictIast: null,
        iso15919Core: { devanagari: 'ं', gujarati: 'ં', role: 'anusvara-iso' },
        alaLcSanskrit: null,
    },
};

/** Resolve cross-scheme Latin sequence collisions (ṛ, ḷ, ḻ, e, o, k͟h, ġ, ẏ, ṃ, ṁ). */
export function resolveLatinCollision(token, scheme = null) {
    if (typeof token !== 'string') throw new TypeError('token must be a string');
    if (scheme !== null && typeof scheme !== 'string') {
        throw new TypeError('scheme must be a string or null');
    }
    const normTok = token.trim().toLowerCase().normalize('NFC');
    if (!Object.hasOwn(LATIN_COLLISIONS, normTok)) {
        return {
            token,
            scheme,
            kind: 'unavailable',
            reason: `Token not in cataloged collision set: ${token}`,
            resolved: null,
            candidates: null,
        };
    }
    const mapping = LATIN_COLLISIONS[normTok];
    if (scheme !== null) {
        if (!['strictIast', 'iso15919Core', 'alaLcSanskrit'].includes(scheme)) {
            throw new RangeError(`Unsupported scheme: ${scheme}`);
        }
        const entry = mapping[scheme];
        if (entry === null) {
            return {
                token,
                scheme,
                kind: 'N/A',
                reason: `Token ${normTok} is not native to ${scheme}`,
                resolved: null,
                candidates: mapping,
            };
        }
        return {
            token,
            scheme,
            kind: 'observed',
            reason: null,
            resolved: { ...entry },
            candidates: mapping,
        };
    }
    const distinct = new Set(
        Object.values(mapping)
            .filter((v) => v !== null)
            .map((v) => `${v.devanagari}|${v.role}`),
    );
    if (distinct.size === 1) {
        const only = Object.values(mapping).find((v) => v !== null);
        return {
            token,
            scheme: null,
            kind: 'observed',
            reason: null,
            resolved: { ...only },
            candidates: mapping,
        };
    }
    return {
        token,
        scheme: null,
        kind: 'uncertain',
        reason: 'Token maps to different Indic characters across declared schemes',
        resolved: null,
        candidates: mapping,
    };
}
export const resolve_latin_collision = resolveLatinCollision;
