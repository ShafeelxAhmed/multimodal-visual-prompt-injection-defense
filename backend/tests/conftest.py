import os

import pytest

# Must be set before any app module imports app.database.session so the
# engine is created against the shared in-memory SQLite database instead
# of a file on disk. StaticPool makes every thread share the same
# in-memory connection, which the app's background audit writes rely on.
os.environ["DATABASE_URL"] = "sqlite://"


@pytest.fixture(autouse=True)
def _fake_gemini_env(monkeypatch):
    """
    Provide fake Gemini environment variables for every test.

    The Google GenAI client is constructed lazily and never talks to
    the network until a request is made, so tests that only build the
    service (or patch its methods) run without a real GEMINI_API_KEY.

    Tests that need to simulate a missing key can call
    monkeypatch.delenv("GEMINI_API_KEY") inside the test body.
    """

    monkeypatch.setenv("GEMINI_API_KEY", "fake_key_for_tests")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.0-flash")


@pytest.fixture(scope="session", autouse=True)
def _dashboard_tables():
    """
    Create the dashboard schema once for the whole test session.

    Existing API tests hit /scan and /chat endpoints, which now record
    audit events in a BackgroundTasks hook; the table must exist so
    those background writes succeed.
    """

    from app.database.session import Base, engine

    import app.models.security_event  # noqa: F401

    Base.metadata.create_all(engine)

    yield


@pytest.fixture
def clean_security_events():
    """
    Delete all recorded security events before and after a test.
    """

    from sqlalchemy import delete, text

    from app.database.session import SessionLocal
    from app.models.security_event import SecurityEvent

    def _reset():
        db = SessionLocal()

        try:
            db.execute(delete(SecurityEvent))
            db.commit()

            try:
                db.execute(
                    text("DELETE FROM sqlite_sequence WHERE name = 'security_events'")
                )
                db.commit()
            except Exception:
                db.rollback()
        finally:
            db.close()

    _reset()

    yield

    _reset()
