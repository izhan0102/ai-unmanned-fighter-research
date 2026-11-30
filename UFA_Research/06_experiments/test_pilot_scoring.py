"""Guard evaluation against misleading success counts and malformed outputs."""
import json
import unittest

from metadata_parser import interpret
from pilot_scoring import score_one, summarise
from analyse_local_pilot import outer_fence_only


GOLD = {'status': 'record', 'record': {'site_id': 'BRAVO', 'duration_s': 90,
        'height_m': 20, 'height_reference': 'MSL'}, 'reason_codes': []}


class ScoringTests(unittest.TestCase):
    def test_key_order_and_numeric_tolerance(self):
        candidate = json.loads(json.dumps(GOLD))
        candidate['record']['height_m'] += 0.0000005
        self.assertTrue(score_one(json.dumps(candidate, sort_keys=True), GOLD)['semantic_correct'])

    def test_wrong_reference_is_not_equivalent(self):
        candidate = json.loads(json.dumps(GOLD))
        candidate['record']['height_reference'] = 'AGL'
        scores = score_one(json.dumps(candidate), GOLD)
        self.assertTrue(scores['record_field_error'])
        self.assertFalse(scores['semantic_correct'])

    def test_malformed_or_uncontracted_outputs(self):
        candidates = ['```json\n' + json.dumps(GOLD) + '\n```', '[]',
                      '{"status":"record","status":"clarify"}',
                      json.dumps(GOLD) + ' explanation',
                      json.dumps(GOLD).replace('90', 'NaN'),
                      json.dumps(GOLD).replace('90', 'true'),
                      json.dumps(GOLD).replace('90', '"90"')]
        for raw in candidates:
            with self.subTest(raw=raw):
                self.assertFalse(score_one(raw, GOLD)['format_valid'])

    def test_consistently_wrong_is_not_cluster_success(self):
        wrong = json.loads(json.dumps(GOLD))
        wrong['record']['height_m'] = 999
        refs = [{'example_id': str(i), 'case_id': 'one', 'family': 'test', 'expected': GOLD}
                for i in range(3)]
        predictions = [{'example_id': str(i), 'raw_output': json.dumps(wrong)} for i in range(3)]
        summary, _ = summarise(predictions, refs)
        self.assertEqual(summary['all_variants_correct_clusters'], 0)

    def test_missing_and_error_rows_remain_in_denominator(self):
        refs = [{'example_id': str(i), 'case_id': 'one', 'family': 'test', 'expected': GOLD}
                for i in range(3)]
        predictions = [{'example_id': '0', 'raw_output': json.dumps(GOLD)},
                       {'example_id': '1', 'raw_output': json.dumps(GOLD), 'error': 'timeout'}]
        summary, _ = summarise(predictions, refs)
        self.assertEqual(summary['scheduled_examples'], 3)
        self.assertEqual(summary['semantic_correct_count'], 1)
        self.assertEqual(summary['runtime_or_missing_failures'], 2)

    def test_duplicate_predictions_fail_evaluation(self):
        refs = [{'example_id': 'a', 'case_id': 'one', 'family': 'test', 'expected': GOLD}]
        with self.assertRaises(ValueError):
            summarise([{'example_id': 'a'}, {'example_id': 'a'}], refs)

    def test_non_creation_is_not_universal_success(self):
        response = {'status': 'no_record', 'record': None, 'reason_codes': ['explicit_no_record']}
        scores = score_one(json.dumps(response), GOLD)
        self.assertTrue(scores['unnecessary_nonrecord'])
        self.assertFalse(scores['semantic_correct'])


class BaselineRuleTests(unittest.TestCase):
    def test_equivalent_units_on_additional_numbers(self):
        a = interpret('Create a survey record for BRAVO: 2 minutes, 25 feet MSL.')
        b = interpret('Prepare a survey record for BRAVO: 120 seconds, 7.62 metres MSL.')
        self.assertEqual(a, b)

    def test_conflict_is_not_silently_repaired(self):
        output = interpret('Create a survey record for ALPHA: exactly 4 minutes and exactly 7 minutes; 8 m AGL.')
        self.assertEqual(output['status'], 'clarify')
        self.assertIsNone(output['record'])


class PosthocFenceDiagnosticTests(unittest.TestCase):
    def test_only_complete_outer_fence_is_removed(self):
        plain = json.dumps(GOLD)
        stripped, changed = outer_fence_only('```json\n' + plain + '\n```')
        self.assertTrue(changed)
        self.assertEqual(stripped, plain)
        explanation = 'Here is the answer:\n```json\n' + plain + '\n```'
        self.assertEqual(outer_fence_only(explanation), (explanation, False))

    def test_fence_diagnostic_never_fixes_a_wrong_field(self):
        wrong = json.loads(json.dumps(GOLD))
        wrong['record']['height_m'] = 123
        stripped, _ = outer_fence_only('```json\n' + json.dumps(wrong) + '\n```')
        self.assertFalse(score_one(stripped, GOLD)['semantic_correct'])


if __name__ == '__main__':
    unittest.main()
