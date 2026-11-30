"""Guard against treating incomplete or altered review forms as completed review."""
import copy
import unittest
from validate_reference_review import validate


class ReviewChecks(unittest.TestCase):
    def setUp(self):
        self.form = [{'review_id': 'R001', 'instruction': 'Example instruction', 'judgement': 'answerable',
                      'expected_json': '{"status":"clarify","record":null,"reason_codes":["site_missing"]}',
                      'rationale': 'The site is omitted.', 'issue': ''}]
        self.declaration = {'reviewer_code': 'TEST_ONLY', 'review_date': '2026-11-30',
                            'independence_description': 'Synthetic fixture, not a real review',
                            'review_status': 'complete', 'prior_exposure_to_references_or_outputs': 'no',
                            'review_done_without_model_generated_answers': 'yes'}
        self.expected = {'R001': 'Example instruction'}

    def test_complete_fixture(self):
        self.assertEqual(validate(self.form, self.declaration, self.expected), [])

    def test_blank_is_not_review(self):
        form = copy.deepcopy(self.form)
        form[0].update(judgement='', expected_json='', rationale='')
        self.assertTrue(validate(form, {}, self.expected))

    def test_duplicate_and_changed_instruction(self):
        self.assertTrue(validate(self.form * 2, self.declaration, self.expected))
        self.form[0]['instruction'] = 'Altered'
        self.assertTrue(validate(self.form, self.declaration, self.expected))

    def test_invalid_reference_rejected(self):
        self.form[0]['expected_json'] = '```json\n{}\n```'
        self.assertTrue(validate(self.form, self.declaration, self.expected))

    def test_ambiguity_can_be_reported_without_forced_answer(self):
        self.form[0].update(judgement='ambiguous', expected_json='', issue='Two plausible meanings')
        self.assertEqual(validate(self.form, self.declaration, self.expected), [])
        self.form[0]['expected_json'] = '{}'
        self.assertTrue(validate(self.form, self.declaration, self.expected))


if __name__ == '__main__':
    unittest.main()
