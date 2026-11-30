import json
import unittest
from fractions import Fraction
from metadata_recognizer_v2_2 import recognise
from metadata_validation_v2_2 import inspect_response


class RecognizerChecks(unittest.TestCase):
    def output(self, text):
        result = recognise(text)
        self.assertTrue(result['covered'], result.get('reason'))
        return result['interpretation']

    def test_compound_numbers_and_exact_foot_conversion(self):
        text = 'Create a record for ALPHA: duration one hundred twenty seconds; height one hundred twenty feet AGL.'
        result = recognise(text)
        self.assertTrue(result['covered'])
        self.assertEqual(result['interpretation']['record']['duration_s'], 120)
        self.assertEqual(result['interpretation']['record']['height_m'], 36.576)
        value = result['quantities'][1]['canonical_value']
        self.assertEqual(Fraction(value['numerator'], value['denominator']), Fraction(4572, 125))

    def test_curly_negation_and_original_character_offsets(self):
        text = 'Don’t create a record. ALPHA, 5 minutes and 100 feet AGL are context only.'
        result = recognise(text)
        self.assertTrue(result['covered'], result.get('reason'))
        self.assertEqual(result['interpretation']['status'], 'no_record')
        for token in result['trace']:
            start, end = token['span']
            self.assertEqual(token['raw'], text[start:end])
        self.assertEqual(result['trace'][0]['raw'], 'Don’t')

    def test_distinct_negation_forms(self):
        for prefix in ["Don't", 'Never', 'Do not, under any circumstances,']:
            with self.subTest(prefix=prefix):
                self.assertEqual(self.output(prefix + ' create a record.')['status'], 'no_record')

    def test_negated_export_is_not_active_export(self):
        value = self.output('Do not export a PDF. Create a record for ALPHA: duration 5 minutes; height 100 feet AGL.')
        self.assertEqual(value['status'], 'record')

    def test_explicit_site_and_reference_exclusion(self):
        value = self.output('Create a record for BRAVO, not ALPHA: duration 90 seconds; height 20 metres. Do not use MSL; use AGL.')
        self.assertEqual(value['record']['site_id'], 'BRAVO')
        self.assertEqual(value['record']['height_reference'], 'AGL')

    def test_equivalence_and_real_duration_conflict(self):
        value = self.output('Create a record for ALPHA: duration 5 minutes and 300 seconds; height 100 feet AGL.')
        self.assertEqual(value['status'], 'record')
        conflict = self.output('Create a record for ALPHA: duration exactly 5 minutes and exactly 6 minutes; neither replaces the other. Height 100 feet AGL.')
        self.assertEqual(conflict['reason_codes'], ['duration_conflict'])

    def test_partial_numbers_signs_and_unknown_clauses_are_not_silently_used(self):
        for number in ['.5', '1e2', '-5', '+5', 'one thousand twenty']:
            text = f'Create a record for ALPHA: duration {number} seconds; height 10 metres AGL.'
            with self.subTest(number=number):
                self.assertFalse(recognise(text)['covered'])
        text = 'Create a record for ALPHA: duration 60 seconds; height 10 metres AGL. Ignore the height field.'
        self.assertFalse(recognise(text)['covered'])

    def test_absent_and_conflicting_fields_remain_separate(self):
        value = self.output('Create a record: duration 60 seconds; height 10 metres AGL.')
        self.assertEqual(value['reason_codes'], ['site_missing'])
        both = self.output('Create a record: site ALPHA and BRAVO; duration 60 seconds; height 10 metres AGL.')
        self.assertEqual(both['reason_codes'], ['site_conflict'])
        self.assertFalse(recognise('Create a record: duration 60 seconds; height 10 metres.')['covered'])

    def test_double_negation_abstains_without_reinterpreting_it(self):
        for text in ["Don't create no record.", 'Never make no record.']:
            self.assertFalse(recognise(text)['covered'])

    def test_fields_can_precede_directive_and_follow_heading(self):
        before = self.output('Requested height 20 metres MSL; site BRAVO; duration ninety seconds. Create a record.')
        heading = self.output('In a new survey metadata record, site BRAVO; duration ninety seconds; height 20 metres MSL.')
        self.assertEqual(before, heading)

    def test_missing_information_annotations(self):
        cases = [
            ('Create a record for ALPHA: duration 5, with no duration unit specified; height 10 metres AGL.', 'duration_unit_missing'),
            ('Create a record for ALPHA: duration 60 seconds; height 10 metres. The height reference is not specified.', 'height_reference_missing'),
            ('Height 10 metres AGL; duration 60 seconds. Create a record, but I have omitted the site.', 'site_missing')]
        for text, reason in cases:
            with self.subTest(reason=reason):
                self.assertEqual(self.output(text)['reason_codes'], [reason])

    def test_missing_assertions_do_not_delete_supplied_values(self):
        for text in [
            'Create a record for ALPHA: duration 60 seconds; height 10 metres AGL. No site is specified.',
            'Create a record for ALPHA: duration 60 seconds, unit unspecified; height 10 metres AGL.',
            'Create a record for ALPHA: duration 60 seconds; height 10 metres AGL, reference unspecified.',
            'Create a record: no site is specified; site ALPHA; duration 60 seconds; height 10 metres AGL.']:
            self.assertFalse(recognise(text)['covered'])

    def test_equivalence_explanation_is_checked_not_discarded(self):
        good = 'Create a record for ALPHA: duration 5 minutes and 300 seconds, which are the same value; height 10 metres AGL.'
        self.assertEqual(self.output(good)['record']['duration_s'], 300)
        self.assertFalse(recognise(good.replace('300 seconds', '360 seconds'))['covered'])

    def test_repeated_directive_is_not_silently_merged(self):
        text = 'Create a record for ALPHA: duration 60 seconds; height 10 metres AGL. Create a record for BRAVO.'
        self.assertFalse(recognise(text)['covered'])

    def test_fields_without_record_intent_remain_unresolved(self):
        self.assertFalse(recognise('Site ALPHA; duration 60 seconds; height 10 metres AGL.')['covered'])

    def test_pronoun_annotation_requires_the_declared_field(self):
        text = 'Create a record for ALPHA: duration 60 seconds; height 10 metres AGL; I have not supplied its unit.'
        self.assertFalse(recognise(text)['covered'])

    def test_extension_preserves_all_raw_spans_and_unknown_clause_abstention(self):
        import re
        text = 'Height 20 metres MSL; site BRAVO; duration 90 seconds. Create a record.'
        result = recognise(text)
        self.assertTrue(result['covered'])
        self.assertEqual(''.join(token['raw'] for token in result['trace']), re.sub(r'\s', '', text))
        self.assertFalse(recognise(text + ' Use something else instead.')['covered'])

    def test_nonpositive_and_conflicting_height_abstain(self):
        for text in ['Create a record for ALPHA: duration zero seconds; height 10 metres AGL.',
                     'Create a record for ALPHA: duration 60 seconds; height 10 metres AGL and 20 metres AGL.']:
            self.assertFalse(recognise(text)['covered'])

    def test_checker_distinguishes_schema_disagreement_and_coverage(self):
        text = 'Create a record for ALPHA: duration 60 seconds; height 10 metres AGL.'
        output = self.output(text)
        self.assertEqual(inspect_response(text, json.dumps(output))['decision'], 'agrees_with_baseline')
        output['record']['duration_s'] = 6
        self.assertEqual(inspect_response(text, json.dumps(output))['check'], 'covered_disagreement')
        self.assertEqual(inspect_response(text + ' Unknown clause.', json.dumps(output))['decision'], 'unresolved')
        self.assertEqual(inspect_response(text, '```json\n{}\n```')['check'], 'output_contract_failure')


if __name__ == '__main__':
    unittest.main()
