"""Tests for the reproducible four-port parity and accuracy report generator."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

from generate_parity_accuracy_report import (  # noqa: E402
    JSON_REPORT_PATH,
    MD_REPORT_PATH,
    build_report,
    render_markdown,
)


class ParityAccuracyReportTests(unittest.TestCase):
    def test_generated_report_matches_checked_in_artifacts(self) -> None:
        report = build_report()
        self.assertEqual(report['portsEvaluated'], ['python', 'javascript', 'dart', 'php'])
        self.assertGreaterEqual(len(report['directions']), 10)
        for entry in report['directions']:
            self.assertEqual(entry['fourPortAgreement']['kind'], 'observed')
            self.assertEqual(entry['disagreementCount'], 0, entry['id'])
            self.assertEqual(entry['fourPortAgreement']['value'], 1.0, entry['id'])
            self.assertEqual(
                entry['independentHeldOutGroundTruthAccuracy']['kind'],
                'unavailable',
                entry['id'],
            )
            self.assertIsNone(entry['independentHeldOutGroundTruthAccuracy']['value'])
            self.assertFalse(entry['sourceDataset']['isIndependentExternalGroundTruth'])

        self.assertTrue(JSON_REPORT_PATH.exists())
        self.assertTrue(MD_REPORT_PATH.exists())
        self.assertEqual(json.loads(JSON_REPORT_PATH.read_text(encoding='utf-8')), report)
        self.assertEqual(MD_REPORT_PATH.read_text(encoding='utf-8'), render_markdown(report))


if __name__ == '__main__':
    unittest.main()
