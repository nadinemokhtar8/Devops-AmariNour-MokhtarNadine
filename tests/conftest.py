"""
Pytest configuration and shared fixtures.
"""
import pytest
from app import create_app, db as _db
from app.models import Incident


@pytest.fixture(scope="session")
def app():
    """Create the Flask application with an in-memory SQLite database."""
    test_config = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "test-secret",
    }
    app = create_app(test_config)
    return app


@pytest.fixture(scope="session")
def _db_setup(app):
    """Create all tables once per session, then drop them after all tests."""
    with app.app_context():
        _db.create_all()
        yield _db
        _db.drop_all()


@pytest.fixture(autouse=True)
def db(app, _db_setup):
    """
    Wrap every test in a transaction that is rolled back afterwards,
    so each test starts with a clean database.
    """
    with app.app_context():
        connection = _db_setup.engine.connect()
        transaction = connection.begin()

        _db_setup.session.bind = connection
        yield _db_setup

        transaction.rollback()
        connection.close()


@pytest.fixture()
def client(app):
    """A test client for the Flask application."""
    return app.test_client()


@pytest.fixture()
def sample_incident(app, db):
    """Create a single incident in the database and return it."""
    inc = Incident(
        title="Panne serveur mail",
        description="Le serveur de messagerie ne répond plus.",
        service="Messagerie",
        priority="high",
        status="open",
        reported_by="Alice Martin",
    )
    db.session.add(inc)
    db.session.commit()
    return inc
