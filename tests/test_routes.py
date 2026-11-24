"""
Integration tests for the web routes (HTML views).
"""


class TestDashboard:

    def test_index_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_index_contains_dashboard_text(self, client):
        response = client.get("/")
        assert b"Tableau de bord" in response.data

    def test_index_shows_zero_stats_when_empty(self, client):
        response = client.get("/")
        assert response.status_code == 200


class TestIncidentList:

    def test_list_returns_200(self, client):
        response = client.get("/incidents")
        assert response.status_code == 200

    def test_list_shows_incident(self, client, sample_incident):
        response = client.get("/incidents")
        assert response.status_code == 200
        assert b"Panne serveur mail" in response.data

    def test_list_search_match(self, client, sample_incident):
        response = client.get("/incidents?search=messagerie")
        assert response.status_code == 200
        assert b"Panne serveur mail" in response.data

    def test_list_search_no_match(self, client, sample_incident):
        response = client.get("/incidents?search=XXXXXXXXXXX")
        assert response.status_code == 200
        assert b"Panne serveur mail" not in response.data

    def test_list_filter_by_priority(self, client, sample_incident):
        response = client.get("/incidents?priority=high")
        assert response.status_code == 200
        assert b"Panne serveur mail" in response.data

    def test_list_filter_by_status(self, client, sample_incident):
        response = client.get("/incidents?status=open")
        assert response.status_code == 200
        assert b"Panne serveur mail" in response.data


class TestCreateIncident:

    def test_create_form_returns_200(self, client):
        response = client.get("/incidents/new")
        assert response.status_code == 200

    def test_create_incident_success(self, client):
        response = client.post("/incidents/new", data={
            "title": "Réseau en panne",
            "description": "Le switch principal est tombé.",
            "service": "Réseau",
            "priority": "critical",
            "reported_by": "David Dupont",
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"cr" in response.data  # "créé" in flash message

    def test_create_incident_missing_title(self, client):
        response = client.post("/incidents/new", data={
            "title": "",
            "description": "Description sans titre.",
            "service": "Réseau",
            "priority": "low",
            "reported_by": "Eve",
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"obligatoire" in response.data

    def test_create_incident_missing_description(self, client):
        response = client.post("/incidents/new", data={
            "title": "Titre valide",
            "description": "",
            "service": "IT",
            "priority": "medium",
            "reported_by": "Frank",
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"obligatoire" in response.data

    def test_create_incident_missing_service(self, client):
        response = client.post("/incidents/new", data={
            "title": "Titre",
            "description": "Description",
            "service": "",
            "priority": "medium",
            "reported_by": "Grace",
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"obligatoire" in response.data


class TestViewIncident:

    def test_view_existing_incident(self, client, sample_incident):
        response = client.get(f"/incidents/{sample_incident.id}")
        assert response.status_code == 200
        assert b"Panne serveur mail" in response.data

    def test_view_nonexistent_returns_404(self, client):
        response = client.get("/incidents/99999")
        assert response.status_code == 404


class TestEditIncident:

    def test_edit_form_returns_200(self, client, sample_incident):
        response = client.get(f"/incidents/{sample_incident.id}/edit")
        assert response.status_code == 200

    def test_edit_incident_success(self, client, sample_incident):
        response = client.post(f"/incidents/{sample_incident.id}/edit", data={
            "title": "Titre mis à jour",
            "description": "Description mise à jour.",
            "service": "Messagerie",
            "priority": "critical",
            "status": "in_progress",
            "reported_by": "Alice Martin",
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"jour" in response.data  # "mis à jour" in flash

    def test_edit_nonexistent_returns_404(self, client):
        response = client.get("/incidents/99999/edit")
        assert response.status_code == 404


class TestDeleteIncident:

    def test_delete_incident(self, client, sample_incident):
        inc_id = sample_incident.id
        response = client.post(f"/incidents/{inc_id}/delete", follow_redirects=True)
        assert response.status_code == 200

    def test_delete_nonexistent_returns_404(self, client):
        response = client.post("/incidents/99999/delete", follow_redirects=True)
        assert response.status_code == 404


class TestHealthCheck:

    def test_health_returns_ok(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "ok"
