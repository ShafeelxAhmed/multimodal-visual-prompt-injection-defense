import pytest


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
