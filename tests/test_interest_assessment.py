import os
import json
import unittest
from pathlib import Path
from unittest.mock import patch

with patch.dict(os.environ, {'DEBUG': 'false'}):
    from app.main import app
    from app.dependencies.auth import get_current_user
from tests.asgi_client import request
from app.services.interest_assessment_service import question_bank
from tests import test_auth as auth_helpers
from app.models.user import User
from app.models.interest_assessment import InterestAssessmentResult


def submission(value=1):
    bank = question_bank()
    return {'bank_version': bank['version'], 'confirmed': True, 'answers': [
        {'question_id': question['id'], 'value': value}
        for category in bank['categories'] for question in category['questions']]}


class InterestAssessmentTests(unittest.TestCase):
    def setUp(self):
        auth_helpers.AuthFlowTests.setUp(self)
        self.user = User(full_name='Assessment User', email='assessment@example.com', password_hash='unused-test-hash')
        self.db.add(self.user); self.db.commit()
        app.dependency_overrides[get_current_user] = lambda: self.user

    def tearDown(self):
        auth_helpers.AuthFlowTests.tearDown(self)

    def test_bank_matches_image_structure_and_preserves_both_languages(self):
        status, bank = request(app, 'GET', '/assessments/riasec/questions')
        self.assertEqual(status, 200)
        self.assertEqual([category['code'] for category in bank['categories']], list('RIASEC'))
        identifiers = []
        for category in bank['categories']:
            self.assertEqual(len(category['questions']), 10)
            for index, question in enumerate(category['questions'], 1):
                self.assertEqual(question['id'], f"{category['code']}{index:02}")
                self.assertEqual(question['position'], index)
                self.assertTrue(any('\u0600' <= character <= '\u06ff' for character in question['text']['fa']))
                self.assertTrue(question['text']['en'].isascii())
                identifiers.append(question['id'])
        self.assertEqual(len(set(identifiers)), 60)
        self.assertEqual(bank['categories'][0]['questions'][0]['text']['en'], 'Build kitchen cabinets')
        self.assertEqual(bank['categories'][3]['questions'][6]['text']['en'], 'Teach sign language to people who are deaf or hard of hearing')
        self.assertEqual(bank['categories'][5]['questions'][-1]['text']['en'], 'Stamp, sort, and distribute mail for an organization')
        self.assertFalse(bank['translation']['official'])
        self.assertEqual([option['value'] for option in bank['response_options']], [1, 2, 3, 4, 5])
        self.assertEqual(bank['version'], '2.0.0')
        legacy = json.loads((Path(__file__).resolve().parents[1] / 'app/data/assessments/riasec_v1.json').read_text(encoding='utf-8'))
        self.assertEqual(bank['categories'], legacy['categories'])
        self.assertEqual(bank['translation']['status'], 'project_translation_not_validated')

    def test_checklist_counts_each_answer_and_returns_ties_without_arbitrary_selection(self):
        payload = submission()
        for answer in payload['answers']:
            answer['value'] = 5 if answer['question_id'].startswith(('R', 'I')) else 3 if answer['question_id'] == 'C10' else 1
        payload['answers'].reverse()
        status, result = request(app, 'POST', '/assessments/riasec/evaluate', payload)
        self.assertEqual(status, 200, result)
        self.assertEqual([score['score'] for score in result['scores']], [50, 50, 10, 10, 10, 12])
        self.assertEqual(result['ranking'], [{'score': 50, 'categories': ['R', 'I']}, {'score': 12, 'categories': ['C']}])
        self.assertEqual(len(result['answers']), 60)
        self.assertEqual(result['answers'][0]['question_id'], 'R01')
        self.assertEqual(result['answers'][-1]['value'], 3)
        self.assertTrue(result['persisted'])
        self.assertEqual(self.db.query(InterestAssessmentResult).count(), 1)

    def test_all_negative_answers_do_not_invent_dominant_interests(self):
        status, result = request(app, 'POST', '/assessments/riasec/evaluate', submission())
        self.assertEqual(status, 200)
        self.assertEqual(result['ranking'], [])
        self.assertTrue(all(score['score'] == 10 for score in result['scores']))

    def test_partial_duplicate_unknown_and_coerced_answers_are_rejected(self):
        payload = submission(); payload['answers'].pop()
        self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', payload)[0], 422)
        payload = submission(); payload['answers'][0] = payload['answers'][1].copy()
        self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', payload)[0], 422)
        for invalid in [None, 0, 6, True, False, '3', 2.5]:
            payload = submission(); payload['answers'][0]['value'] = invalid
            self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', payload)[0], 422)
        payload = submission(); payload['answers'][0]['question_id'] = 'Z01'
        self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', payload)[0], 422)

    def test_version_confirmation_and_authentication_are_required(self):
        payload = submission(); payload['bank_version'] = 'old'
        self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', payload)[0], 409)
        payload = submission(); payload['confirmed'] = False
        self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', payload)[0], 422)
        payload['confirmed'] = 1
        self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', payload)[0], 422)
        app.dependency_overrides.pop(get_current_user)
        self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', submission())[0], 401)

    def test_bank_is_not_mutated_by_consumers_or_scoring(self):
        bank = question_bank(); bank['categories'][0]['questions'][0]['text']['fa'] = 'modified'
        self.assertNotEqual(question_bank()['categories'][0]['questions'][0]['text']['fa'], 'modified')
        before = question_bank()
        request(app, 'POST', '/assessments/riasec/evaluate', submission(5))
        self.assertEqual(question_bank(), before)

    def test_completed_attempt_is_idempotent_and_cannot_change(self):
        from uuid import uuid4
        payload = {**submission(3), 'attempt_id': str(uuid4())}
        status, first = request(app, 'POST', '/assessments/riasec/evaluate', payload)
        self.assertEqual(status, 200)
        status, second = request(app, 'POST', '/assessments/riasec/evaluate', payload)
        self.assertEqual(status, 200)
        self.assertEqual(first['assessment_id'], second['assessment_id'])
        self.assertEqual(self.db.query(InterestAssessmentResult).count(), 1)
        payload['answers'][0]['value'] = 5
        self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', payload)[0], 409)
        self.assertEqual(request(app, 'GET', '/assessments/riasec/latest')[1]['result']['assessment_id'], first['assessment_id'])

    def test_incomplete_assessment_never_persists(self):
        payload = submission(); payload['answers'].pop()
        self.assertEqual(request(app, 'POST', '/assessments/riasec/evaluate', payload)[0], 422)
        self.assertEqual(self.db.query(InterestAssessmentResult).count(), 0)
        self.assertEqual(request(app, 'GET', '/assessments/riasec/latest')[1], {'result': None})
