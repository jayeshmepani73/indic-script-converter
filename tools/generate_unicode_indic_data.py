#!/usr/bin/env python3
"""Generate Unicode 18.0.0 Indic_Syllabic_Category and Scripts range tables for all 4 ports.

Primary sources (Unicode License V3, see UNICODE-LICENSE.txt):
- https://www.unicode.org/Public/18.0.0/ucd/IndicSyllabicCategory.txt
- https://www.unicode.org/Public/18.0.0/ucd/Scripts.txt
"""

from __future__ import annotations

import json
from pathlib import Path

INDIC_BLOCKS = (
    (0x0900, 0x097F),  # Devanagari
    (0x0A80, 0x0AFF),  # Gujarati
    (0x1CD0, 0x1CFF),  # Vedic Extensions
    (0xA8E0, 0xA8FF),  # Devanagari Extended
    (0x11B00, 0x11B5F),  # Devanagari Extended-A
)
JOIN_CONTROLS = {0x200C: 'Non_Joiner', 0x200D: 'Joiner'}
KEEP_SCRIPTS = {'Devanagari', 'Gujarati', 'Latin', 'Inherited', 'Common'}


def parse_ucd_ranges(path: Path) -> list[tuple[int, int, str]]:
    entries: list[tuple[int, int, str]] = []
    for line in path.read_text(encoding='utf-8').splitlines():
        raw = line.split('#', 1)[0].strip()
        if not raw:
            continue
        rng, val = (part.strip() for part in raw.split(';', 1))
        if '..' in rng:
            lo_s, hi_s = rng.split('..', 1)
            lo, hi = int(lo_s, 16), int(hi_s, 16)
        else:
            lo = hi = int(rng, 16)
        entries.append((lo, hi, val))
    entries.sort()
    return entries


def merge_ranges(ranges: list[tuple[int, int, str]]) -> list[list[object]]:
    merged: list[list[object]] = []
    for lo, hi, val in sorted(ranges):
        if merged and merged[-1][2] == val and merged[-1][1] + 1 == lo:
            merged[-1][1] = hi
        else:
            merged.append([lo, hi, val])
    return merged


def build_payload(isc_path: Path, scripts_path: Path) -> str:
    isc_raw = parse_ucd_ranges(isc_path)
    isc_filtered: list[tuple[int, int, str]] = []
    for lo, hi, val in isc_raw:
        for b_lo, b_hi in INDIC_BLOCKS:
            if hi < b_lo or lo > b_hi:
                continue
            isc_filtered.append((max(lo, b_lo), min(hi, b_hi), val))
    for cp, val in JOIN_CONTROLS.items():
        isc_filtered.append((cp, cp, val))

    scripts_raw = parse_ucd_ranges(scripts_path)
    scripts_filtered = [
        (lo, hi, val) for lo, hi, val in scripts_raw if val in KEEP_SCRIPTS
    ]

    payload = {
        'version': '18.0.0',
        'isc': merge_ranges(isc_filtered),
        'scripts': merge_ranges(scripts_filtered),
    }
    return json.dumps(payload, ensure_ascii=True, separators=(',', ':'))


def chunk_string(text: str, width: int = 96) -> list[str]:
    return [text[i : i + width] for i in range(0, len(text), width)]


def write_ports(root: Path, payload: str) -> None:
    chunks = chunk_string(payload, 96)

    # Python
    py_lines = [
        '"""Unicode 18.0.0 Indic_Syllabic_Category and Scripts properties. See UNICODE-LICENSE.txt."""',
        '',
        'INDIC_DATA = (',
        *[f'    {chunk!r}' for chunk in chunks],
        ')',
        '',
    ]
    (root / 'python/lipimala/_indic_data.py').write_text('\n'.join(py_lines), encoding='utf-8')

    # JavaScript
    js_body = ' +\n'.join(f'    {json.dumps(chunk)}' for chunk in chunks)
    js_text = (
        '// Unicode 18.0.0 Indic_Syllabic_Category and Scripts properties. See UNICODE-LICENSE.txt.\n'
        f'export const INDIC_DATA =\n{js_body};\n'
    )
    (root / 'javascript/src/indic-data.js').write_text(js_text, encoding='utf-8')

    # Dart
    dart_lines = [
        '// Unicode 18.0.0 Indic_Syllabic_Category and Scripts properties. See UNICODE-LICENSE.txt.',
        'const String indicData =',
        *[
            f"    '{chunk.replace(chr(39), chr(92) + chr(39))}'" + (';' if i == len(chunks) - 1 else '')
            for i, chunk in enumerate(chunks)
        ],
        '',
    ]
    (root / 'dart/lib/indic_data.dart').write_text('\n'.join(dart_lines), encoding='utf-8')

    # PHP
    php_body = '\n    . '.join(f"'{chunk}'" for chunk in chunks)
    php_text = (
        "<?php\n\ndeclare(strict_types=1);\n\nnamespace Lipimala;\n\n"
        "// Unicode 18.0.0 Indic_Syllabic_Category and Scripts properties. See UNICODE-LICENSE.txt.\n"
        f"const INDIC_DATA\n    = {php_body};\n"
    )
    (root / 'php/src/IndicData.php').write_text(php_text, encoding='utf-8')


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    isc_path = Path('/tmp/unicode18/IndicSyllabicCategory.txt')
    scripts_path = Path('/tmp/unicode18/Scripts.txt')
    payload = build_payload(isc_path, scripts_path)
    write_ports(root, payload)
    print(f'Generated _indic_data across 4 ports ({len(payload)} bytes JSON payload).')


if __name__ == '__main__':
    main()
