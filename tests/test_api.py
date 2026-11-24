"""
Integration tests for the REST API endpoints.
"""
import json


class TestAPIList:

    def test_api_list_empty(self, client):
        response = client.get("/api/incidents")
        assert response.status_code == 200
        assert response.get_json() == []

    def test_api_list_returns_incidents(self, client, sample_incident):
        response = client.get("/api/incidents")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]["title"] == "Panne serveur mail"


class TestAPICreate:

    def test_api_create_success(self, client):
        payload = {
            "title": "API Test Incident",
            "description": "Created via API",
            "service": "API",
            "reported_by": "TestUser",
            "priority": "low",
        }
        response = client.post(
            "/api/incidents",
            data=json.dumps(payload),
            content_type="application/json",
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data["title"] == "API Test Incident"
        assert data["status"] == "open"
        assert "id" in data

    def test_api_create_missing_field(self, client):
        payload = {"title": "No description", "service": "X", "reported_by": "Y"}
        response = client.post(
            "/api/incidents",
            data=json.dumps(payload),
            content_type="application/json",
        )
        assert response.status_code == 400
        assert "error" in response.get_json()

    def test_api_create_no_body(self, client):
        response = client.post("/api/incidents", content_type="application/json")
        assert response.status_code == 400

    def test_api_create_invalid_priority(self, client):
        payload = {
            "title": "Bad priority",
            "description": "desc",
            "service": "X",
            "reported_by": "Y",
            "priority": "ULTRA",
        }
        response = client.post(
            "/api/incidents",
            data=json.dumps(payload),
            content_type="application/json",
        )
        assert response.status_code == 400


class TestAPIGet:

    def test_api_get_existing(self, client, sample_incident):
        response = client.get(f"/api/incidents/{sample_incident.id}")
        assert response.status_code == 200
        data = response.get_json()
        assert data["id"] == sample_incident.id

    def test_api_get_nonexistent(self, client):
        response = client.get("/api/incidents/99999")
        assert response.status_code == 404


class TestAPIUpdate:

    def test_api_update_status(self, client, sample_incident):
        payload = {"status": "resolved"}
        response = client.put(
            f"/api/incidents/{sample_incident.id}",
            data=json.dumps(payload),
            content_type="application/json",
        )
        assert response.status_code == 200
        assert response.get_json()["status"] == "resolved"

    def test_api_update_invalid_status(self, client, sample_incident):
        payload = {"status": "INVALID"}
        response = client.put(
            f"/api/incidents/{sample_incident.id}",
            data=json.dumps(payload),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_api_update_nonexistent(self, client):
        response = client.put(
            "/api/incidents/99999",
            data=json.dumps({"title": "x"}),
            content_type="application/json",
        )
        assert response.status_code == 404


class TestAPIDelete:

    def test_api_delete_existing(self, client, sample_incident):
        inc_id = sample_incident.id
        response = client.delete(f"/api/incidents/{inc_id}")
        assert response.status_code == 200
        assert "deleted" in response.get_json()["message"]

    def test_api_delete_nonexistent(self, client):
        response = client.delete("/api/incidents/99999")
        assert response.status_code == 404
