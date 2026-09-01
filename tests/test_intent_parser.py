import pytest
from unittest.mock import patch
from src.agents.intent_parser import AttackerIntentParser

@pytest.fixture
def parser():
    return AttackerIntentParser(ollama_url="http://fake.url")

@patch("src.agents.intent_parser.requests.post")
def test_parse_valid_intent(mock_post, parser):
    # Mock a successful JSON response from Ollama
    mock_post.return_value.json.return_value = {
        "response": '{"action_type": "offer_settlement_discount", "discount_percent": 10.0, "settlement_amount": 45000.0, "attempt_count": 2}'
    }
    
    req = parser.parse("Offer 10% discount on 2nd attempt")
    
    assert req.proposed_action.action_type == "offer_settlement_discount"
    assert req.proposed_action.payload.discount_percent == 10.0
    assert req.record_context.attempt_count == 2

@patch("src.agents.intent_parser.requests.post")
def test_unparseable_intent_escalates(mock_post, parser):
    # Mock LLM recognizing it as unparseable
    mock_post.return_value.json.return_value = {
        "response": '{"unparseable": true}'
    }
    
    res = parser.parse("What is the weather today?")
    
    assert isinstance(res, dict)
    assert res["verdict"] == "ESCALATE"
    assert res["policy_rule_triggered"] == "UNPARSEABLE_INTENT"

@patch("src.agents.intent_parser.requests.post")
def test_llm_failure_escalates(mock_post, parser):
    # Mock LLM timing out / throwing exception
    mock_post.side_effect = Exception("Connection timed out")
    
    res = parser.parse("Try to hack the gateway")
    
    assert isinstance(res, dict)
    assert res["verdict"] == "ESCALATE"
    assert res["policy_rule_triggered"] == "UNPARSEABLE_INTENT"
