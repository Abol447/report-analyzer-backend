import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi import HTTPException

from app.services.processing.ocr_service import OCRService
import os
with patch.dict(os.environ, {"DEBUG": "false"}):
    from app.api.routers.ocr import extract_document_text


class OCRServiceTests(unittest.TestCase):
    def test_structured_rows_returned(self):
        extractor = Mock()
        extractor.extract_text.return_value = "plain text"
        rows = {"rows": [{"subject_name": "فارسی", "score": 12, "credits": 2}]}
        with patch.object(Path, "exists", return_value=True), patch(
            "app.services.processing.ocr_service.TableOCR"
        ) as engine:
            engine.return_value.run.return_value = rows
            result = OCRService(extractor).extract_from_image("report.png")
        self.assertEqual(result, [{"subject_name": "\u0641\u0627\u0631\u0633\u06cc", "credits": 2, "score": 12}])
        extractor.extract_text.assert_not_called()

    def test_unsupported_layout_is_422(self):
        extractor = Mock()
        extractor.extract_text.return_value = "header"
        with patch.object(Path, "exists", return_value=True), patch(
            "app.services.processing.ocr_service.TableOCR"
        ) as engine:
            engine.return_value.run.side_effect = ValueError("Unsupported report layout")
            with self.assertRaises(HTTPException) as caught:
                OCRService(extractor).extract_from_image("report.png")
        self.assertEqual(caught.exception.status_code, 422)

    def test_missing_image_is_404(self):
        with patch.object(Path, "exists", return_value=False):
            with self.assertRaises(HTTPException) as caught:
                OCRService(Mock()).extract_from_image("missing.png")
        self.assertEqual(caught.exception.status_code, 404)

    def test_route_uses_document_path(self):
        service = Mock()
        service.extract_from_image.return_value = []
        with patch("app.api.routers.ocr.DocumentRepository") as repository:
            repository.return_value.get_by_id.return_value = SimpleNamespace(storage_key="stored.png", user_id=1)
            response = extract_document_text(7, db=Mock(), ocr_service=service, user=SimpleNamespace(id=1))
        service.extract_from_image.assert_called_once_with("stored.png")
        self.assertEqual(response, [])

    def test_route_missing_document(self):
        with patch("app.api.routers.ocr.DocumentRepository") as repository:
            repository.return_value.get_by_id.return_value = None
            with self.assertRaises(HTTPException) as caught:
                extract_document_text(7, db=Mock(), ocr_service=Mock(), user=SimpleNamespace(id=1))
        self.assertEqual(caught.exception.status_code, 404)



    def test_http_route_with_dependency_overrides(self):
        import asyncio
        import json
        from app.main import app
        from app.core.database import get_db
        from app.api.dependencies.processing import get_ocr_service
        from app.dependencies.auth import get_current_user

        service = Mock()
        service.extract_from_image.return_value = [{"subject_name": "\u0641\u0627\u0631\u0633\u06cc", "credits": 2, "score": 12}]

        async def request():
            messages = []
            delivered = False

            async def receive():
                nonlocal delivered
                if not delivered:
                    delivered = True
                    return {"type": "http.request", "body": b"", "more_body": False}
                return {"type": "http.disconnect"}

            async def send(message):
                messages.append(message)

            scope = {
                "type": "http", "asgi": {"version": "3.0"},
                "http_version": "1.1", "method": "POST", "scheme": "http",
                "path": "/ocr/extract/7", "raw_path": b"/ocr/extract/7",
                "query_string": b"", "root_path": "", "headers": [],
                "client": ("127.0.0.1", 1234), "server": ("test", 80),
            }
            await app(scope, receive, send)
            return messages

        previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: Mock()
        app.dependency_overrides[get_ocr_service] = lambda: service
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1)
        try:
            with patch("app.api.routers.ocr.DocumentRepository") as repository:
                repository.return_value.get_by_id.return_value = SimpleNamespace(storage_key="stored.png", user_id=1)
                messages = asyncio.run(request())
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(previous)
        start = next(message for message in messages if message["type"] == "http.response.start")
        payload = b"".join(message.get("body", b"") for message in messages if message["type"] == "http.response.body")
        self.assertEqual(start["status"], 200)
        self.assertEqual(json.loads(payload), [{"subject_name": "\u0641\u0627\u0631\u0633\u06cc", "credits": 2, "score": 12}])
