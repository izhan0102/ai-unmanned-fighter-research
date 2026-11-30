"""Check that integrity validation detects representative research-data defects."""
import copy
import json
from pathlib import Path
import unittest

from validate_development_pilot import DATA, read_rows, validate


class PilotIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.inputs = read_rows('inputs.jsonl')
        self.references = read_rows('references.jsonl')
        self.contrasts = json.loads((DATA / 'contrastive_pairs.json').read_text(encoding='utf-8'))

    def test_current_fixture_integrity(self):
        self.assertEqual(validate(self.inputs, self.references, self.contrasts)['source_cases'], 12)

    def test_reject_duplicate_identifier(self):
        self.inputs[1]['example_id'] = self.inputs[0]['example_id']
        with self.assertRaisesRegex(ValueError, 'Duplicate input IDs'):
            validate(self.inputs, self.references, self.contrasts)

    def test_reject_answer_leakage_into_input(self):
        self.inputs[0]['expected'] = copy.deepcopy(self.references[0]['expected'])
        with self.assertRaisesRegex(ValueError, 'leaked'):
            validate(self.inputs, self.references, self.contrasts)

    def test_reject_wrong_conversion_even_if_group_is_consistent(self):
        for row in self.references:
            if row['case_id'] == 'D001':
                row['expected']['record']['height_m'] = 100
        with self.assertRaisesRegex(ValueError, '100 ft conversion'):
            validate(self.inputs, self.references, self.contrasts)

    def test_reject_collapsed_reference_contrast(self):
        for row in self.references:
            if row['case_id'] == 'D002':
                row['expected']['record']['height_reference'] = 'AGL'
        with self.assertRaisesRegex(ValueError, 'Contrast'):
            validate(self.inputs, self.references, self.contrasts)

    def test_reject_pilot_as_test_split(self):
        self.references[0]['split'] = 'test'
        with self.assertRaisesRegex(ValueError, 'Unexpected split'):
            validate(self.inputs, self.references, self.contrasts)


if __name__ == '__main__':
    unittest.main()
