import unittest
from io import BytesIO
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from unittest.mock import patch
from tests import test_auth as auth_helpers
from tests.asgi_client import request
from app.main import app
from app.models.career import CareerSubmission, CareerSkill, CareerLanguage, CareerInterest, CareerCertification
from app.services.career_export import export_xlsx
from app.services.career_service import serialize
from tests.test_interest_assessment import submission


def example():
    return dict(confirmed=True, age=23, gender='Female', location='تهران', highest_qualification="Bachelor's", stream='کامپیوتر', current_academic_level='دانشجو', average_value='17.50', average_scale=20, technical_skills=['Python', 'PYTHON', 'يادگيري', 'یادگیری'], soft_skills=['Teamwork'], languages=['فارسی', 'English'], certifications=['IELTS 7.5'], interests=['Data', 'Web'], gained_skills=['Python'], preferred_work_style='Remote', work_type_interest='Full-time', willing_to_relocate='Maybe', past_jobs_internships=None, achievements=None, target_career_path='مهندس نرم‌افزار')


class CareerTests(unittest.TestCase):
    setUp = auth_helpers.AuthFlowTests.setUp
    tearDown = auth_helpers.AuthFlowTests.tearDown
    def register_and_login(self, email=None):
        user, token = auth_helpers.AuthFlowTests.register_and_login(self, email)
        status, result = request(app, 'POST', '/assessments/riasec/evaluate', submission(3), token=token)
        self.assertEqual(status, 200, result)
        self.assessment_id = result['assessment_id']
        return user, token

    def profile(self):
        return {**example(), 'assessment_id': self.assessment_id}

    def test_explicit_confirmation_and_validation_do_not_write(self):
        _, token = self.register_and_login()
        invalid = [dict(confirmed=False), dict(confirmed=1), dict(age=14), dict(average_value='21'), dict(average_scale=5), dict(technical_skills=[]), dict(languages=[' ']), dict(gender='invalid'), dict(languages=['x' * 101])]
        for change in invalid:
            status, _ = request(app, 'POST', '/career/submissions', {**self.profile(), **change}, token=token)
            self.assertEqual(status, 422, change)
        payload = self.profile(); del payload['confirmed']
        self.assertEqual(request(app, 'POST', '/career/submissions', payload, token=token)[0], 422)
        self.assertEqual(self.db.query(CareerSubmission).count(), 0)

    def test_versions_collections_and_ownership(self):
        _, token = self.register_and_login()
        status, first = request(app, 'POST', '/career/submissions', self.profile(), token=token)
        self.assertEqual(status, 201, first)
        self.assertEqual(first['technical_skills'], ['Python', 'يادگيري'])
        self.assertEqual(first['gained_skills'], ['Python'])
        self.assertEqual(first['languages'], ['فارسی', 'English'])
        status, second = request(app, 'POST', '/career/submissions', {**self.profile(), 'location': 'شیراز'}, token=token)
        self.assertEqual(status, 201, second)
        self.assertEqual(second['revision'], 2)
        self.assertEqual(request(app, 'GET', f"/career/submissions/{first['id']}", token=token)[1]['location'], 'تهران')
        self.assertEqual([row['revision'] for row in request(app, 'GET', '/career/submissions', token=token)[1]], [2, 1])
        _, other = self.register_and_login('other@example.com')
        self.assertEqual(request(app, 'GET', '/career/submissions', token=other), (200, []))
        self.assertEqual(request(app, 'GET', f"/career/submissions/{first['id']}", token=other)[0], 404)
        self.assertEqual(request(app, 'GET', '/career/export', token=other)[0], 404)
        self.assertEqual(request(app, 'GET', '/career/submissions')[0], 401)

    def test_child_failure_rolls_back_parent_and_collections(self):
        _, token = self.register_and_login()
        def fail_after_flush():
            self.db.flush()
            raise RuntimeError('simulated failure after inserts')
        with patch.object(self.db, 'commit', side_effect=fail_after_flush):
            with self.assertRaises(RuntimeError):
                request(app, 'POST', '/career/submissions', self.profile(), token=token)
        for model in [CareerSubmission, CareerSkill, CareerLanguage, CareerInterest, CareerCertification]:
            self.assertEqual(self.db.query(model).count(), 0)

    def test_excel_preserves_lists_numeric_values_and_literal_text(self):
        _, token = self.register_and_login()
        payload = {**self.profile(), 'target_career_path': '=1+1', 'achievements': 'A & B < C\x01'}
        status, record = request(app, 'POST', '/career/submissions', payload, token=token)
        self.assertEqual(status, 201, record)
        data = export_xlsx(serialize(self.db.get(CareerSubmission, record['id'])))
        with ZipFile(BytesIO(data)) as archive:
            self.assertIsNone(archive.testzip())
            for file in archive.namelist(): ET.fromstring(archive.read(file))
            root = ET.fromstring(archive.read('xl/worksheets/sheet1.xml'))
            ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            cells = {cell.attrib['r']: cell for cell in root.findall('.//s:c', ns)}
            self.assertEqual(len(cells), 40)
            self.assertEqual(cells['G2'].find('s:v', ns).text, '17.50')
            self.assertEqual(cells['H2'].find('s:is/s:t', ns).text, 'Python\nيادگيري')
            self.assertEqual(cells['J2'].find('s:is/s:t', ns).text, 'فارسی\nEnglish')
            self.assertEqual(cells['S2'].attrib['t'], 'inlineStr')
            self.assertEqual(cells['S2'].find('s:is/s:t', ns).text, '=1+1')
            self.assertEqual(cells['T2'].find('s:v', ns).text, '20.00')
            self.assertIsNone(root.find('.//s:f', ns))

    def test_export_endpoint_selects_latest_owned_revision(self):
        _, token = self.register_and_login()
        _, first = request(app, 'POST', '/career/submissions', self.profile(), token=token)
        _, second = request(app, 'POST', '/career/submissions', {**self.profile(), 'location': 'شیراز'}, token=token)
        with patch('app.api.routers.career.export_xlsx', return_value=b'{}') as export:
            self.assertEqual(request(app, 'GET', '/career/export', token=token)[0], 200)
            self.assertEqual(export.call_args.args[0]['id'], second['id'])
            self.assertNotEqual(first['id'], second['id'])

    def test_profile_requires_completed_owned_assessment(self):
        _, token = auth_helpers.AuthFlowTests.register_and_login(self)
        self.assertEqual(request(app, 'POST', '/career/submissions', example(), token=token)[0], 409)
        _, other = auth_helpers.AuthFlowTests.register_and_login(self, 'other@example.com')
        _, result = request(app, 'POST', '/assessments/riasec/evaluate', submission(3), token=other)
        payload = {**example(), 'assessment_id': result['assessment_id']}
        self.assertEqual(request(app, 'POST', '/career/submissions', payload, token=token)[0], 409)
        self.assertEqual(self.db.query(CareerSubmission).count(), 0)
        self.assertEqual(request(app, 'GET', '/assessments/riasec/latest', token=token)[1], {'result': None})

    def test_excel_contains_sixty_answers_and_frozen_assessment_scores(self):
        _, token = self.register_and_login()
        _, profile = request(app, 'POST', '/career/submissions', self.profile(), token=token)
        _, newer = request(app, 'POST', '/assessments/riasec/evaluate', submission(5), token=token)
        self.assertNotEqual(profile['assessment_id'], newer['assessment_id'])
        with patch('app.api.routers.career.export_xlsx', return_value=b'{}') as export:
            self.assertEqual(request(app, 'GET', '/career/export', token=token)[0], 200)
            record, assessment = export.call_args.args
        data = export_xlsx(record, assessment)
        with ZipFile(BytesIO(data)) as archive:
            root = ET.fromstring(archive.read('xl/worksheets/sheet1.xml'))
            ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            rows = root.findall('s:sheetData/s:row', ns)
            headers = [cell.find('s:is/s:t', ns).text for cell in rows[0]]
            values = [cell.find('s:v', ns).text if cell.find('s:v', ns) is not None else cell.find('s:is/s:t', ns).text for cell in rows[1]]
            columns = dict(zip(headers, values))
            self.assertEqual(len(columns), 88)
            self.assertEqual(sum(name.startswith('RIASEC_') and len(name) == 10 for name in columns), 60)
            self.assertEqual(columns['RIASEC_R01'], '3')
            self.assertEqual(columns['RIASEC_C10'], '3')
            self.assertEqual(columns['RIASEC_R_Score'], '30')
            self.assertEqual(columns['RIASEC_Bank_Version'], '2.0.0')
            self.assertEqual(len({cell.attrib['r'] for row in rows for cell in row}), 176)
