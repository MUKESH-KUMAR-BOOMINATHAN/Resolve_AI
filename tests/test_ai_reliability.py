from unittest.mock import Mock

from Backend import ai_analyzer


def test_gemini_client_is_cached(monkeypatch):
    ai_analyzer.get_gemini_client.cache_clear()

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    mock_client = Mock()

    monkeypatch.setattr(
        ai_analyzer.genai,
        "Client",
        mock_client
    )

    try:
        client1 = ai_analyzer.get_gemini_client()
        client2 = ai_analyzer.get_gemini_client()

        assert client1 is client2
        assert mock_client.call_count == 1

    finally:
        ai_analyzer.get_gemini_client.cache_clear()

def test_fallback_when_gemini_fails(monkeypatch):
    mock_client = Mock()

    mock_client.models.generate_content.side_effect = (
        RuntimeError("Gemini service unavailable")
    )

    monkeypatch.setattr(
        ai_analyzer,
        "get_gemini_client",
        lambda: mock_client
    )

    incident = {
        "title": "Network connection failure",
        "description": "All users unable to access internet"
    }

    result = ai_analyzer.analyze_with_ai(incident)

    assert result["category"] == "Network"
    assert result["priority"] == "Critical"
    assert result["status"] == "Open"
    assert result["root_cause"]
    assert result["resolution"]