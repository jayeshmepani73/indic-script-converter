"""Opt-in conversion preserving caller-designated protected spans verbatim."""

from __future__ import annotations

from .brahmic_to_latn_iast import (
    to_canonical_iast_from_devanagari,
    to_canonical_iast_from_gujarati,
    to_plain_english_from_devanagari,
    to_plain_english_from_gujarati,
)
from .deva_gujr_converter import (
    to_canonical_devanagari_from_gujarati,
    to_canonical_gujarati_from_devanagari,
)
from .indic_inspection import parse_protected_spans
from .latn_iast_to_deva import to_devanagari_from_iast
from .latn_iast_to_gujr import to_gujarati_from_iast
from .text_inspection import inspect_unicode_scalars

_CONVERSION_TARGETS = {
    'deva_to_latn_iast': to_canonical_iast_from_devanagari,
    'gujr_to_latn_iast': to_canonical_iast_from_gujarati,
    'deva_to_gujr': to_canonical_gujarati_from_devanagari,
    'gujr_to_deva': to_canonical_devanagari_from_gujarati,
    'latn_iast_to_deva': to_devanagari_from_iast,
    'latn_iast_to_gujr': to_gujarati_from_iast,
    'deva_to_plain_english': to_plain_english_from_devanagari,
    'gujr_to_plain_english': to_plain_english_from_gujarati,
}


def convert_with_protected_spans(
    text: str,
    target: str,
    *,
    protected_ranges: list[list[int]] | None = None,
    open_delimiter: str = '[[',
    close_delimiter: str = ']]',
    escape: str = '\\',
) -> dict:
    """Convert non-protected spans while preserving protected spans verbatim with scalar alignment."""
    if not isinstance(target, str) or target not in _CONVERSION_TARGETS:
        raise ValueError(f'Unsupported conversion target: {target}')
    src_res = inspect_unicode_scalars(text)
    scalars = src_res['scalars']
    if scalars is None:
        return {
            'original': text,
            'rendered': None,
            'target': target,
            'status': 'unavailable',
            'reason': 'Invalid Unicode scalar input',
            'issueOffset': None,
            'sourceScalarCount': None,
            'renderedScalarCount': None,
            'spans': None,
            'scalarPartition': None,
        }
    n = len(scalars)
    raw_segments: list[dict] = []
    if protected_ranges is not None:
        if not isinstance(protected_ranges, list):
            raise TypeError('protected_ranges must be a list of [start, end] pairs or null')
        prev_end = 0
        for item in protected_ranges:
            if not isinstance(item, list) or len(item) != 2:
                raise ValueError('Each protected range must be a [start, end] pair')
            start, end = item
            if (
                type(start) is not int
                or type(end) is not int
                or start < prev_end
                or end < start
                or end > n
            ):
                raise ValueError(
                    'Protected ranges must be sorted, non-overlapping scalar intervals'
                )
            if start > prev_end:
                raw_segments.append(
                    {
                        'kind': 'convertible',
                        'text': ''.join(chr(c) for c in scalars[prev_end:start]),
                        'originalStart': prev_end,
                        'originalEnd': start,
                    }
                )
            if end > start:
                raw_segments.append(
                    {
                        'kind': 'protected',
                        'text': ''.join(chr(c) for c in scalars[start:end]),
                        'originalStart': start,
                        'originalEnd': end,
                    }
                )
            prev_end = end
        if prev_end < n:
            raw_segments.append(
                {
                    'kind': 'convertible',
                    'text': ''.join(chr(c) for c in scalars[prev_end:n]),
                    'originalStart': prev_end,
                    'originalEnd': n,
                }
            )
    else:
        parsed = parse_protected_spans(
            text,
            open_delimiter=open_delimiter,
            close_delimiter=close_delimiter,
            escape=escape,
        )
        if parsed['status'] != 'observed':
            return {
                'original': text,
                'rendered': None,
                'target': target,
                'status': 'unavailable',
                'reason': parsed['reason'],
                'issueOffset': parsed['issueOffset'],
                'sourceScalarCount': n,
                'renderedScalarCount': None,
                'spans': None,
                'scalarPartition': None,
            }
        raw_segments = parsed['spans']

    converter = _CONVERSION_TARGETS[target]
    rendered_parts: list[str] = []
    spans: list[dict] = []
    partition: list[list[int]] = []
    out_cursor = 0
    for seg in raw_segments:
        seg_text = seg['text']
        out_text = seg_text if seg['kind'] == 'protected' else converter(seg_text)
        out_len = len(out_text)
        spans.append(
            {
                'kind': seg['kind'],
                'sourceText': seg_text,
                'renderedText': out_text,
                'originalStart': seg['originalStart'],
                'originalEnd': seg['originalEnd'],
                'renderedStart': out_cursor,
                'renderedEnd': out_cursor + out_len,
            }
        )
        if seg['originalEnd'] > seg['originalStart'] or out_len > 0:
            partition.append(
                [seg['originalStart'], seg['originalEnd'], out_cursor, out_cursor + out_len]
            )
        rendered_parts.append(out_text)
        out_cursor += out_len
    rendered = ''.join(rendered_parts)
    return {
        'original': text,
        'rendered': rendered,
        'target': target,
        'status': 'observed',
        'reason': None,
        'issueOffset': None,
        'sourceScalarCount': n,
        'renderedScalarCount': out_cursor,
        'spans': spans,
        'scalarPartition': partition,
    }


convertWithProtectedSpans = convert_with_protected_spans

__all__ = ['convertWithProtectedSpans', 'convert_with_protected_spans']
