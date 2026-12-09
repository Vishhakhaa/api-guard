import pytest
from sqlalchemy.exc import SQLAlchemyError
from unittest.mock import patch

# client = TestClient(app)

def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "message": "API Health Monitor is running!"
    }

def test_check_endpoint_success(client):
    with patch("main.check_url") as mock_check:
        mock_check.return_value = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 14:00:00",
            "error": None
        }

        response = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        assert response.status_code == 201
        assert response.json()["health"] == "Healthy"

        history_response = client.get("/history")
        assert history_response.status_code == 200
        history = history_response.json()

        assert len(history) == 1
        assert history[0]["url"] == "https://example.com/"
        assert history[0]["health"] == "Healthy"

def test_check_endpoint_unhealthy(client):
    with patch("main.check_url") as mock_check:
        mock_check.return_value = {
            "url": "https://example.com/",
            "status_code": 404,
            "health": "Unhealthy",
            "response_time": 0.35,
            "checked_at": "2026-12-09 14:00:00",
            "error": None
        }

        response = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        # Verify API response
        assert response.status_code == 201

        # Verify health status
        assert response.json()["health"] == "Unhealthy"

        # Verify HTTP status code returned by target server
        assert response.json()["status_code"] == 404

        # Verify mock was called
        mock_check.assert_called_once_with("https://example.com/")

def test_history_empty(client):
    response = client.get("/history")

    assert response.status_code == 200

    assert response.json() == []

def test_history_with_records(client):
    with patch("main.check_url") as mock_check:

        result1 = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 14:00:00",
            "error": None
        }

        result2 = {
            "url": "https://httpbin.org/",
            "status_code": 503,
            "health": "Unhealthy",
            "response_time": 0.75,
            "checked_at": "2026-12-09 14:05:00",
            "error": None
        }

        mock_check.side_effect = [result1, result2]

        # First POST request
        response1 = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        # Second POST request
        response2 = client.post(
            "/check",
            json={"url": "https://httpbin.org"}
        )

        assert response1.status_code == 201
        assert response2.status_code == 201

        # Retrieve history
        history_response = client.get("/history")

        # Verify history response
        assert history_response.status_code == 200

        history = history_response.json()

        assert len(history) == 2
        assert history[0]["health"] == "Healthy"
        assert history[1]["health"] == "Unhealthy"


def test_history_pagination(client):
    with patch("main.check_url") as mock_check:
        result1 = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 14:00:00",
            "error": None
        }

        result2 = {
            "url": "https://httpbin.org/",
            "status_code": 503,
            "health": "Unhealthy",
            "response_time": 0.75,
            "checked_at": "2026-12-09 14:05:00",
            "error": None
        }

        result3 = {
            "url": "https://google.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.30,
            "checked_at": "2026-12-09 14:10:00",
            "error": None
        }

        mock_check.side_effect = [result1, result2, result3]

        # Insert three records
        response1 = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        response2 = client.post(
            "/check",
            json={"url": "https://httpbin.org"}
        )

        response3 = client.post(
            "/check",
            json={"url": "https://google.com"}
        )

        assert response1.status_code == 201
        assert response2.status_code == 201
        assert response3.status_code == 201

        # Test page 1
        page1_response = client.get("/history?page=1&limit=2")

        assert page1_response.status_code == 200

        page1 = page1_response.json()

        assert len(page1) == 2
        assert page1[0]["url"] == "https://example.com/"
        assert page1[1]["url"] == "https://httpbin.org/"

        # Test page 2
        page2_response = client.get("/history?page=2&limit=2")

        assert page2_response.status_code == 200

        page2 = page2_response.json()

        assert len(page2) == 1
        assert page2[0]["url"] == "https://google.com/"

        # Test page 3
        page3_response = client.get("/history?page=3&limit=2")

        assert page3_response.status_code == 200
        assert page3_response.json() == []


def test_history_health_filter(client):
    with patch("main.check_url") as mock_check:

        mock_check.side_effect = [
            {
                "url": "https://example.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.45,
                "checked_at": "2026-12-09 10:00:00",
                "error": None
            },
            {
                "url": "https://httpbin.org/",
                "status_code": 503,
                "health": "Unhealthy",
                "response_time": 1.25,
                "checked_at": "2026-12-09 10:01:00",
                "error": None
            },
            {
                "url": "https://google.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.30,
                "checked_at": "2026-12-09 10:02:00",
                "error": None
            }
        ]

        # Insert all three records
        urls = [
            "https://example.com/",
            "https://httpbin.org/",
            "https://google.com/"
        ]

        for url in urls:
            response = client.post("/check", json={"url": url})
            assert response.status_code == 201

        # Test Healthy filter
        response = client.get("/history?health=Healthy")

        assert response.status_code == 200

        healthy_records = response.json()

        assert len(healthy_records) == 2

        assert healthy_records[0]["health"] == "Healthy"
        assert healthy_records[1]["health"] == "Healthy"

        healthy_urls = [record["url"] for record in healthy_records]

        assert healthy_urls == [
            "https://example.com/",
            "https://google.com/"
        ]

        # Test Unhealthy filter
        response = client.get("/history?health=Unhealthy")

        assert response.status_code == 200

        unhealthy_records = response.json()

        assert len(unhealthy_records) == 1

        assert unhealthy_records[0]["health"] == "Unhealthy"
        assert unhealthy_records[0]["url"] == "https://httpbin.org/"

def test_history_url_filter(client):
    with patch("main.check_url") as mock_check:

        mock_check.side_effect = [
            {
                "url": "https://example.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.45,
                "checked_at": "2026-12-09 10:00:00",
                "error": None
            },
            {
                "url": "https://httpbin.org/",
                "status_code": 503,
                "health": "Unhealthy",
                "response_time": 1.25,
                "checked_at": "2026-12-09 10:01:00",
                "error": None
            },
            {
                "url": "https://example.org/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.30,
                "checked_at": "2026-12-09 10:02:00",
                "error": None
            }
        ]

        # Insert all three records
        urls = [
            "https://example.com/",
            "https://httpbin.org/",
            "https://example.org/"
        ]

        for url in urls:
            response = client.post("/check", json={"url": url})
            assert response.status_code == 201

        # Test exact domain filtering
        response = client.get("/history?url=example.com")

        assert response.status_code == 200

        records = response.json()

        assert len(records) == 1
        assert records[0]["url"] == "https://example.com/"

        # Test partial URL matching
        response = client.get("/history?url=example")

        assert response.status_code == 200

        records = response.json()

        assert len(records) == 2

        urls = [record["url"] for record in records]

        assert urls == [
            "https://example.com/",
            "https://example.org/"
        ]

        # Test case-insensitive matching
        response = client.get("/history?url=EXAMPLE")

        assert response.status_code == 200

        records = response.json()

        assert len(records) == 2

def test_history_sorting(client):
    with patch("main.check_url") as mock_check:

        mock_check.side_effect = [
            {
                "url": "https://example.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.45,
                "checked_at": "2026-12-09 10:00:00",
                "error": None
            },
            {
                "url": "https://httpbin.org/",
                "status_code": 503,
                "health": "Unhealthy",
                "response_time": 1.25,
                "checked_at": "2026-12-09 10:01:00",
                "error": None
            },
            {
                "url": "https://google.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.30,
                "checked_at": "2026-12-09 10:02:00",
                "error": None
            }
        ]

        # Insert all three records
        urls = [
            "https://example.com/",
            "https://httpbin.org/",
            "https://google.com/"
        ]

        for url in urls:
            response = client.post("/check", json={"url": url})
            assert response.status_code == 201

        # 1. Response time ASC
        response = client.get(
            "/history?sort_by=response_time&sort_order=ASC"
        )

        assert response.status_code == 200
        records = response.json()
        assert len(records) == 3

        response_times = [record["response_time"] for record in records]
        assert response_times == [0.30, 0.45, 1.25]

        # 2. Response time DESC
        response = client.get(
            "/history?sort_by=response_time&sort_order=DESC"
        )

        assert response.status_code == 200
        records = response.json()
        assert len(records) == 3

        response_times = [record["response_time"] for record in records]
        assert response_times == [1.25, 0.45, 0.30]

        # 3. ID DESC
        response = client.get(
            "/history?sort_by=id&sort_order=DESC"
        )

        assert response.status_code == 200
        records = response.json()

        ids = [record["id"] for record in records]
        assert ids == sorted(ids, reverse=True)

        # 4. ID ASC
        response = client.get(
            "/history?sort_by=id&sort_order=ASC"
        )

        assert response.status_code == 200
        records = response.json()

        ids = [record["id"] for record in records]
        assert ids == sorted(ids)

        # 5. checked_at DESC
        response = client.get(
            "/history?sort_by=checked_at&sort_order=DESC"
        )

        assert response.status_code == 200
        records = response.json()

        checked_at_values = [
            record["checked_at"] for record in records
        ]

        assert checked_at_values == sorted(
            checked_at_values,
            reverse=True
        )

        # 6. checked_at ASC
        response = client.get(
            "/history?sort_by=checked_at&sort_order=ASC"
        )

        assert response.status_code == 200
        records = response.json()

        checked_at_values = [
            record["checked_at"] for record in records
        ]

        assert checked_at_values == sorted(checked_at_values)

def test_summary_endpoint(client):
    with patch("main.check_url") as mock_check:

        mock_check.side_effect = [
            {
                "url": "https://example.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.45,
                "checked_at": "2026-12-09 10:00:00",
                "error": None
            },
            {
                "url": "https://httpbin.org/",
                "status_code": 503,
                "health": "Unhealthy",
                "response_time": 1.25,
                "checked_at": "2026-12-09 10:01:00",
                "error": None
            },
            {
                "url": "https://google.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.30,
                "checked_at": "2026-12-09 10:02:00",
                "error": None
            }
        ]

        # Insert three health checks
        urls = [
            "https://example.com/",
            "https://httpbin.org/",
            "https://google.com/"
        ]

        for url in urls:
            response = client.post("/check", json={"url": url})
            assert response.status_code == 201

        # Get summary
        response = client.get("/summary")

        assert response.status_code == 200

        summary = response.json()

        # Verify summary statistics
        assert summary["total_checks"] == 3
        assert summary["healthy_checks"] == 2
        assert summary["unhealthy_checks"] == 1

        assert summary["average_response_time"] == pytest.approx(0.67)

        assert summary["health_percentage"] == pytest.approx(66.67, abs=0.01)


def test_summary_endpoint_empty(client):

    # Get summary without inserting any records
    response = client.get("/summary")

    assert response.status_code == 200

    summary = response.json()

    # Verify empty database summary
    assert summary["total_checks"] == 0
    assert summary["healthy_checks"] == 0
    assert summary["unhealthy_checks"] == 0
    assert summary["average_response_time"] == 0
    assert summary["health_percentage"] == 0



def test_update_endpoint_success(client):
    with patch("main.check_url") as mock_check:
        mock_check.return_value = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 10:00:00",
            "error": None
        }

        # Create record
        response = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        assert response.status_code == 201

        # Extract ID from history because POST doesn't return ID
        history_response = client.get("/history")

        assert history_response.status_code == 200

        records = history_response.json()
        record_id = records[0]["id"]

        # Update record
        response = client.put(
            f"/update/{record_id}",
            json={"response_time": 2.50}
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Record updated successfully!"

        # Verify persistence
        history_response = client.get("/history")

        assert history_response.status_code == 200

        records = history_response.json()

        updated_record = next(
            record for record in records
            if record["id"] == record_id
        )

        assert updated_record["response_time"] == 2.50


def test_update_endpoint_not_found(client):
    response = client.put(
        "/update/9999",
        json={"response_time": 2.50}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Record not found!"


def test_update_endpoint_validation(client):
    with patch("main.check_url") as mock_check:
        mock_check.return_value = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 10:00:00",
            "error": None
        }

        response = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        assert response.status_code == 201

        history_response = client.get("/history")
        assert history_response.status_code == 200

        record_id = history_response.json()[0]["id"]

        # Negative response time
        response = client.put(
            f"/update/{record_id}",
            json={"response_time": -2.5}
        )

        assert response.status_code == 422

        # Verify original record remains unchanged
        response = client.get("/history")

        records = response.json()

        updated_record = next(
            record for record in records
            if record["id"] == record_id
        )

        assert updated_record["response_time"] == 0.45


def test_delete_endpoint_success(client):
    with patch("main.check_url") as mock_check:
        mock_check.return_value = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 10:00:00",
            "error": None
        }

        # Create record
        response = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        assert response.status_code == 201

        history_response = client.get("/history")
        assert history_response.status_code == 200

        record_id = history_response.json()[0]["id"]

        # Delete record
        response = client.delete(f"/delete/{record_id}")
 
        assert response.status_code == 200
        assert response.json()["message"] == "Record deleted successfully!"

        # Verify deletion
        response = client.get("/history")
 
        assert response.status_code == 200

        records = response.json()

        assert not any(
            record["id"] == record_id
            for record in records
        )


def test_delete_endpoint_not_found(client):
    response = client.delete("/delete/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Record not found!"


def test_delete_endpoint_twice(client):
    with patch("main.check_url") as mock_check:
        mock_check.return_value = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 10:00:00",
            "error": None
        }

        response = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        assert response.status_code == 201

        history_response = client.get("/history")
        assert history_response.status_code == 200

        record_id = history_response.json()[0]["id"]

        first_response = client.delete(
            f"/delete/{record_id}"
        )

        assert first_response.status_code == 200

        second_response = client.delete(
            f"/delete/{record_id}"
        )

        assert second_response.status_code == 404
        assert second_response.json()["detail"] == "Record not found!"


def test_check_endpoint_validation(client):
    invalid_payloads = [
        {},
        {"url": ""},
        {"url": "not-a-valid-url"},
        {"url": 123}
    ]

    with patch("main.check_url") as mock_check:

        for payload in invalid_payloads:
            response = client.post(
                "/check",
                json=payload
            )

            assert response.status_code == 422

        mock_check.assert_not_called()

        # Valid URL
        mock_check.return_value = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 10:00:00",
            "error": None
        }

        response = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        assert response.status_code == 201
        mock_check.assert_called_once()


def test_multiple_url_check_success(client):
    with patch("main.check_url") as mock_check:

        mock_check.side_effect = [
            {
                "url": "https://example.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.45,
                "checked_at": "2026-12-09 10:00:00",
                "error": None
            },
            {
                "url": "https://httpbin.org/",
                "status_code": 503,
                "health": "Unhealthy",
                "response_time": 1.25,
                "checked_at": "2026-12-09 10:01:00",
                "error": None
            },
            {
                "url": "https://google.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.30,
                "checked_at": "2026-12-09 10:02:00",
                "error": None
            }
        ]

        response = client.post(
            "/check-multiple",
            json={
                "urls": [
                    "https://example.com",
                    "https://httpbin.org",
                    "https://google.com"
                ]
            }
        )

        # Check your endpoint's configured status code
        assert response.status_code == 201

        results = response.json()
        assert isinstance(results, list)

        assert len(results) == 3

        assert sum(
            item["health"] == "Healthy"
            for item in results
        ) == 2

        assert sum(
            item["health"] == "Unhealthy"
            for item in results
        ) == 1

        assert mock_check.call_count == 3

        # Verify database persistence
        response = client.get("/history")

        assert response.status_code == 200

        records = response.json()

        assert len(records) == 3

        assert sum(
            record["health"] == "Healthy"
            for record in records
        ) == 2

        assert sum(
            record["health"] == "Unhealthy"
            for record in records
        ) == 1


def test_multiple_url_validation(client):
    invalid_payloads = [
        {"urls": []},
        {"urls": [f"https://example{i}.com" for i in range(11)]},
        {},
        {"urls": "https://example.com"},
        {"urls": ["not-a-valid-url"]}
    ]

    with patch("main.check_url") as mock_check:

        for payload in invalid_payloads:
            response = client.post(
                "/check-multiple",
                json=payload
            )

            assert response.status_code == 422

        mock_check.assert_not_called()

        # One valid URL
        mock_check.return_value = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 10:00:00",
            "error": None
        }

        response = client.post(
            "/check-multiple",
            json={"urls": ["https://example.com"]}
        )

        assert response.status_code == 201

        mock_check.assert_called_once()

def test_check_database_error(client):
    with patch("main.check_url") as mock_check:
        mock_check.return_value = {
            "url": "https://example.com/",
            "status_code": 200,
            "health": "Healthy",
            "response_time": 0.45,
            "checked_at": "2026-12-09 10:00:00",
            "error": None
        }

        with patch(
            "sqlalchemy.orm.Session.commit",
            side_effect=SQLAlchemyError("Database failure")
        ), patch(
            "sqlalchemy.orm.Session.rollback"
        ) as mock_rollback:

            response = client.post(
                "/check",
                json={"url": "https://example.com"}
            )

            assert response.status_code == 500
            assert response.json()["detail"] == (
                "Unable to save health check. Please try again."
            )

            mock_rollback.assert_called()
            history_response = client.get("/history")

            assert history_response.status_code == 200
            assert history_response.json() == []

def test_check_multiple_database_error(client):
    with patch("main.check_url") as mock_check:
        mock_check.side_effect = [
            {
                "url": "https://example.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.45,
                "checked_at": "2026-12-09 10:00:00",
                "error": None
            },
            {
                "url": "https://google.com/",
                "status_code": 200,
                "health": "Healthy",
                "response_time": 0.30,
                "checked_at": "2026-12-09 10:01:00",
                "error": None
            }
        ]

        with patch(
            "sqlalchemy.orm.Session.commit",
            side_effect=SQLAlchemyError("Database failure")
        ), patch(
            "sqlalchemy.orm.Session.rollback"
        ) as mock_rollback:

            response = client.post(
                "/check-multiple",
                json={
                    "urls": [
                        "https://example.com",
                        "https://google.com"
                    ]
                }
            )

            assert response.status_code == 500
            assert response.json()["detail"] == (
                "Unable to save health check records. Please try again."
            )

            mock_rollback.assert_called()

            # Verify that no records were saved
            history_response = client.get("/history")

            assert history_response.status_code == 200
            assert history_response.json() == []
def test_unexpected_error_handling(client):
    with patch("main.check_url") as mock_check:
        mock_check.side_effect = RuntimeError(
            "Internal test error"
        )

        response = client.post(
            "/check",
            json={"url": "https://example.com"}
        )

        assert response.status_code == 500

        assert "Internal test error" not in response.text
        assert "Traceback" not in response.text
