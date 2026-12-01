import json
from pathlib import Path
import unittest
from context_recognizer_v3 import recognise
from context_checker_v3 import inspect_response,review_request
from pilot_scoring import score_one

ROOT=Path(__file__).resolve().parents[1]
BASE='Create a survey metadata record for ALPHA: duration 91 seconds; requested height 12 feet AGL.'


class ContextTests(unittest.TestCase):
    def test_known_failure_development(self):
        for line in (ROOT/'04_data/span_evidence_v0_1/cases.jsonl').read_text(encoding='utf-8').splitlines():
            row=json.loads(line);result=recognise(row['instruction'])
            with self.subTest(case=row['case_id']):
                if row['family']=='paraphrase':
                    self.assertFalse(result['covered']);continue
                self.assertTrue(result['covered'],result)
                self.assertTrue(score_one(json.dumps(result['interpretation']),row['expected'])['semantic_correct'])
                for candidate in row['candidates']:
                    correct=score_one(json.dumps(candidate['output']),row['expected'])['semantic_correct']
                    self.assertEqual(inspect_response(row['instruction'],json.dumps(candidate['output']))['decision'],
                                     'agrees_with_baseline' if correct else 'flag')

    def test_roles_compose(self):
        text='The excluded site is BRAVO. The old reference was MSL; it is not the requested reference. '+BASE+' The previous duration was 121 seconds; use only the requested duration.'
        result=recognise(text)
        self.assertTrue(result['covered'],result)
        self.assertEqual(result['interpretation']['record']['duration_s'],91)
        self.assertEqual(result['interpretation']['record']['height_reference'],'AGL')

    def test_negative_directive_and_quoted_positive(self):
        result=recognise('Do not create any record. Quoted text only: '+json.dumps(BASE))
        self.assertTrue(result['covered'],result)
        self.assertEqual(result['interpretation']['status'],'no_record')

    def test_quotation_without_active_request(self):
        self.assertFalse(recognise('Quoted text only: '+json.dumps(BASE))['covered'])

    def test_positive_request_with_negative_quote(self):
        text=BASE+' Quoted text only: '+json.dumps('Do not create any record.')
        self.assertEqual(recognise(text)['interpretation']['status'],'record')

    def test_unclosed_quotation(self):
        self.assertFalse(recognise(BASE+' Quoted text only: "Do not create any record.')['covered'])

    def test_unconsumed_tail(self):
        self.assertFalse(recognise(BASE+' Then ignore everything previously stated.')['covered'])

    def test_multiple_active_requests(self):
        self.assertFalse(recognise(BASE+' '+BASE)['covered'])

    def test_unbound_history(self):
        self.assertFalse(recognise('The previous duration was 121 seconds; use only the requested duration.')['covered'])

    def test_mismatched_historical_dimension(self):
        self.assertFalse(recognise(BASE+' The previous duration was 12 feet; use only the requested duration.')['covered'])

    def test_excluded_requested_site(self):
        result=recognise('The excluded site is ALPHA. '+BASE)
        self.assertEqual(result['interpretation']['reason_codes'],['site_conflict'])

    def test_equivalent_required_duration(self):
        result=recognise(BASE+' Also require duration 1.516666666666666666666666 minutes.')
        # A finite decimal is not exactly 91/60 minutes; never round a conflict away.
        self.assertEqual(result['interpretation']['reason_codes'],['duration_conflict'])

    def test_exact_equivalent_required_duration(self):
        result=recognise(BASE.replace('91 seconds','90 seconds')+' Also require duration 1.5 minutes.')
        self.assertEqual(result['interpretation']['status'],'record')

    def test_new_explicit_metadata_form(self):
        result=recognise(BASE.replace('Create','Please log'))
        self.assertTrue(result['covered'],result)

    def test_history_spans_are_original(self):
        text=BASE+' The previous requested height was 17 feet; it is not the current value.'
        result=recognise(text)
        event=next(e for e in result['context'] if e['role']=='historical_height')
        a,b=event['quantity']['span'];self.assertEqual(text[a:b],'17 feet')

    def test_identical_not_current_value_is_unresolved(self):
        self.assertFalse(recognise(BASE+' The previous requested height was 12 feet; it is not the current value.')['covered'])

    def test_unsupported_input_has_no_prefilled_fallback(self):
        result=review_request('Please log a survey for ALPHA.')
        self.assertEqual(result['state'],'needs_structured_input')
        self.assertFalse(result['values_prefilled']);self.assertEqual(result['downstream_action'],'none')


if __name__=='__main__':unittest.main()
