import json
import unittest
from app import app, sample
from engine import analyze


class Tests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home(self):
        self.assertIn(b"FraudShield-AI", self.client.get("/").data)

    def test_example(self):
        response = self.client.post("/api/analyze", json=sample)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json["rows"])

    def test_missing_fields(self):
        self.assertEqual(self.client.post("/api/analyze", json={}).status_code, 400)

    def test_browser_payload(self):
        response = self.client.post(
            "/api/analyze", data={"payload": json.dumps(sample)}
        )
        self.assertEqual(response.json, analyze(sample))

    def test_cutoff(self):
        low = analyze(dict(sample, threshold=0.01))
        high = analyze(dict(sample, threshold=0.99))
        self.assertGreater(low["metrics"]["Review"], high["metrics"]["Review"])

    def test_bad_hour(self):
        with self.assertRaises(ValueError):
            analyze(dict(sample, payments=[dict(sample["payments"][0], hour=24)]))

    def test_ranking(self):
        self.assertEqual(analyze(sample)["rows"][0][0], 2)
