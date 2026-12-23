import os
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

with patch.dict(os.environ, {"DEBUG": "false"}):
    from app.main import app
    from app.core.database import Base, get_db
    from app.core.security import create_access_token, verify_password
    from app.core.config import settings
    from app.models.user import User
    from app.models.document import Document
from tests.asgi_client import request


class AuthFlowTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
        Base.metadata.create_all(self.engine)
        self.db = sessionmaker(bind=self.engine)()
        self.overrides = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        self.temp = tempfile.TemporaryDirectory()
        self.upload_patch = patch.object(settings, "UPLOAD_DIR", Path(self.temp.name))
        self.upload_patch.start()
        self.credentials = {"full_name": "Test Student", "email": "student@example.com", "password": "StrongPassword123!"}

    def tearDown(self):
        self.upload_patch.stop()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.overrides)
        self.db.close()
        self.engine.dispose()
        self.temp.cleanup()

    def register_and_login(self, email=None):
        data = {**self.credentials, **({"email": email} if email else {})}
        status, user = request(app, "POST", "/users/register", data)
        self.assertEqual(status, 201, user)
        status, session = request(app, "POST", "/auth/login", {"email": data["email"], "password": data["password"]})
        self.assertEqual(status, 200, session)
        return user, session["access_token"]

    def test_register_login_and_me(self):
        user, token = self.register_and_login()
        self.assertNotIn("password_hash", user)
        stored = self.db.get(User, user["id"])
        self.assertNotEqual(stored.password_hash, self.credentials["password"])
        self.assertTrue(verify_password(self.credentials["password"], stored.password_hash))
        status, profile = request(app, "GET", "/auth/me", token=token)
        self.assertEqual(status, 200)
        self.assertEqual(profile["email"], self.credentials["email"])

    def test_duplicate_email_and_wrong_password(self):
        self.register_and_login()
        status, _ = request(app, "POST", "/users/register", {**self.credentials, "email": "STUDENT@example.com"})
        self.assertEqual(status, 409)
        status, _ = request(app, "POST", "/auth/login", {"email": self.credentials["email"], "password": "Incorrect123!"})
        self.assertEqual(status, 401)

    def test_expired_invalid_and_missing_tokens(self):
        user, _ = self.register_and_login()
        expired = create_access_token({"sub": str(user["id"]), "type": "access"}, timedelta(seconds=-1))
        for token in (None, "broken", expired):
            self.assertEqual(request(app, "GET", "/auth/me", token=token)[0], 401)
            self.assertEqual(request(app, "GET", "/documents", token=token)[0], 401)
        bad = create_access_token({"sub": "1", "type": "refresh"})
        self.assertEqual(request(app, "GET", "/auth/me", token=bad)[0], 401)

    def test_login_session_lasts_seven_days(self):
        from datetime import datetime, UTC
        from app.core.security import decode_token
        with patch.object(settings, "ACCESS_TOKEN_EXPIRE_MINUTES", 10080):
            _, token = self.register_and_login()
        remaining = decode_token(token)["exp"] - datetime.now(UTC).timestamp()
        self.assertGreater(remaining, 7 * 24 * 3600 - 10)
        self.assertLessEqual(remaining, 7 * 24 * 3600)

    def test_inactive_user_is_blocked(self):
        user, token = self.register_and_login()
        self.db.get(User, user["id"]).is_active = False
        self.db.commit()
        self.assertEqual(request(app, "GET", "/auth/me", token=token)[0], 401)
        self.assertEqual(request(app, "POST", "/auth/login", self.credentials)[0], 403)

    def test_long_password_is_not_truncated(self):
        self.credentials["password"] = "a" * 90 + "correct"
        self.register_and_login()
        wrong = {**self.credentials, "password": "a" * 90 + "wrong"}
        self.assertEqual(request(app, "POST", "/auth/login", wrong)[0], 401)

    def make_uploaded_document(self, user_id):
        from app.models.document import DocumentType, DocumentStatus
        path = Path(self.temp.name) / "review.png"
        path.write_bytes(b"test image bytes")
        document = Document(user_id=user_id, original_filename="review.png", storage_key=str(path),
                            file_type=DocumentType.IMAGE, mime_type="image/png", file_size=16,
                            status=DocumentStatus.UPLOADED)
        self.db.add(document)
        self.db.commit()
        return document.id, path

    def test_extraction_never_saves_unconfirmed_grades(self):
        from app.models.grade import Grade
        from app.models.report import Report
        user, token = self.register_and_login()
        document_id, _ = self.make_uploaded_document(user["id"])
        with patch("app.services.processing.ocr_service.TableOCR") as engine:
            engine.return_value.run.return_value = {"rows": [
                {"subject_name": "Draft subject", "score": 12, "credits": 1}
            ]}
            status, rows = request(app, "POST", f"/ocr/extract/{document_id}", token=token)
        self.assertEqual(status, 200)
        self.assertEqual(len(rows), 1)
        self.assertEqual(self.db.query(Grade).count(), 0)
        self.assertEqual(self.db.query(Report).count(), 0)

    def test_confirmation_requires_explicit_approval_and_valid_rows(self):
        from app.models.grade import Grade
        user, token = self.register_and_login()
        document_id, _ = self.make_uploaded_document(user["id"])
        row = {"subject_name": "Reviewed subject", "score": 16, "credits": 2}
        for payload in ({"rows": [row]}, {"confirmed": False, "rows": [row]},
                        {"confirmed": True, "rows": [{**row, "score": None}]},
                        {"confirmed": True, "rows": []}):
            status, _ = request(app, "POST", f"/documents/{document_id}/confirm", payload, token=token)
            self.assertEqual(status, 422)
        self.assertEqual(self.db.query(Grade).count(), 0)

    def test_only_confirmed_edited_rows_are_saved_and_loaded(self):
        from app.models.grade import Grade
        user, token = self.register_and_login()
        document_id, _ = self.make_uploaded_document(user["id"])
        rows = [{"subject_name": "Corrected subject", "score": 17.25, "credits": 3}]
        payload = {"confirmed": True, "rows": rows, "academic_year": "1404-1405"}
        path = f"/documents/{document_id}"
        self.assertEqual(request(app, "GET", path + "/grades", token=token)[0], 404)
        status, result = request(app, "POST", path + "/confirm", payload, token=token)
        self.assertEqual(status, 200, result)
        self.assertEqual(self.db.query(Grade).count(), 1)
        self.assertEqual(request(app, "GET", path + "/grades", token=token), (200, rows))
        self.assertEqual(request(app, "POST", path + "/confirm", payload, token=token)[0], 409)
        self.assertEqual(self.db.query(Grade).count(), 1)
        _, other_token = self.register_and_login("other@example.com")
        self.assertEqual(request(app, "GET", path + "/grades", token=other_token)[0], 404)
        self.assertEqual(request(app, "POST", path + "/confirm", payload, token=other_token)[0], 404)

    def test_delete_removes_attachment_confirmed_grades_and_analysis(self):
        from app.models.grade import Grade
        from app.models.report import Report
        from app.models.analysis import Analysis, AnalysisType
        user, token = self.register_and_login()
        document_id, file_path = self.make_uploaded_document(user["id"])
        payload = {"confirmed": True, "rows": [{"subject_name": "Subject", "score": 12, "credits": 1}]}
        path = f"/documents/{document_id}"
        self.assertEqual(request(app, "POST", path + "/confirm", payload, token=token)[0], 200)
        report = self.db.query(Report).filter_by(document_id=document_id).one()
        self.db.add(Analysis(user_id=user["id"], report_id=report.id,
                             analysis_type=AnalysisType.AVERAGE, results={"average": 12}))
        self.db.commit()
        self.assertEqual(request(app, "DELETE", path, token=token)[0], 200)
        self.assertFalse(file_path.exists())
        self.assertIsNone(self.db.get(Document, document_id))
        self.assertEqual(self.db.query(Grade).count(), 0)
        self.assertEqual(self.db.query(Report).count(), 0)
        self.assertEqual(self.db.query(Analysis).count(), 0)

    def test_document_ownership_and_upload(self):
        user, token = self.register_and_login()
        _, other_token = self.register_and_login("other@example.com")
        from io import BytesIO
        from PIL import Image
        image = BytesIO()
        Image.new('RGB', (16, 16), 'white').save(image, format='PNG')
        fixture = image.getvalue()
        body = (b'--test-boundary\r\nContent-Disposition: form-data; name="file"; filename="report.png"\r\n'
                b'Content-Type: image/png\r\n\r\n' + fixture + b'\r\n--test-boundary--\r\n')
        status, document = request(app, "POST", "/documents/upload", body=body,
                                   content_type="multipart/form-data; boundary=test-boundary", token=token)
        self.assertEqual(status, 201, document)
        self.assertEqual(self.db.get(Document, document["id"]).user_id, user["id"])
        self.assertEqual(len(request(app, "GET", "/documents", token=token)[1]), 1)
        self.assertEqual(request(app, "GET", "/documents", token=other_token)[1], [])
        path = f'/ocr/extract/{document["id"]}'
        self.assertEqual(request(app, "POST", path, token=other_token)[0], 404)
        self.assertEqual(request(app, "DELETE", f'/documents/{document["id"]}', token=other_token)[0], 404)
        self.assertEqual(request(app, "DELETE", f'/documents/{document["id"]}', token=token)[0], 200)
