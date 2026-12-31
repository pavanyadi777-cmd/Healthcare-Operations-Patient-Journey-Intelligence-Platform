import pandas as pd
from src.dq.checks import split_numeric_column
from src.dq.quarantine import QuarantineManager
from src.etl.incidents import replay_payments_idempotent


def test_replay_payments_is_idempotent(tmp_path):
    qm = QuarantineManager(tmp_path)
    base = pd.DataFrame({"transaction_ref": ["TX1"], "amount": ["100"]})
    replay = pd.DataFrame({"transaction_ref": ["TX1", "TX2"], "amount": ["100", "200"]})
    merged = replay_payments_idempotent(base, replay, qm)
    assert list(merged["transaction_ref"]) == ["TX1", "TX2"]


def test_split_numeric_quarantines_bad_amounts():
    df = pd.DataFrame({"bill_id": ["B1", "B2"], "total_amount": ["500.00", "INVALID"]})
    valid, bad, _ = split_numeric_column(df, "total_amount")
    assert list(valid["bill_id"]) == ["B1"]
    assert list(bad["bill_id"]) == ["B2"]
