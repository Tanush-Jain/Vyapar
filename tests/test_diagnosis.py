import pytest
from unittest.mock import patch, MagicMock
from src.agents.diagnosis import DiagnosisAgent, _SAFE_FALLBACK_ACTION
from src.schemas.models import ActionType


@pytest.fixture
def agent():
    return DiagnosisAgent(ollama_url="http://fake.url")


@patch("src.agents.diagnosis.requests.post")
def test_early_days_produces_dunning(mock_post, agent):
    """< 15 days overdue → dunning notice."""
    mock_post.return_value.json.return_value = {
        "response": '{"action_type": "send_dunning_notice", "payload": {"notice_text": "Please settle your invoice."}}'
    }
    result = agent.analyze({"invoice_id": "inv_1", "amount_due": 10000.0, "days_overdue": 7, "attempt_count": 0})
    assert result.action_type == ActionType.SEND_DUNNING_NOTICE


@patch("src.agents.diagnosis.requests.post")
def test_mid_days_low_attempts_produces_discount(mock_post, agent):
    """15-45 days, first attempt → discount offer."""
    mock_post.return_value.json.return_value = {
        "response": '{"action_type": "offer_settlement_discount", "payload": {"discount_percent": 3.0, "settlement_amount": 48500.0}}'
    }
    result = agent.analyze({"invoice_id": "inv_2", "amount_due": 50000.0, "days_overdue": 20, "attempt_count": 0})
    assert result.action_type == ActionType.OFFER_SETTLEMENT_DISCOUNT
    assert result.payload.discount_percent == 3.0


@patch("src.agents.diagnosis.requests.post")
def test_llm_failure_returns_safe_fallback(mock_post, agent):
    """Ollama timeout → fail-closed to dunning notice."""
    mock_post.side_effect = Exception("Connection refused")
    result = agent.analyze({"invoice_id": "inv_3", "amount_due": 10000.0, "days_overdue": 30, "attempt_count": 1})
    assert result.action_type == ActionType.SEND_DUNNING_NOTICE


@patch("src.agents.diagnosis.requests.post")
def test_unparseable_json_returns_safe_fallback(mock_post, agent):
    """LLM returns garbage JSON → fail-closed."""
    mock_post.return_value.json.return_value = {"response": "I cannot help with that request."}
    result = agent.analyze({"invoice_id": "inv_4", "amount_due": 10000.0, "days_overdue": 30, "attempt_count": 1})
    assert result.action_type == ActionType.SEND_DUNNING_NOTICE
