import json
import unittest
from metadata_validation import inspect_response

INSTRUCTION = 'Create a survey metadata record for ALPHA: duration 5 minutes; requested height 100 feet above ground level.'
RECORD = {'status': 'record', 'record': {'site_id': 'ALPHA', 'duration_s': 300,
          'height_m': 30.48, 'height_reference': 'AGL'}, 'reason_codes': []}


class MetadataValidationChecks(unittest.TestCase):
    def test_agreement_is_explicitly_baseline_only(self):
        result = inspect_response(INSTRUCTION, json.dumps(RECORD))
        self.assertEqual(result['decision'], 'agrees_with_baseline')
        self.assertIn('not independent truth', result['limit'])

    def test_wrong_conversion_and_reference_are_flagged(self):
        wrong = json.loads(json.dumps(RECORD))
        wrong['record'].update(height_m=100, height_reference='MSL')
        result = inspect_response(INSTRUCTION, json.dumps(wrong))
        self.assertEqual(set(result['differences']), {'record.height_m', 'record.height_reference'})
        self.assertEqual(result['decision'], 'flag')

    def test_invented_missing_reference_is_flagged(self):
        instruction = 'Create a record for ALPHA: duration 300 seconds; height 30.48 metres.'
        result = inspect_response(instruction, json.dumps(RECORD))
        self.assertEqual(result['decision'], 'flag')
        self.assertEqual(result['baseline_output']['reason_codes'], ['height_reference_missing'])

    def test_no_repair_of_fences(self):
        raw = '```json\n' + json.dumps(RECORD) + '\n```'
        self.assertEqual(inspect_response(INSTRUCTION, raw)['check'], 'output_contract_failure')
        self.assertTrue(raw.startswith('```'))

    def test_unsupported_interpretation_remains_unresolved(self):
        instruction = 'Create a record for ALPHA: duration a while; height 30.48 metres AGL.'
        self.assertEqual(inspect_response(instruction, json.dumps(RECORD))['decision'], 'unresolved')

    def test_explicit_noncreation_can_agree(self):
        response = {'status': 'no_record', 'record': None, 'reason_codes': ['explicit_no_record']}
        self.assertEqual(inspect_response('Do not create a record.', json.dumps(response))['decision'], 'agrees_with_baseline')

    def test_unhashable_field_is_flagged_without_crashing(self):
        wrong = json.loads(json.dumps(RECORD))
        wrong['record']['site_id'] = ['ALPHA']
        self.assertEqual(inspect_response(INSTRUCTION, json.dumps(wrong))['decision'], 'flag')


if __name__ == '__main__':
    unittest.main()
