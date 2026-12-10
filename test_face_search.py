"""Tests for uploaded-photo lookup against local face enrollments."""
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "crowd_intel"))
from modules import face_engine
from modules.database_manager import FaceDatabase

import importlib.util
_web_app_spec = importlib.util.spec_from_file_location(
    "crowd_v_web_app", Path(__file__).parent / "app.py"
)
if _web_app_spec is None or _web_app_spec.loader is None:
    raise RuntimeError("Could not load the web backend for API tests.")
web_app = importlib.util.module_from_spec(_web_app_spec)
_web_app_spec.loader.exec_module(web_app)


class FakeFaceBackend:
    def load_image_file(self, image_file):
        return np.zeros((4, 4, 3), dtype=np.uint8)

    def face_encodings(self, image):
        return [np.array([0.1, 0.2, 0.3])]

    def face_distance(self, known_encodings, query_encoding):
        return np.array([0.31, 0.52])


class FakeFaceDatabase:
    def get_all_encodings(self):
        return [
            (10, np.array([0.0, 0.0, 0.0]), "vip"),
            (20, np.array([1.0, 1.0, 1.0]), "vip"),
        ]

    def get_person(self, person_id):
        return {"id": person_id, "name": "Enrolled Person"}


class UploadedFaceSearchTests(unittest.TestCase):
    def test_uploaded_photo_returns_closest_enrolled_person(self):
        engine = object.__new__(face_engine.FaceRecognitionEngine)
        engine.db = FakeFaceDatabase()
        engine.tolerance = 0.5

        with patch.object(face_engine, "FACE_RECOGNITION_AVAILABLE", True), \
             patch.object(face_engine, "face_recognition", FakeFaceBackend(), create=True):
            result = engine.search_image_bytes(b"image-bytes")

        self.assertEqual(result["status"], "matches")
        self.assertEqual(result["count"], 1)
        self.assertEqual(len(result["matches"]), 1)
        self.assertEqual(result["matches"][0]["id"], 10)
        self.assertEqual(result["matches"][0]["name"], "Enrolled Person")
        self.assertAlmostEqual(result["matches"][0]["face_distance"], 0.31)

    def test_uploaded_search_reads_enrollments_from_sqlite(self):
        class OneCandidateBackend(FakeFaceBackend):
            def face_distance(self, known_encodings, query_encoding):
                return np.array([0.29])

        with tempfile.TemporaryDirectory(
            dir=r"C:\Users\suraj\AppData\Local\hermes\cache\scratch"
        ) as temp_dir:
            db = FaceDatabase(str(Path(temp_dir) / "faces.db"))
            person_id = db.add_person("Local Test Profile", "vip")
            db.add_face_encoding(person_id, np.array([0.0, 0.0, 0.0]))
            engine = object.__new__(face_engine.FaceRecognitionEngine)
            engine.db = db
            engine.tolerance = 0.5

            with patch.object(face_engine, "FACE_RECOGNITION_AVAILABLE", True), \
                 patch.object(face_engine, "face_recognition", OneCandidateBackend(), create=True):
                result = engine.search_image_bytes(b"image-bytes")

        self.assertEqual(result["status"], "matches")
        self.assertEqual(result["count"], 1)
        self.assertEqual(len(result["matches"]), 1)
        self.assertEqual(result["matches"][0]["id"], person_id)
        self.assertEqual(result["matches"][0]["name"], "Local Test Profile")
        self.assertEqual(result["matches"][0]["category"], "vip")
        self.assertAlmostEqual(result["matches"][0]["face_distance"], 0.29)


class FakeWebFaceEngine:
    def search_image_bytes(self, image_bytes):
        if image_bytes != b"image-bytes":
            raise AssertionError("Uploaded bytes were changed before search.")
        return {
            "status": "matches",
            "count": 1,
            "matches": [
                {
                    "id": 10,
                    "name": "Enrolled Person",
                    "category": "vip",
                    "face_distance": 0.31,
                }
            ],
        }


class UnavailableFaceEngine:
    def search_image_bytes(self, image_bytes):
        raise RuntimeError("Face recognition is unavailable.")


class FaceSearchApiTests(unittest.TestCase):
    def setUp(self):
        self.client = web_app.app.test_client()

    def test_search_requires_an_uploaded_image(self):
        response = self.client.post("/api/faces/search")
        self.assertEqual(response.status_code, 400)
        self.assertIn("image", response.get_json()["error"].lower())

    def test_uploaded_image_is_searched_and_result_returned(self):
        with patch.object(
            web_app, "get_face_search_engine", return_value=FakeWebFaceEngine()
        ):
            response = self.client.post(
                "/api/faces/search",
                data={"image": (io.BytesIO(b"image-bytes"), "person.png", "image/png")},
                content_type="multipart/form-data",
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "matches")
        self.assertEqual(response.get_json()["count"], 1)
        self.assertEqual(
            response.get_json()["matches"][0],
            {"id": 10, "name": "Enrolled Person", "category": "vip", "face_distance": 0.31},
        )


    def test_search_returns_clear_dependency_error(self):
        with patch.object(
            web_app, "get_face_search_engine", return_value=UnavailableFaceEngine()
        ):
            response = self.client.post(
                "/api/faces/search",
                data={"image": (io.BytesIO(b"image-bytes"), "person.png", "image/png")},
                content_type="multipart/form-data",
            )
        self.assertEqual(response.status_code, 503)
        self.assertIn("unavailable", response.get_json()["error"].lower())

    def test_search_rejects_non_local_client(self):
        response = self.client.post(
            "/api/faces/search",
            environ_base={"REMOTE_ADDR": "192.0.2.50"},
        )
        self.assertEqual(response.status_code, 403)

    def test_search_rejects_untrusted_origin(self):
        response = self.client.post(
            "/api/faces/search",
            headers={"Origin": "https://untrusted.example"},
        )
        self.assertEqual(response.status_code, 403)

    def test_web_server_defaults_to_loopback(self):
        self.assertEqual(web_app.WEB_SERVER_HOST, "127.0.0.1")


class FaceSearchUiTests(unittest.TestCase):
    def test_web_ui_has_enroll_button_and_photo_upload(self):
        html = (Path(__file__).parent / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="faceEnrollBtn"', html)
        self.assertIn('id="faceEnrollModal"', html)
        self.assertIn('id="faceEnrollFile"', html)
        self.assertIn('type="file"', html)
        self.assertNotIn('id="faceSearchBtn"', html)
        self.assertNotIn('id="faceSearchModal"', html)

    def test_desktop_ui_has_enroll_person_action(self):
        source = (Path(__file__).parent / "crowd_intel" / "main_gui_fixed.py").read_text(encoding="utf-8")
        self.assertIn("open_face_enrollment", source)
        self.assertIn("Enroll Person", source)
        self.assertNotIn("open_face_search", source)
        self.assertNotIn("Search Person", source)


if __name__ == "__main__":
    unittest.main()
