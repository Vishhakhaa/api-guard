import unittest
from unittest.mock import patch, Mock
from health import check_url, generate_summary
import requests

from contextlib import redirect_stdout
from io import StringIO

class TestCheckUrl(unittest.TestCase):
    @patch("health.requests.get")
    def test_successful_response(self, mock_get):
        mock_get.return_value.status_code = 200
        result = check_url("https://google.com")

        self.assertEqual(result["status_code"], 200)
        self.assertEqual(result["health"], "Healthy")
        self.assertIsNone(result["error"])

    @patch("health.requests.get")
    def test_unsuccessful_response(self, mock_get):
        mock_get.return_value.status_code = 404
        result = check_url("https://github.com")

        self.assertEqual(result["status_code"], 404)
        self.assertEqual(result["health"], "Unhealthy")
        self.assertIsNone(result["error"])

    @patch("health.requests.get")
    def test_connection_error(self, mock_get):
        mock_get.side_effect=requests.exceptions.ConnectionError("Failed to connect")
        result = check_url("https://google.com")

        self.assertEqual(result["status_code"], None)
        self.assertEqual(result["health"], "Unhealthy")
        self.assertEqual(result["response_time"], None)
        self.assertIsNotNone(result["error"])

    @patch("health.requests.get")
    def test_timeout_error(self, mock_get):

        mock_get.side_effect = requests.exceptions.Timeout(
            "Request timed out"
        )

        result = check_url("https://google.com")

        self.assertIsNone(result["status_code"])
        self.assertEqual(result["health"], "Unhealthy")
        self.assertIsNone(result["response_time"])
        self.assertIn("timed out", result["error"])

    # def test_generate_summary(self):
    #     sample_history = [
    #         {"health": "Healthy", "status_code": 200, "response_time": 0.5},
    #         {"health": "Healthy", "status_code": 200, "response_time": 1.5},
    #         {"health": "Unhealthy", "status_code": 404, "response_time": 1.0},
    #         {"health": "Unhealthy", "status_code": None, "response_time": None}
    #     ]
    #     output = StringIO()

    #     with redirect_stdout(output):
    #         generate_summary(sample_history)

    #     result=output.getvalue()

    #     self.assertIn("Total URLs checked: 4", result)
    #     self.assertIn("Healthy: 2", result)
    #     self.assertIn("Unhealthy: 2", result)
    #     self.assertIn("Health percentage: 50.00%", result)
    #     self.assertIn("Average response time: 1.0 seconds", result)


    def test_generate_summary(self):
        sample_history = [
            {"health": "Healthy", "status_code": 200, "response_time": 0.5},
            {"health": "Healthy", "status_code": 200, "response_time": 1.5},
            {"health": "Unhealthy", "status_code": 404, "response_time": 1.0},
            {"health": "Unhealthy", "status_code": None, "response_time": None}
        ]

        result = generate_summary(sample_history)

        self.assertEqual(result["total"], 4)
        self.assertEqual(result["healthy"], 2)
        self.assertEqual(result["unhealthy"], 2)
        self.assertEqual(result["health_percentage"], 50.0)
        self.assertEqual(result["average_response_time"], 1.0)

    # def test_empty_history(self):
    #     output = StringIO()
    #     with redirect_stdout(output):
    #         generate_summary([])

    #     result=output.getvalue()

    #     self.assertIn("Total URLs checked: 0",result)
    #     self.assertIn("Healthy: 0", result)
    #     self.assertIn("Unhealthy: 0", result)
    #     self.assertIn("Health percentage: 0.00%", result)

    def test_empty_history(self):
        result = generate_summary([])

        self.assertEqual(result["total"], 0)
        self.assertEqual(result["healthy"], 0)
        self.assertEqual(result["unhealthy"], 0)
        self.assertEqual(result["health_percentage"], 0)
        self.assertIsNone(result["average_response_time"])

    

    



