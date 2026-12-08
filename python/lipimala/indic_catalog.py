"""Source-backed profile registry, script-trap catalog, and Latin-collision resolver."""

from __future__ import annotations

import unicodedata

from .text_inspection import inspect_unicode_scalars

_PROFILES: dict[str, dict] = {
    'sanskrit': {
        'id': 'sanskrit',
        'kind': 'language',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Devanagari',
        'period': 'classical',
        'schwaPolicy': 'none',
        'anusvaraAddsWeight': True,
        'vowelLengthContrast': True,
        'primaryCitations': ['Panini Astadhyayi', 'Unicode 18.0.0 Ch. 12'],
    },
    'hindi': {
        'id': 'hindi',
        'kind': 'language',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Devanagari',
        'period': 'modern',
        'schwaPolicy': 'language',
        'anusvaraAddsWeight': True,
        'vowelLengthContrast': True,
        'primaryCitations': [
            'Ohala (1977)',
            'Narasimhan, Sproat & Kiraz',
            'Central Hindi Directorate',
        ],
    },
    'gujarati': {
        'id': 'gujarati',
        'kind': 'language',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Gujarati',
        'period': 'modern',
        'schwaPolicy': 'language',
        'anusvaraAddsWeight': True,
        'vowelLengthContrast': False,
        'primaryCitations': ['Cardona Gujarati Reference Grammar', 'Sarth Gujarati Jodanikosh'],
    },
    'awadhi': {
        'id': 'awadhi',
        'kind': 'language',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Devanagari',
        'period': 'historical-classical',
        'schwaPolicy': 'none',
        'anusvaraAddsWeight': True,
        'vowelLengthContrast': True,
        'primaryCitations': ['Unicode 18.0.0 Ch. 12', 'Classical Awadhi Orthography'],
    },
    'braj': {
        'id': 'braj',
        'kind': 'language',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Devanagari',
        'period': 'historical-classical',
        'schwaPolicy': 'none',
        'anusvaraAddsWeight': True,
        'vowelLengthContrast': True,
        'primaryCitations': ['Classical Braj Bhasha Orthography', 'Unicode 18.0.0 Ch. 12'],
    },
    'prakrit': {
        'id': 'prakrit',
        'kind': 'language',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Devanagari',
        'period': 'historical-classical',
        'schwaPolicy': 'none',
        'anusvaraAddsWeight': True,
        'vowelLengthContrast': True,
        'primaryCitations': ['Classical Prakrit Orthography', 'IAST/ISO 15919'],
    },
    'strictIast': {
        'id': 'strictIast',
        'kind': 'latin-scheme',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Latin',
        'period': 'scholarly-sanskrit',
        'renderingIsInjective': True,
        'primaryCitations': ['IAST (Geneva 1894 / Athens 1912)', 'ALA-LC Sanskrit 2012'],
    },
    'iso15919Core': {
        'id': 'iso15919Core',
        'kind': 'latin-scheme',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Latin',
        'period': 'modern-pan-indic',
        'renderingIsInjective': True,
        'primaryCitations': ['ISO 15919:2001'],
    },
    'extendedIndic': {
        'id': 'extendedIndic',
        'kind': 'latin-scheme',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Latin',
        'period': 'extended-indic-vedic-khoja',
        'renderingIsInjective': True,
        'primaryCitations': ['ISO 15919:2001', 'Unicode 18.0.0', 'L2/15-103'],
    },
    'harvardKyoto': {
        'id': 'harvardKyoto',
        'kind': 'latin-scheme',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Latin',
        'period': 'ascii-scholarly',
        'renderingIsInjective': False,
        'primaryCitations': ['Harvard-Kyoto ASCII Convention'],
    },
    'itrans': {
        'id': 'itrans',
        'kind': 'latin-scheme',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Latin',
        'period': 'ascii-transliteration',
        'renderingIsInjective': False,
        'primaryCitations': ['ITRANS 5.30 Specification'],
    },
    'hunterian': {
        'id': 'hunterian',
        'kind': 'latin-scheme',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Latin',
        'period': 'readable-colonial-standard',
        'renderingIsInjective': False,
        'primaryCitations': ['Hunterian / Survey of India Transliteration'],
    },
    'plainEnglish': {
        'id': 'plainEnglish',
        'kind': 'latin-scheme',
        'status': 'observed',
        'curatedRules': True,
        'script': 'Latin',
        'period': 'readable-natural',
        'renderingIsInjective': False,
        'primaryCitations': ['lipimala Natural Readable Profile'],
    },
}

_UNCURATED_VARIETIES = (
    ('pali', 'Devanagari', 'historical-classical'),
    ('apabhramsha', 'Devanagari', 'historical-classical'),
    ('sadhukkari', 'Devanagari', 'historical-mixed'),
    ('rajasthani', 'Devanagari', 'regional-modern-historical'),
    ('bhojpuri', 'Devanagari', 'regional-modern'),
    ('maithili', 'Devanagari', 'regional-modern'),
    ('haryanvi', 'Devanagari', 'regional-modern'),
    ('bundeli', 'Devanagari', 'regional-modern'),
    ('magahi', 'Devanagari', 'regional-modern'),
    ('chhattisgarhi', 'Devanagari', 'regional-modern'),
    ('marathi', 'Devanagari', 'modern'),
    ('konkani', 'Devanagari', 'modern'),
    ('sindhi-devanagari', 'Devanagari', 'modern'),
    ('kashmiri-devanagari', 'Devanagari', 'modern'),
    ('nepali', 'Devanagari', 'modern'),
    ('gujarati-khoja', 'Gujarati', 'historical-islamic-liturgical'),
    ('gujarati-dialectal', 'Gujarati', 'regional-modern'),
)

for _vid, _vscript, _vperiod in _UNCURATED_VARIETIES:
    _PROFILES[_vid] = {
        'id': _vid,
        'kind': 'language-variety',
        'status': 'uncertain',
        'curatedRules': False,
        'reason': 'Curated dialect/period phonology and schwa rules pending sourced validation',
        'script': _vscript,
        'period': _vperiod,
        'schwaPolicy': None,
        'anusvaraAddsWeight': None,
        'vowelLengthContrast': None,
        'primaryCitations': ['Unicode 18.0.0 Ch. 12'],
    }


def list_profiles() -> dict:
    """List all registered language, variety, and Latin scheme profiles."""
    return {
        'status': 'observed',
        'profileCount': len(_PROFILES),
        'curatedCount': sum(1 for p in _PROFILES.values() if p['curatedRules']),
        'uncuratedCount': sum(1 for p in _PROFILES.values() if not p['curatedRules']),
        'profiles': [dict(v) for v in _PROFILES.values()],
    }


listProfiles = list_profiles


def get_profile(name: str) -> dict:
    """Look up a formal Class B/C profile entry by name."""
    if not isinstance(name, str):
        raise TypeError('Profile name must be a string')
    key = name.strip()
    if key in _PROFILES:
        return dict(_PROFILES[key])
    lower = key.lower()
    for pid, entry in _PROFILES.items():
        if pid.lower() == lower:
            return dict(entry)
    return {
        'id': name,
        'kind': None,
        'status': 'unavailable',
        'curatedRules': False,
        'reason': f'Unknown profile: {name}',
        'primaryCitations': [],
    }


getProfile = get_profile


_TRAP_DEFINITIONS: list[tuple[frozenset[int], str, str, str, str]] = [
    (
        frozenset([0x0979, 0x0AF9]),
        'avestan-zha-zhe',
        'info',
        'Avestan ZHA/ZHE (/ʒ/) paired across Devanagari and Gujarati; outside classical IAST.',
        'Maps to zh in extended Latin and pairs U+0979 <-> U+0AF9.',
    ),
    (
        frozenset([0x097A]),
        'heavy-ya-jjya',
        'warning',
        'Devanagari heavy YA (U+097A) has no universal Gujarati or IAST counterpart.',
        'Pragmatic fallback to Gujarati ય़ / ય when exact recovery is not active.',
    ),
    (
        frozenset([0x097D, 0x093D, 0x0ABD]),
        'glottal-stop-vs-avagraha',
        'warning',
        'U+097D is Limbu glottal stop /ʔ/, whereas U+093D/U+0ABD are Sanskrit avagraha elision signs.',
        'Gujarati has no dedicated glottal stop and falls back pragmatically to ઽ.',
    ),
    (
        frozenset([0x0978]),
        'marwari-dda',
        'warning',
        'Marwari DDA (U+0978, /ɖ/) contrasts with flapped ड (/ɽ/) in Marwari orthography.',
        'Pragmatic Gujarati fallback is ડ, which collapses the Marwari contrast.',
    ),
    (
        frozenset([0x097B, 0x097C, 0x097E, 0x097F, 0x11B0A]),
        'sindhi-implosives',
        'warning',
        'Sindhi implosives (U+097B..U+097F, U+11B0A) have no dedicated Gujarati atomic code points.',
        'Pragmatic fallback uses Gujarati base + nukta (ગ઼, જ઼, ડ઼, બ઼).',
    ),
    (
        frozenset(
            [
                0x0904,
                0x090D,
                0x090E,
                0x0911,
                0x0912,
                0x0945,
                0x0946,
                0x0949,
                0x094A,
                0x0972,
                0x0A8D,
                0x0A91,
                0x0AC5,
                0x0AC9,
            ]
        ),
        'candra-vs-short-e-o',
        'warning',
        'Candra E/O (ऍ/ॅ/ઍ/ૅ = ê, ऑ/ॉ/ઑ/ૉ = ô) mark vowel quality, unlike Dravidian/Kashmiri short ऎ/ऒ (e/o) and Awadhi ऄ (short e).',
        'Short ऎ/ऒ fall back pragmatically to એ/ઓ in Gujarati.',
    ),
    (
        frozenset(range(0xA8E0, 0xA8EA)),
        'samaveda-combining-digits',
        'warning',
        'U+A8E0..U+A8E9 are combining Samaveda cantillation marks, never cardinal numerals.',
        'Preserved as Vedic annotations; never converted as digits.',
    ),
    (
        frozenset([*range(0x0966, 0x0970), *range(0x0AE6, 0x0AF0)]),
        'script-numerals',
        'info',
        'Script-specific cardinal digits (०-९ / ૦-૯) follow explicit digit conversion policy.',
        'Converted or preserved according to IndicScriptDigitPolicy.',
    ),
    (
        frozenset(range(0xA8F2, 0xA8F8)),
        'extended-nasalization-signs',
        'warning',
        'Devanagari Extended nasalization signs (U+A8F2..U+A8F7) encode recitational distinctions not 1:1 with ઁ/ં.',
        'Pragmatic fallback to Gujarati ં / ઁ when converting directly.',
    ),
    (
        frozenset([0x0951, 0x0952, 0x1CDA, *range(0x1CD0, 0x1CE9)]),
        'shared-vedic-marks',
        'info',
        'U+0951/U+0952 and Vedic Extensions are shared across Devanagari and Gujarati; Samavedic melody is not recoverable from plain text alone.',
        'Preserved across Devanagari and Gujarati; mapped to combining accents in IAST.',
    ),
    (
        frozenset([0x0950, 0x0AD0, 0xA8FD]),
        'om-sign-vs-syllable',
        'info',
        'Dedicated Om signs (ॐ/ૐ/ꣽ) are distinct from ordinary oṃ sequences unless edition policy equates them.',
        'Jain Om (ꣽ) falls back to ૐ/oṃ.',
    ),
    (
        frozenset([0x0929, 0x0931, 0x0934, *range(0x0958, 0x0960)]),
        'nuqta-canonical-exclusion',
        'info',
        'Precomposed Devanagari nukta code points decompose under UAX #15 NFC/NFD and never recompose in NFC.',
        'Use exact-source metadata when precomposed vs decomposed code-point identity matters.',
    ),
    (
        frozenset(range(0x0AFA, 0x0B00)),
        'gujarati-khoja-signs',
        'warning',
        'Khoja Arabic-transliteration signs (U+0AFA..U+0AFF) depend on declared Arabic convention; shadda (ૻ) does not delete inherent vowel.',
        'Functional analogues only outside Gujarati Khoja texts.',
    ),
    (
        frozenset([0x0900]),
        'inverted-candrabindu',
        'info',
        'Devanagari inverted candrabindu (U+0900) shares Latin nasalization token with U+0901.',
        'Pragmatic Gujarati fallback to ઁ.',
    ),
]


def inspect_script_traps(text: str) -> dict:
    """Detect all cataloged character-level script traps and non-1:1 Unicode extensions."""
    scalar_res = inspect_unicode_scalars(text)
    scalars = scalar_res['scalars']
    if scalars is None:
        return {
            'original': text,
            'status': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'trapCount': None,
            'traps': None,
            'provenance': 'Unicode 18.0.0 / ISO 15919 / ALA-LC / L2-15-103',
        }
    traps: list[dict] = []
    for idx, cp in enumerate(scalars):
        script = (
            'Gujarati'
            if 0x0A80 <= cp <= 0x0AFF
            else 'Devanagari'
            if (0x0900 <= cp <= 0x097F or 0xA8E0 <= cp <= 0xA8FF or 0x11B00 <= cp <= 0x11B5F)
            else 'Inherited'
        )
        for cps, trap_id, severity, summary, fallback in _TRAP_DEFINITIONS:
            if cp in cps:
                traps.append(
                    {
                        'trapId': trap_id,
                        'scalarOffset': idx,
                        'scalar': chr(cp),
                        'hex': f'U+{cp:04X}',
                        'script': script,
                        'severity': severity,
                        'summary': summary,
                        'pragmaticFallback': fallback,
                    }
                )
        if cp in (0x093C, 0x0ABC) and idx > 0:
            traps.append(
                {
                    'trapId': 'decomposed-nuqta',
                    'scalarOffset': idx - 1,
                    'scalar': chr(scalars[idx - 1]) + chr(cp),
                    'hex': f'U+{scalars[idx - 1]:04X}+U+{cp:04X}',
                    'script': script,
                    'severity': 'info',
                    'summary': 'Decomposed base + nukta sequence; preserve sequence when bibliographic identity matters.',
                    'pragmaticFallback': 'Canonical UAX #15 form equals decomposed sequence for U+0958..U+095F.',
                }
            )
    return {
        'original': text,
        'status': 'observed',
        'reason': None,
        'trapCount': len(traps),
        'traps': traps,
        'provenance': 'Unicode 18.0.0 / ISO 15919 / ALA-LC / L2-15-103',
    }


inspectScriptTraps = inspect_script_traps


_LATIN_COLLISIONS: dict[str, dict[str, dict[str, str] | None]] = {
    'ṛ': {
        'strictIast': {'devanagari': 'ऋ', 'gujarati': 'ઋ', 'role': 'vocalic-r'},
        'iso15919Core': {'devanagari': 'ड़', 'gujarati': 'ડ઼', 'role': 'retroflex-flap'},
        'alaLcSanskrit': {'devanagari': 'ऋ', 'gujarati': 'ઋ', 'role': 'vocalic-r'},
    },
    'ḷ': {
        'strictIast': {'devanagari': 'ऌ', 'gujarati': 'ઌ', 'role': 'vocalic-l'},
        'iso15919Core': {'devanagari': 'ळ', 'gujarati': 'ળ', 'role': 'retroflex-lateral'},
        'alaLcSanskrit': {'devanagari': 'ऌ', 'gujarati': 'ઌ', 'role': 'vocalic-l'},
    },
    'ḻ': {
        'strictIast': None,
        'iso15919Core': {'devanagari': 'ऴ', 'gujarati': 'ળ઼', 'role': 'retroflex-approximant'},
        'alaLcSanskrit': {'devanagari': 'ळ', 'gujarati': 'ળ', 'role': 'retroflex-lateral'},
    },
    'e': {
        'strictIast': {'devanagari': 'ए', 'gujarati': 'એ', 'role': 'standard-long-e'},
        'iso15919Core': {'devanagari': 'ऎ', 'gujarati': 'એ', 'role': 'short-e'},
        'alaLcSanskrit': {'devanagari': 'ए', 'gujarati': 'એ', 'role': 'standard-long-e'},
    },
    'o': {
        'strictIast': {'devanagari': 'ओ', 'gujarati': 'ઓ', 'role': 'standard-long-o'},
        'iso15919Core': {'devanagari': 'ऒ', 'gujarati': 'ઓ', 'role': 'short-o'},
        'alaLcSanskrit': {'devanagari': 'ओ', 'gujarati': 'ઓ', 'role': 'standard-long-o'},
    },
    'k͟h': {
        'strictIast': None,
        'iso15919Core': {'devanagari': 'ख़', 'gujarati': 'ખ઼', 'role': 'velar-fricative'},
        'alaLcSanskrit': None,
    },
    'ġ': {
        'strictIast': None,
        'iso15919Core': {'devanagari': 'ग़', 'gujarati': 'ગ઼', 'role': 'uvular-fricative'},
        'alaLcSanskrit': None,
    },
    'ẏ': {
        'strictIast': None,
        'iso15919Core': {'devanagari': 'य़', 'gujarati': 'ય઼', 'role': 'heavy-ya-yya'},
        'alaLcSanskrit': None,
    },
    'ṃ': {
        'strictIast': {'devanagari': 'ं', 'gujarati': 'ં', 'role': 'anusvara'},
        'iso15919Core': {'devanagari': 'ं', 'gujarati': 'ં', 'role': 'anusvara'},
        'alaLcSanskrit': {'devanagari': 'ं', 'gujarati': 'ં', 'role': 'anusvara'},
    },
    'ṁ': {
        'strictIast': None,
        'iso15919Core': {'devanagari': 'ं', 'gujarati': 'ં', 'role': 'anusvara-iso'},
        'alaLcSanskrit': None,
    },
}


def resolve_latin_collision(token: str, scheme: str | None = None) -> dict:
    """Resolve cross-scheme Latin sequence collisions (ṛ, ḷ, ḻ, e, o, k͟h, ġ, ẏ, ṃ, ṁ)."""
    if not isinstance(token, str):
        raise TypeError('token must be a string')
    if scheme is not None and not isinstance(scheme, str):
        raise TypeError('scheme must be a string or null')
    norm_tok = unicodedata.normalize('NFC', token.strip().lower())
    if norm_tok not in _LATIN_COLLISIONS:
        return {
            'token': token,
            'scheme': scheme,
            'kind': 'unavailable',
            'reason': f'Token not in cataloged collision set: {token}',
            'resolved': None,
            'candidates': None,
        }
    mapping = _LATIN_COLLISIONS[norm_tok]
    if scheme is not None:
        if scheme not in ('strictIast', 'iso15919Core', 'alaLcSanskrit'):
            raise ValueError(f'Unsupported scheme: {scheme}')
        entry = mapping[scheme]
        if entry is None:
            return {
                'token': token,
                'scheme': scheme,
                'kind': 'N/A',
                'reason': f'Token {norm_tok} is not native to {scheme}',
                'resolved': None,
                'candidates': mapping,
            }
        return {
            'token': token,
            'scheme': scheme,
            'kind': 'observed',
            'reason': None,
            'resolved': dict(entry),
            'candidates': mapping,
        }
    distinct = {(v['devanagari'], v['role']) for v in mapping.values() if v is not None}
    if len(distinct) == 1:
        only = next(v for v in mapping.values() if v is not None)
        return {
            'token': token,
            'scheme': None,
            'kind': 'observed',
            'reason': None,
            'resolved': dict(only),
            'candidates': mapping,
        }
    return {
        'token': token,
        'scheme': None,
        'kind': 'uncertain',
        'reason': 'Token maps to different Indic characters across declared schemes',
        'resolved': None,
        'candidates': mapping,
    }


resolveLatinCollision = resolve_latin_collision

__all__ = [
    'getProfile',
    'get_profile',
    'inspectScriptTraps',
    'inspect_script_traps',
    'listProfiles',
    'list_profiles',
    'resolveLatinCollision',
    'resolve_latin_collision',
]
