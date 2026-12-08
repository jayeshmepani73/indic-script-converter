#!/usr/bin/env python3
"""Generate reproducible four-port parity and declared-loss reports.

Measures cross-port agreement across Python, JavaScript, Dart, and PHP on
versioned repository verification datasets, separately from external
held-out ground-truth accuracy (reported as `unavailable` when no independent
annotated external corpus is supplied).
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'python'))

from lipimala.indic_inspection import inspect_conversion_loss  # noqa: E402
from lipimala.validation.semantics import unavailable  # noqa: E402

ORACLE_PATH = ROOT / 'javascript/tests/oracle-data.json'
DIRECT_ORACLE_PATH = ROOT / 'php/tests/direct-oracle.json'
JSON_REPORT_PATH = ROOT / 'shared/reports/parity-and-accuracy-report.json'
MD_REPORT_PATH = ROOT / 'docs/parity-and-accuracy-report.md'


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run_python(payload: dict) -> dict[str, list[str]]:
    from lipimala.brahmic_to_latn_iast import (
        BrahmicPlainEnglishOptions,
        BrahmicReadableStyle,
        BrahmicVowelLengthPolicy,
        to_canonical_iast_from_devanagari,
        to_canonical_iast_from_gujarati,
        to_plain_english_from_devanagari,
        to_plain_english_from_gujarati,
    )
    from lipimala.deva_gujr_converter import (
        to_canonical_devanagari_from_gujarati,
        to_canonical_gujarati_from_devanagari,
    )
    from lipimala.latn_iast_to_deva import (
        IastToDevanagariDigitPolicy,
        IastToDevanagariOptions,
        IastToDevanagariPunctuationPolicy,
        to_devanagari_from_iast,
    )
    from lipimala.latn_iast_to_gujr import (
        IastToGujaratiDigitPolicy,
        IastToGujaratiOptions,
        IastToGujaratiPunctuationPolicy,
        to_gujarati_from_iast,
    )
    from lipimala.latn_iast_transcription import to_plain_english_from_iast

    deva_opts = IastToDevanagariOptions(
        punctuation_policy=IastToDevanagariPunctuationPolicy.INDIC_DANDA,
        digit_policy=IastToDevanagariDigitPolicy.CONVERT_TO_SCRIPT,
    )
    gujr_opts = IastToGujaratiOptions(
        punctuation_policy=IastToGujaratiPunctuationPolicy.INDIC_DANDA,
        digit_policy=IastToGujaratiDigitPolicy.CONVERT_TO_SCRIPT,
    )
    nat_opts = BrahmicPlainEnglishOptions(
        readable_style=BrahmicReadableStyle.NATURAL,
        vowel_length=BrahmicVowelLengthPolicy.SMART,
    )
    return {
        'latn_iast_to_deva': [to_devanagari_from_iast(s, deva_opts) for s in payload['latin']],
        'latn_iast_to_gujr': [to_gujarati_from_iast(s, gujr_opts) for s in payload['latin']],
        'latn_iast_to_plain_english': [to_plain_english_from_iast(s) for s in payload['latin']],
        'deva_to_latn_iast': [
            to_canonical_iast_from_devanagari(s) for s in payload['devaSource']
        ],
        'gujr_to_latn_iast': [to_canonical_iast_from_gujarati(s) for s in payload['gujrSource']],
        'latn_iast_to_deva_vedic': [
            to_devanagari_from_iast(s, deva_opts) for s in payload['vedicLatin']
        ],
        'deva_to_gujr': [
            to_canonical_gujarati_from_devanagari(s) for s in payload['devaDirectSource']
        ],
        'gujr_to_deva': [
            to_canonical_devanagari_from_gujarati(s) for s in payload['gujrDirectSource']
        ],
        'deva_to_plain_english_natural': [
            to_plain_english_from_devanagari(s, nat_opts) for s in payload['devaSource']
        ],
        'gujr_to_plain_english_natural': [
            to_plain_english_from_gujarati(s, nat_opts) for s in payload['gujrSource']
        ],
    }


def _run_node(payload_json: str) -> dict[str, list[str]]:
    script = """
import fs from 'node:fs';
import {
    BrahmicPlainEnglishOptions,
    BrahmicReadableStyle,
    BrahmicVowelLengthPolicy,
    IastToDevanagariDigitPolicy,
    IastToDevanagariOptions,
    IastToDevanagariPunctuationPolicy,
    IastToGujaratiDigitPolicy,
    IastToGujaratiOptions,
    IastToGujaratiPunctuationPolicy,
    toCanonicalDevanagariFromGujarati,
    toCanonicalGujaratiFromDevanagari,
    toCanonicalIastFromDevanagari,
    toCanonicalIastFromGujarati,
    toDevanagariFromIast,
    toGujaratiFromIast,
    toPlainEnglishFromDevanagari,
    toPlainEnglishFromGujarati,
    toPlainEnglishFromIast,
} from './javascript/src/index.js';

const payload = JSON.parse(fs.readFileSync(0, 'utf8'));
const devaOpts = new IastToDevanagariOptions({
    punctuationPolicy: IastToDevanagariPunctuationPolicy.INDIC_DANDA,
    digitPolicy: IastToDevanagariDigitPolicy.CONVERT_TO_SCRIPT,
});
const gujrOpts = new IastToGujaratiOptions({
    punctuationPolicy: IastToGujaratiPunctuationPolicy.INDIC_DANDA,
    digitPolicy: IastToGujaratiDigitPolicy.CONVERT_TO_SCRIPT,
});
const natOpts = new BrahmicPlainEnglishOptions({
    readableStyle: BrahmicReadableStyle.NATURAL,
    vowelLength: BrahmicVowelLengthPolicy.SMART,
});
process.stdout.write(JSON.stringify({
    latn_iast_to_deva: payload.latin.map((s) => toDevanagariFromIast(s, devaOpts)),
    latn_iast_to_gujr: payload.latin.map((s) => toGujaratiFromIast(s, gujrOpts)),
    latn_iast_to_plain_english: payload.latin.map((s) => toPlainEnglishFromIast(s)),
    deva_to_latn_iast: payload.devaSource.map((s) => toCanonicalIastFromDevanagari(s)),
    gujr_to_latn_iast: payload.gujrSource.map((s) => toCanonicalIastFromGujarati(s)),
    latn_iast_to_deva_vedic: payload.vedicLatin.map((s) => toDevanagariFromIast(s, devaOpts)),
    deva_to_gujr: payload.devaDirectSource.map((s) => toCanonicalGujaratiFromDevanagari(s)),
    gujr_to_deva: payload.gujrDirectSource.map((s) => toCanonicalDevanagariFromGujarati(s)),
    deva_to_plain_english_natural: payload.devaSource.map((s) => toPlainEnglishFromDevanagari(s, natOpts)),
    gujr_to_plain_english_natural: payload.gujrSource.map((s) => toPlainEnglishFromGujarati(s, natOpts)),
}));
"""
    proc = subprocess.run(
        ['node', '--input-type=module', '-e', script],
        input=payload_json,
        text=True,
        capture_output=True,
        cwd=ROOT,
        check=True,
    )
    return json.loads(proc.stdout)


def _run_php(payload_json: str) -> dict[str, list[str]]:
    script = r"""
require 'php/autoload.php';
use Lipimala\BrahmicPlainEnglishOptions;
use Lipimala\BrahmicReadableStyle;
use Lipimala\BrahmicVowelLengthPolicy;
use Lipimala\IastToDevanagariDigitPolicy;
use Lipimala\IastToDevanagariOptions;
use Lipimala\IastToDevanagariPunctuationPolicy;
use Lipimala\IastToGujaratiDigitPolicy;
use Lipimala\IastToGujaratiOptions;
use Lipimala\IastToGujaratiPunctuationPolicy;

$payload = json_decode(stream_get_contents(STDIN), true, 512, JSON_THROW_ON_ERROR);
$devaOpts = new IastToDevanagariOptions(
    digitPolicy: IastToDevanagariDigitPolicy::CONVERT_TO_SCRIPT,
    punctuationPolicy: IastToDevanagariPunctuationPolicy::INDIC_DANDA,
);
$gujrOpts = new IastToGujaratiOptions(
    digitPolicy: IastToGujaratiDigitPolicy::CONVERT_TO_SCRIPT,
    punctuationPolicy: IastToGujaratiPunctuationPolicy::INDIC_DANDA,
);
$natOpts = new BrahmicPlainEnglishOptions(
    vowelLength: BrahmicVowelLengthPolicy::SMART,
    readableStyle: BrahmicReadableStyle::NATURAL,
);
echo json_encode([
    'latn_iast_to_deva' => array_map(static fn(string $s): string => Lipimala\toDevanagariFromIast($s, $devaOpts), $payload['latin']),
    'latn_iast_to_gujr' => array_map(static fn(string $s): string => Lipimala\toGujaratiFromIast($s, $gujrOpts), $payload['latin']),
    'latn_iast_to_plain_english' => array_map(static fn(string $s): string => Lipimala\toPlainEnglishFromIast($s), $payload['latin']),
    'deva_to_latn_iast' => array_map(static fn(string $s): string => Lipimala\toCanonicalIastFromDevanagari($s), $payload['devaSource']),
    'gujr_to_latn_iast' => array_map(static fn(string $s): string => Lipimala\toCanonicalIastFromGujarati($s), $payload['gujrSource']),
    'latn_iast_to_deva_vedic' => array_map(static fn(string $s): string => Lipimala\toDevanagariFromIast($s, $devaOpts), $payload['vedicLatin']),
    'deva_to_gujr' => array_map(static fn(string $s): string => Lipimala\toCanonicalGujaratiFromDevanagari($s), $payload['devaDirectSource']),
    'gujr_to_deva' => array_map(static fn(string $s): string => Lipimala\toCanonicalDevanagariFromGujarati($s), $payload['gujrDirectSource']),
    'deva_to_plain_english_natural' => array_map(static fn(string $s): string => Lipimala\toPlainEnglishFromDevanagari($s, $natOpts), $payload['devaSource']),
    'gujr_to_plain_english_natural' => array_map(static fn(string $s): string => Lipimala\toPlainEnglishFromGujarati($s, $natOpts), $payload['gujrSource']),
], JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
"""
    proc = subprocess.run(
        ['php', '-r', script],
        input=payload_json,
        text=True,
        capture_output=True,
        cwd=ROOT,
        check=True,
    )
    return json.loads(proc.stdout)


def _run_dart(payload_json: str) -> dict[str, list[str]]:
    dart_src = """
import 'dart:convert';
import 'dart:io';
import 'package:lipimala/lipimala.dart';

void main() async {
  final raw = await stdin.transform(utf8.decoder).join();
  final payload = jsonDecode(raw) as Map<String, dynamic>;
  List<String> strs(String k) => (payload[k] as List<dynamic>).cast<String>();

  const devaOpts = IastToDevanagariOptions(
    punctuationPolicy: IastToDevanagariPunctuationPolicy.indicDanda,
    digitPolicy: IastToDevanagariDigitPolicy.convertToScript,
  );
  const gujrOpts = IastToGujaratiOptions(
    punctuationPolicy: IastToGujaratiPunctuationPolicy.indicDanda,
    digitPolicy: IastToGujaratiDigitPolicy.convertToScript,
  );
  const natOpts = BrahmicPlainEnglishOptions(
    readableStyle: BrahmicReadableStyle.natural,
    vowelLength: BrahmicVowelLengthPolicy.smart,
  );

  stdout.write(jsonEncode({
    'latn_iast_to_deva': strs('latin').map((s) => s.toDevanagariFromIast(options: devaOpts)).toList(),
    'latn_iast_to_gujr': strs('latin').map((s) => s.toGujaratiFromIast(options: gujrOpts)).toList(),
    'latn_iast_to_plain_english': strs('latin').map((s) => s.toPlainEnglishFromIast()).toList(),
    'deva_to_latn_iast': strs('devaSource').map((s) => s.toCanonicalIastFromDevanagari()).toList(),
    'gujr_to_latn_iast': strs('gujrSource').map((s) => s.toCanonicalIastFromGujarati()).toList(),
    'latn_iast_to_deva_vedic': strs('vedicLatin').map((s) => s.toDevanagariFromIast(options: devaOpts)).toList(),
    'deva_to_gujr': strs('devaDirectSource').map((s) => s.toCanonicalGujaratiFromDevanagari()).toList(),
    'gujr_to_deva': strs('gujrDirectSource').map((s) => s.toCanonicalDevanagariFromGujarati()).toList(),
    'deva_to_plain_english_natural': strs('devaSource').map((s) => s.toPlainEnglishFromDevanagari(options: natOpts)).toList(),
    'gujr_to_plain_english_natural': strs('gujrSource').map((s) => s.toPlainEnglishFromGujarati(options: natOpts)).toList(),
  }));
}
"""
    with tempfile.TemporaryDirectory() as tmpdir:
        runner = Path(tmpdir) / 'parity_probe.dart'
        runner.write_text(dart_src, encoding='utf-8')
        proc = subprocess.run(
            [
                'dart',
                f'--packages={ROOT / "dart/.dart_tool/package_config.json"}',
                str(runner),
            ],
            input=payload_json,
            text=True,
            capture_output=True,
            cwd=ROOT / 'dart',
            check=True,
        )
    return json.loads(proc.stdout)


def build_report() -> dict:
    oracle = json.loads(ORACLE_PATH.read_text(encoding='utf-8'))
    direct = json.loads(DIRECT_ORACLE_PATH.read_text(encoding='utf-8'))

    deva_direct_src = oracle['devaSource']
    deva_direct_exp = direct['devaToGujr']
    gujr_direct_src = oracle['gujrSource']
    gujr_direct_exp = direct['gujrToDeva']
    vedic_latin = [row[0] for row in oracle['vedicRoundTripCases']]
    vedic_exp = [row[1] for row in oracle['vedicRoundTripCases']]

    payload = {
        'latin': oracle['latin'],
        'devaSource': oracle['devaSource'],
        'gujrSource': oracle['gujrSource'],
        'vedicLatin': vedic_latin,
        'devaDirectSource': deva_direct_src,
        'gujrDirectSource': gujr_direct_src,
    }
    payload_json = json.dumps(payload, ensure_ascii=False)

    outputs = {
        'python': _run_python(payload),
        'javascript': _run_node(payload_json),
        'dart': _run_dart(payload_json),
        'php': _run_php(payload_json),
    }

    directions_spec = [
        {
            'id': 'latn_iast_to_deva',
            'direction': 'latn_to_deva',
            'dataset': 'javascript/tests/oracle-data.json',
            'datasetSha256': _sha256(ORACLE_PATH),
            'schemesAndOptions': 'extendedIndic; punctuation=INDIC_DANDA; digits=CONVERT_TO_SCRIPT',
            'inputs': oracle['latin'],
            'oracleExpected': oracle['expectedDeva'],
            'lossDirection': 'latn_to_deva',
            'lossProfile': 'extendedIndic',
            'pragmaticFallbacks': [
                'Non-script Latin punctuation/digits governed by explicit policies',
                'Case and Latin diacritic aliases are not visibly preserved without LIT1 metadata',
            ],
        },
        {
            'id': 'latn_iast_to_gujr',
            'direction': 'latn_to_gujr',
            'dataset': 'javascript/tests/oracle-data.json',
            'datasetSha256': _sha256(ORACLE_PATH),
            'schemesAndOptions': 'extendedIndic; punctuation=INDIC_DANDA; digits=CONVERT_TO_SCRIPT',
            'inputs': oracle['latin'],
            'oracleExpected': oracle['expectedGujr'],
            'lossDirection': 'latn_to_gujr',
            'lossProfile': 'extendedIndic',
            'pragmaticFallbacks': [
                'Devanagari-only extensions map to closest Gujarati base/nukta forms where distinct glyphs do not exist',
                'Case and alias choices require LIT1 source metadata for exact recovery',
            ],
        },
        {
            'id': 'latn_iast_to_plain_english',
            'direction': 'latn_to_plain_english',
            'dataset': 'javascript/tests/oracle-data.json',
            'datasetSha256': _sha256(ORACLE_PATH),
            'schemesAndOptions': 'extendedIndic plain English defaults',
            'inputs': oracle['latin'],
            'oracleExpected': oracle['expectedPlain'],
            'lossDirection': 'latn_to_plain_english',
            'lossProfile': 'plainEnglish',
            'pragmaticFallbacks': [
                'Intentionally lossy readable English: merges retroflex/dental and palatal/retroflex sibilant contrasts',
            ],
        },
        {
            'id': 'deva_to_latn_iast',
            'direction': 'deva_to_latn',
            'dataset': 'javascript/tests/oracle-data.json',
            'datasetSha256': _sha256(ORACLE_PATH),
            'schemesAndOptions': 'canonical IAST; NFD input -> NFC output',
            'inputs': oracle['devaSource'],
            'oracleExpected': oracle['expectedDevaReverse'],
            'lossDirection': 'brahmic_to_latin',
            'lossProfile': 'extendedIndic',
            'pragmaticFallbacks': [
                'Repertoire-level overlaps (e.g., ऀ/ँ, ꣽ/ॐ, ॓/॒, ॔/॑, ॎ/े, ऋ/ड़्) share canonical IAST tokens unless LIT1 metadata is embedded',
            ],
        },
        {
            'id': 'gujr_to_latn_iast',
            'direction': 'gujr_to_latn',
            'dataset': 'javascript/tests/oracle-data.json',
            'datasetSha256': _sha256(ORACLE_PATH),
            'schemesAndOptions': 'canonical IAST; NFD input -> NFC output',
            'inputs': oracle['gujrSource'],
            'oracleExpected': oracle['expectedGujrReverse'],
            'lossDirection': 'brahmic_to_latin',
            'lossProfile': 'extendedIndic',
            'pragmaticFallbacks': [
                'Gujarati Candra ઍ/ઑ align with ê/ô; Khoja U+0AFA..0AFF signs follow L2/15-103 conventions',
            ],
        },
        {
            'id': 'latn_iast_to_deva_vedic',
            'direction': 'latn_to_deva',
            'dataset': 'javascript/tests/oracle-data.json (vedicRoundTripCases)',
            'datasetSha256': _sha256(ORACLE_PATH),
            'schemesAndOptions': 'extendedIndic; Vedic accent marks preserved; INDIC_DANDA; CONVERT_TO_SCRIPT',
            'inputs': vedic_latin,
            'oracleExpected': vedic_exp,
            'lossDirection': 'latn_to_deva',
            'lossProfile': 'extendedIndic',
            'pragmaticFallbacks': [
                'Vedic svara marks reattach from Latin vowel to Brahmic akṣara cluster',
            ],
        },
        {
            'id': 'deva_to_gujr',
            'direction': 'deva_to_gujr',
            'dataset': 'php/tests/direct-oracle.json',
            'datasetSha256': _sha256(DIRECT_ORACLE_PATH),
            'schemesAndOptions': 'canonical direct Devanagari -> Gujarati',
            'inputs': deva_direct_src,
            'oracleExpected': deva_direct_exp,
            'lossDirection': 'deva_to_gujr',
            'lossProfile': 'extendedIndic',
            'pragmaticFallbacks': [
                'Devanagari-specific code points without 1:1 Gujarati counterparts (e.g., ॽ -> ઽ, ॸ -> ડ, ॎ sequences, ऄ -> અ, ꣾ -> ઐ) use declared pragmatic fallbacks unless ISC:D metadata is embedded',
            ],
        },
        {
            'id': 'gujr_to_deva',
            'direction': 'gujr_to_deva',
            'dataset': 'php/tests/direct-oracle.json',
            'datasetSha256': _sha256(DIRECT_ORACLE_PATH),
            'schemesAndOptions': 'canonical direct Gujarati -> Devanagari',
            'inputs': gujr_direct_src,
            'oracleExpected': gujr_direct_exp,
            'lossDirection': 'gujr_to_deva',
            'lossProfile': 'extendedIndic',
            'pragmaticFallbacks': [
                'Gujarati Candra ઍ/ઑ map to Devanagari ऍ/ऑ; Khoja signs without Devanagari equivalents are preserved or mapped via sukun -> virama unless ISC:G metadata is embedded',
            ],
        },
        {
            'id': 'deva_to_plain_english_natural',
            'direction': 'deva_to_plain_english',
            'dataset': 'javascript/tests/oracle-data.json (devaSource)',
            'datasetSha256': _sha256(ORACLE_PATH),
            'schemesAndOptions': 'BrahmicLanguage.AUTO, readableStyle=NATURAL, vowelLength=SMART',
            'inputs': oracle['devaSource'],
            'oracleExpected': None,
            'lossDirection': 'brahmic_to_latin',
            'lossProfile': 'plainEnglish',
            'pragmaticFallbacks': [
                'Intentionally lossy readable transcription with modern Hindi schwa deletion and smart vowel length folding',
            ],
        },
        {
            'id': 'gujr_to_plain_english_natural',
            'direction': 'gujr_to_plain_english',
            'dataset': 'javascript/tests/oracle-data.json (gujrSource)',
            'datasetSha256': _sha256(ORACLE_PATH),
            'schemesAndOptions': 'BrahmicLanguage.AUTO, readableStyle=NATURAL, vowelLength=SMART',
            'inputs': oracle['gujrSource'],
            'oracleExpected': None,
            'lossDirection': 'brahmic_to_latin',
            'lossProfile': 'plainEnglish',
            'pragmaticFallbacks': [
                'Intentionally lossy readable transcription with Gujarati schwa deletion and smart vowel length folding',
            ],
        },
    ]

    entries = []
    for spec in directions_spec:
        cid = spec['id']
        inputs = spec['inputs']
        n = len(inputs)
        py_out = outputs['python'][cid]
        js_out = outputs['javascript'][cid]
        dart_out = outputs['dart'][cid]
        php_out = outputs['php'][cid]

        unanimous = 0
        disagreements = []
        for idx in range(n):
            vals = {
                'python': py_out[idx],
                'javascript': js_out[idx],
                'dart': dart_out[idx],
                'php': php_out[idx],
            }
            if len(set(vals.values())) == 1:
                unanimous += 1
            elif len(disagreements) < 10:
                disagreements.append({'index': idx, 'input': inputs[idx], 'outputs': vals})

        oracle_exp = spec['oracleExpected']
        if oracle_exp is not None:
            per_port_oracle = {}
            for port_name, port_out in (
                ('python', py_out),
                ('javascript', js_out),
                ('dart', dart_out),
                ('php', php_out),
            ):
                matches = sum(1 for a, b in zip(port_out, oracle_exp, strict=True) if a == b)
                per_port_oracle[port_name] = {
                    'kind': 'observed',
                    'value': matches / n if n else None,
                    'numerator': matches,
                    'denominator': n,
                    'unit': 'case',
                }
        else:
            per_port_oracle = None

        all_injective = True
        requires_envelope = False
        collapsed_seen: list[str] = []
        for src_item, rnd_item in zip(inputs, py_out, strict=True):
            loss_info = inspect_conversion_loss(
                src_item,
                rnd_item,
                profile=spec['lossProfile'],
                direction=spec['lossDirection'],
            )
            if not loss_info['renderingIsInjective']:
                all_injective = False
            if loss_info['requiresEnvelopeForExactRecovery']:
                requires_envelope = True
            for tag in loss_info['collapsedDistinctions']:
                if tag not in collapsed_seen:
                    collapsed_seen.append(tag)

        entries.append(
            {
                'id': cid,
                'direction': spec['direction'],
                'sourceDataset': {
                    'path': spec['dataset'],
                    'sha256': spec['datasetSha256'],
                    'license': 'MIT (repository-owned verification oracle)',
                    'isIndependentExternalGroundTruth': False,
                },
                'applicableSchemesAndOptions': spec['schemesAndOptions'],
                'denominator': n,
                'fourPortAgreement': {
                    'kind': 'observed',
                    'value': unanimous / n if n else None,
                    'numerator': unanimous,
                    'denominator': n,
                    'unit': 'case',
                },
                'perPortOracleAgreement': per_port_oracle,
                'disagreementCount': n - unanimous,
                'disagreementExamples': disagreements,
                'declaredConversionLoss': {
                    'renderingIsInjectiveAcrossCorpus': all_injective,
                    'requiresEnvelopeForExactRecovery': requires_envelope,
                    'collapsedDistinctions': collapsed_seen,
                    'pragmaticFallbacks': spec['pragmaticFallbacks'],
                },
                'independentHeldOutGroundTruthAccuracy': unavailable(
                    'No independently annotated external held-out ground-truth corpus is bundled in this repository'
                ),
            }
        )

    return {
        'reportFormatVersion': '1.0',
        'unicodeVersion': '18.0.0',
        'portsEvaluated': ['python', 'javascript', 'dart', 'php'],
        'methodologyNote': (
            'Cross-port agreement measures whether Python, JavaScript, Dart, and PHP emit identical '
            'strings on versioned repository verification datasets. It is NOT proof of linguistic '
            'correctness on independent held-out text; external ground-truth accuracy is reported '
            'explicitly as unavailable until a separately licensed, independently annotated evaluation '
            'corpus is provided.'
        ),
        'directions': entries,
    }


def render_markdown(report: dict) -> str:
    headers = [
        'Direction ID',
        'Dataset',
        'Options / Profile',
        'Denominator',
        '4-Port Agreement',
        'Oracle Parity (Py / JS / Dart / PHP)',
        'Lossless Without Metadata',
        'External Ground-Truth Accuracy',
    ]
    align_right = {3, 4}
    rows = []
    for d in report['directions']:
        agr = d['fourPortAgreement']
        agr_str = f"{agr['numerator']}/{agr['denominator']} ({agr['value'] * 100:.1f}%)"
        if d['perPortOracleAgreement'] is None:
            ora_str = 'N/A (parity-only)'
        else:
            counts = [
                f"{d['perPortOracleAgreement'][p]['numerator']}/{d['denominator']}"
                for p in ('python', 'javascript', 'dart', 'php')
            ]
            ora_str = ' / '.join(counts)
        lossless = 'Yes' if d['declaredConversionLoss']['renderingIsInjectiveAcrossCorpus'] else 'No'
        gt = d['independentHeldOutGroundTruthAccuracy']['kind']
        rows.append(
            [
                f"`{d['id']}`",
                f"`{d['sourceDataset']['path']}`",
                d['applicableSchemesAndOptions'],
                str(d['denominator']),
                agr_str,
                ora_str,
                lossless,
                f'`{gt}`',
            ]
        )

    widths = [max(len(headers[c]), *(len(r[c]) for r in rows)) for c in range(len(headers))]

    def _fmt_row(cells: list[str]) -> str:
        padded = [
            cells[c].rjust(widths[c]) if c in align_right else cells[c].ljust(widths[c])
            for c in range(len(cells))
        ]
        return '| ' + ' | '.join(padded) + ' |'

    sep = (
        '| '
        + ' | '.join(
            ('-' * (widths[c] - 1)) + ':' if c in align_right else '-' * widths[c]
            for c in range(len(headers))
        )
        + ' |'
    )

    lines = [
        '# Cross-Port Conversion Parity and Declared-Loss Report',
        '',
        'Reproducible per-direction and per-port verification summary generated across Python, JavaScript, Dart, and PHP.',
        '',
        '> **Methodological boundary:** Cross-port agreement measures implementation parity across the four runtimes on repository-owned MIT verification datasets. It does **not** establish independent linguistic ground-truth accuracy, which is explicitly reported as `unavailable` until an independently annotated, separately licensed held-out evaluation corpus is supplied.',
        '',
        '## Summary by Conversion Direction',
        '',
        '| ' + ' | '.join(headers[c].ljust(widths[c]) for c in range(len(headers))) + ' |',
        sep,
        *(_fmt_row(r) for r in rows),
    ]

    lines.extend(
        [
            '',
            '## Declared Conversion Loss, Differing Conventions, and Pragmatic Fallbacks',
            '',
        ]
    )
    for d in report['directions']:
        loss = d['declaredConversionLoss']
        lines.append(f"### `{d['id']}`")
        lines.append('')
        lines.append(f"- **Dataset provenance & license:** `{d['sourceDataset']['path']}` (`sha256:{d['sourceDataset']['sha256'][:16]}...`), {d['sourceDataset']['license']}.")
        lines.append(f"- **Disagreements across 4 ports:** {d['disagreementCount']}/{d['denominator']}.")
        if loss['collapsedDistinctions']:
            lines.append(
                f"- **Collapsed distinctions without metadata:** {', '.join(loss['collapsedDistinctions'])}."
            )
        else:
            lines.append('- **Collapsed distinctions without metadata:** None on standard canonical sample; see pragmatic fallback notes for rare repertoire overlaps.')
        for fb in loss['pragmaticFallbacks']:
            lines.append(f'- **Pragmatic fallback / convention:** {fb}.')
        lines.append(
            f"- **Independent held-out ground-truth accuracy:** `{d['independentHeldOutGroundTruthAccuracy']['kind']}` — {d['independentHeldOutGroundTruthAccuracy']['reason']}."
        )
        lines.append('')

    return '\n'.join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--check',
        action='store_true',
        help='Verify existing JSON and Markdown reports match freshly generated output.',
    )
    args = parser.parse_args()

    report = build_report()
    json_text = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    md_text = render_markdown(report)

    if args.check:
        if not JSON_REPORT_PATH.exists() or JSON_REPORT_PATH.read_text(encoding='utf-8') != json_text:
            print(f'Report mismatch: {JSON_REPORT_PATH}', file=sys.stderr)
            return 1
        if not MD_REPORT_PATH.exists() or MD_REPORT_PATH.read_text(encoding='utf-8') != md_text:
            print(f'Report mismatch: {MD_REPORT_PATH}', file=sys.stderr)
            return 1
        print('Parity and accuracy reports match freshly generated output.')
        return 0

    JSON_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_REPORT_PATH.write_text(json_text, encoding='utf-8')
    MD_REPORT_PATH.write_text(md_text, encoding='utf-8')
    print(f'Wrote {JSON_REPORT_PATH} and {MD_REPORT_PATH}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
