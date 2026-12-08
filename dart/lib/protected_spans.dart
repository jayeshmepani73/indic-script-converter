import 'brahmic_to_latn_iast.dart';
import 'deva_gujr_converter.dart';
import 'indic_inspection.dart';
import 'latn_iast_to_deva.dart';
import 'latn_iast_to_gujr.dart';
import 'text_inspection.dart';

final Map<String, String Function(String)> _conversionTargets = {
  'deva_to_latn_iast': (s) => s.toCanonicalIastFromDevanagari(),
  'gujr_to_latn_iast': (s) => s.toCanonicalIastFromGujarati(),
  'deva_to_gujr': (s) => s.toCanonicalGujaratiFromDevanagari(),
  'gujr_to_deva': (s) => s.toCanonicalDevanagariFromGujarati(),
  'latn_iast_to_deva': (s) => s.toDevanagariFromIast(),
  'latn_iast_to_gujr': (s) => s.toGujaratiFromIast(),
  'deva_to_plain_english': (s) => s.toPlainEnglishFromDevanagari(),
  'gujr_to_plain_english': (s) => s.toPlainEnglishFromGujarati(),
};

/// Converts non-protected spans while preserving protected spans verbatim with scalar alignment.
Map<String, Object?> convertWithProtectedSpans(
  String text,
  String target, {
  List<List<int>>? protectedRanges,
  String openDelimiter = '[[',
  String closeDelimiter = ']]',
  String escape = r'\',
}) {
  final converter = _conversionTargets[target];
  if (converter == null) {
    throw ArgumentError('Unsupported conversion target: $target');
  }
  final srcRes = inspectUnicodeScalars(text);
  final scalars = srcRes['scalars'] as List<int>?;
  if (scalars == null) {
    return {
      'original': text,
      'rendered': null,
      'target': target,
      'status': 'unavailable',
      'reason': 'Invalid Unicode scalar input',
      'issueOffset': null,
      'sourceScalarCount': null,
      'renderedScalarCount': null,
      'spans': null,
      'scalarPartition': null,
    };
  }
  final n = scalars.length;
  var rawSegments = <Map<String, Object?>>[];
  if (protectedRanges != null) {
    var prevEnd = 0;
    for (final item in protectedRanges) {
      if (item.length != 2) {
        throw ArgumentError('Each protected range must be a [start, end] pair');
      }
      final start = item[0];
      final end = item[1];
      if (start < prevEnd || end < start || end > n) {
        throw RangeError(
            'Protected ranges must be sorted, non-overlapping scalar intervals');
      }
      if (start > prevEnd) {
        rawSegments.add({
          'kind': 'convertible',
          'text': String.fromCharCodes(scalars.sublist(prevEnd, start)),
          'originalStart': prevEnd,
          'originalEnd': start,
        });
      }
      if (end > start) {
        rawSegments.add({
          'kind': 'protected',
          'text': String.fromCharCodes(scalars.sublist(start, end)),
          'originalStart': start,
          'originalEnd': end,
        });
      }
      prevEnd = end;
    }
    if (prevEnd < n) {
      rawSegments.add({
        'kind': 'convertible',
        'text': String.fromCharCodes(scalars.sublist(prevEnd, n)),
        'originalStart': prevEnd,
        'originalEnd': n,
      });
    }
  } else {
    final parsed = parseProtectedSpans(
      text,
      openDelimiter: openDelimiter,
      closeDelimiter: closeDelimiter,
      escape: escape,
    );
    if (parsed['status'] != 'observed') {
      return {
        'original': text,
        'rendered': null,
        'target': target,
        'status': 'unavailable',
        'reason': parsed['reason'],
        'issueOffset': parsed['issueOffset'],
        'sourceScalarCount': n,
        'renderedScalarCount': null,
        'spans': null,
        'scalarPartition': null,
      };
    }
    rawSegments = parsed['spans']! as List<Map<String, Object?>>;
  }

  final renderedParts = StringBuffer();
  final spans = <Map<String, Object?>>[];
  final partition = <List<int>>[];
  var outCursor = 0;
  for (final seg in rawSegments) {
    final segText = seg['text']! as String;
    final kind = seg['kind']! as String;
    final origStart = seg['originalStart']! as int;
    final origEnd = seg['originalEnd']! as int;
    final outText = kind == 'protected' ? segText : converter(segText);
    final outLen = outText.runes.length;
    spans.add({
      'kind': kind,
      'sourceText': segText,
      'renderedText': outText,
      'originalStart': origStart,
      'originalEnd': origEnd,
      'renderedStart': outCursor,
      'renderedEnd': outCursor + outLen,
    });
    if (origEnd > origStart || outLen > 0) {
      partition.add([origStart, origEnd, outCursor, outCursor + outLen]);
    }
    renderedParts.write(outText);
    outCursor += outLen;
  }
  return {
    'original': text,
    'rendered': renderedParts.toString(),
    'target': target,
    'status': 'observed',
    'reason': null,
    'issueOffset': null,
    'sourceScalarCount': n,
    'renderedScalarCount': outCursor,
    'spans': spans,
    'scalarPartition': partition,
  };
}
