import time
import pytest
from src.audit.log import AuditLog, AuditEntry


@pytest.fixture
def log():
    """In-memory DB — no file I/O, fully isolated between tests."""
    return AuditLog(db_path=":memory:")


def _make_entry(**kwargs) -> AuditEntry:
    defaults = dict(
        invoice_id="inv_test",
        proposed_action_type="offer_settlement_discount",
        proposed_action_payload='{"discount_percent": 5.0}',
        verdict="BLOCK",
        reason="MAX_DISCOUNT_EXCEEDED",
        policy_rule_triggered="MAX_DISCOUNT_EXCEEDED",
        full_request="{}",
        full_response="{}",
        timestamp=time.time(),
    )
    return AuditEntry(**{**defaults, **kwargs})


def test_insert_and_retrieve(log):
    entry = _make_entry(invoice_id="inv_001", verdict="ALLOW")
    log.insert(entry)
    rows = log.get_all()
    assert len(rows) == 1
    assert rows[0]["invoice_id"] == "inv_001"
    assert rows[0]["verdict"] == "ALLOW"


def test_multiple_inserts_ordered_newest_first(log):
    log.insert(_make_entry(invoice_id="inv_A", timestamp=1000.0))
    log.insert(_make_entry(invoice_id="inv_B", timestamp=2000.0))
    rows = log.get_all()
    assert rows[0]["invoice_id"] == "inv_B"  # newest first
    assert rows[1]["invoice_id"] == "inv_A"


def test_filter_by_verdict(log):
    log.insert(_make_entry(verdict="BLOCK"))
    log.insert(_make_entry(verdict="ALLOW"))
    log.insert(_make_entry(verdict="BLOCK"))
    blocks = log.get_by_verdict("BLOCK")
    assert len(blocks) == 2
    assert all(r["verdict"] == "BLOCK" for r in blocks)


def test_rows_are_append_only(log):
    """No UPDATE or DELETE methods exist on the class — immutability by design."""
    assert not hasattr(log, "update")
    assert not hasattr(log, "delete")
