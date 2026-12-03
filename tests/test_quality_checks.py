import pandas as pd

from logistics_analytics.quality_checks import (
    blank_key_count,
    duplicate_key_count,
    foreign_key_orphan_count,
    multiple_delivery_load_count,
)


def test_duplicate_key_count_counts_all_rows_in_duplicate_groups():
    frame = pd.DataFrame({"key": ["A", "B", "A", "C", "B", None]})
    assert duplicate_key_count(frame, ["key"]) == 4


def test_blank_key_count_counts_rows_with_missing_key_component():
    frame = pd.DataFrame({"a": ["A", None, "C"], "b": [1, 2, None]})
    assert blank_key_count(frame, ["a", "b"]) == 2


def test_foreign_key_orphan_count_ignores_blank_child_keys():
    child = pd.DataFrame({"customer_id": ["C1", "C2", None, "C1 "]})
    parent = pd.DataFrame({"customer_id": ["C1"]})
    assert foreign_key_orphan_count(child, "customer_id", parent, "customer_id") == 1


def test_multiple_delivery_load_count_is_case_insensitive():
    events = pd.DataFrame(
        {
            "load_id": ["L1", "L1", "L2", "L3", "L3"],
            "event_type": ["Delivery", "delivery", "Pickup", "Delivery", "Arrival"],
        }
    )
    assert multiple_delivery_load_count(events) == 1
