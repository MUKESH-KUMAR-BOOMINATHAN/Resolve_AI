import pytest

from Backend.ai_analyzer import validate_ai_result
from Backend.ai_analyzer import parse_gemini_json

@pytest.mark.parametrize("invalid_input", [
    "category",
    123,
    None,
    [],
    True
])
def test_rejects_non_dictionary(invalid_input):
    with pytest.raises(
        ValueError,
        match="AI result must be a JSON object."
    ):
        validate_ai_result(invalid_input)

@pytest.fixture
def valid_result():
    return {
        "category": "Network",
        "priority": "High",
        "root_cause": "DNS failure",
        "resolution": "Restart DNS service",
        "status": "Open"
    }

def test_accepts_valid_result(valid_result):
    result = validate_ai_result(valid_result)

    assert result == valid_result

@pytest.mark.parametrize("field", [
    "category",
    "priority",
    "root_cause",
    "resolution",
    "status"
])
def test_rejects_missing_field(valid_result, field):
    del valid_result[field]

    with pytest.raises(
        ValueError,
        match=f"Gemini response missing field: {field}"
    ):
        validate_ai_result(valid_result)

def test_ai_cannot_close_ticket(valid_result):
    valid_result["status"] = "Closed"

    result = validate_ai_result(valid_result)

    assert result["status"] == "Open"

@pytest.mark.parametrize("priority", [
    "Low", "Medium", "High", "Critical"
])
def test_accepts_valid_priority(valid_result, priority):
    valid_result["priority"] = priority

    result = validate_ai_result(valid_result)

    assert result["priority"] == priority


@pytest.mark.parametrize("priority", [
    "critical", "Urgent", "HIGH", "Unknown"
])
def test_rejects_invalid_priority(valid_result, priority):
    valid_result["priority"] = priority

    with pytest.raises(ValueError, match="Invalid priority"):
        validate_ai_result(valid_result)

@pytest.mark.parametrize("value", [None, "", "   "])
def test_rejects_invalid_root_cause(valid_result, value):
    valid_result["root_cause"] = value

    with pytest.raises(ValueError):
        validate_ai_result(valid_result)

@pytest.mark.parametrize("response", [
    '{"category": "Network"}',
    '```json\n{"category": "Network"}\n```',
    '```\n{"category": "Network"}\n```',
    'Here is the result: {"category": "Network"}'
])
def test_parses_json_response(response):
    result = parse_gemini_json(response)

    assert result == {"category": "Network"}


@pytest.mark.parametrize("response", [
    "",
    None,
    "Invalid response",
    '{"category": }',
    "[]"
])
def test_rejects_invalid_json(response):
    with pytest.raises(ValueError):
        parse_gemini_json(response)