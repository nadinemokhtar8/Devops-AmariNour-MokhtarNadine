"""
Unit tests for the Incident model.
"""
from app.models import Incident


class TestIncidentModel:

    def test_model_constants(self):
        """Priority and status constants are correctly defined."""
        assert Incident.PRIORITY_LOW == "low"
        assert Incident.PRIORITY_MEDIUM == "medium"
        assert Incident.PRIORITY_HIGH == "high"
        assert Incident.PRIORITY_CRITICAL == "critical"

        assert Incident.STATUS_OPEN == "open"
        assert Incident.STATUS_IN_PROGRESS == "in_progress"
        assert Incident.STATUS_RESOLVED == "resolved"
        assert Incident.STATUS_CLOSED == "closed"

    def test_priority_choices(self):
        assert set(Incident.PRIORITY_CHOICES) == {"low", "medium", "high", "critical"}

    def test_status_choices(self):
        assert set(Incident.STATUS_CHOICES) == {"open", "in_progress", "resolved", "closed"}

    def test_to_dict_keys(self, sample_incident):
        """to_dict() returns all expected fields."""
        d = sample_incident.to_dict()
        expected_keys = {
            "id", "title", "description", "service",
            "priority", "status", "reported_by",
            "created_at", "updated_at",
        }
        assert expected_keys == set(d.keys())

    def test_to_dict_values(self, sample_incident):
        d = sample_incident.to_dict()
        assert d["title"] == "Panne serveur mail"
        assert d["priority"] == "high"
        assert d["status"] == "open"
        assert d["service"] == "Messagerie"

    def test_repr(self, sample_incident):
        assert str(sample_incident.id) in repr(sample_incident)
        assert "Panne serveur mail" in repr(sample_incident)

    def test_default_status_is_open(self, app, db):
        """A new incident has status 'open' by default."""
        from app.models import Incident
        inc = Incident(
            title="Test",
            description="Test desc",
            service="IT",
            reported_by="Bob",
        )
        db.session.add(inc)
        db.session.commit()
        assert inc.status == "open"

    def test_default_priority_is_medium(self, app, db):
        """A new incident has priority 'medium' by default."""
        from app.models import Incident
        inc = Incident(
            title="Test2",
            description="Test desc2",
            service="Réseau",
            reported_by="Charlie",
        )
        db.session.add(inc)
        db.session.commit()
        assert inc.priority == "medium"
