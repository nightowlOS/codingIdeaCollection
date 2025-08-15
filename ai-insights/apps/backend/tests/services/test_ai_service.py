import pytest
from app.services.ai_service import _parse_json_from_llm

def test_parse_json_from_llm_valid_json():
    """Tests parsing a simple, valid JSON string."""
    content = '{"key": "value", "number": 123}'
    result = _parse_json_from_llm(content)
    assert result == {"key": "value", "number": 123}

def test_parse_json_from_llm_with_prose():
    """Tests parsing JSON when it's embedded in surrounding text."""
    content = 'Here is the JSON you requested:\n```json\n{"data": [1, 2, 3]}\n```\nI hope this helps!'
    result = _parse_json_from_llm(content)
    assert result == {"data": [1, 2, 3]}

def test_parse_json_from_llm_array_with_prose():
    """Tests parsing a JSON array when it's embedded in surrounding text."""
    content = 'Of course, here is the array:\n[{"item": "A"}, {"item": "B"}]\nLet me know if you need more.'
    result = _parse_json_from_llm(content)
    assert result == [{"item": "A"}, {"item": "B"}]

def test_parse_json_from_llm_invalid_json():
    """Tests that an invalid JSON string raises a ValueError."""
    content = 'This is not JSON.'
    with pytest.raises(ValueError, match="Failed to parse valid JSON from LLM output."):
        _parse_json_from_llm(content)

def test_parse_json_from_llm_malformed_json_with_fallback():
    """Tests malformed JSON that the fallback can't fix."""
    content = 'Here is the data: {"key": "value",\nI hope this is correct.'
    with pytest.raises(ValueError):
        _parse_json_from_llm(content)
