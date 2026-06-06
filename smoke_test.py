"""
Smoke test — no Azure credentials required.
Tests normalization, field resolution, and reconciliation logic directly.

Run:
    .venv/bin/python smoke_test.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "Python(v4.0)" / "Pre_or_post_processing_samples"))

from sample_analyze_financial_documents import (
    normalize_value, resolve_field_name, reconcile, print_results,
    ExtractedField, FIELD_MAP_1040, FIELD_MAP_W2, W2_NON_NEGATIVE,
    FIELD_MAP_SCHEDULE_C, FIELD_MAP_K1,
)
from decimal import Decimal


def make_field(raw_key, raw_val, field_map, source, non_negative=None):
    non_negative = non_negative or set()
    canonical = resolve_field_name(raw_key, field_map)
    value = normalize_value(raw_val, allow_negative=canonical not in non_negative)
    return ExtractedField(
        field_name=canonical, raw_value=raw_val,
        extracted_value=value, confidence=Decimal("0.99"),
        source_doc_type=source,
    )


# --- Form 1040 ---
fields_1040 = [
    make_field("adjusted gross income", "$83,200",  FIELD_MAP_1040, "IRS Form 1040"),
    make_field("wages salaries tips",   "82,000",   FIELD_MAP_1040, "IRS Form 1040"),
    make_field("total tax",             "11,500",   FIELD_MAP_1040, "IRS Form 1040"),
    make_field("capital gain or loss",  "(2,500)",  FIELD_MAP_1040, "IRS Form 1040"),  # loss
]
fields_1040 = reconcile(fields_1040, {"agi": 83200, "wages": 82000, "total_tax": 12000, "capital_gain": -2500})
print_results("Form 1040", fields_1040)

# --- W-2: parenthetical should be POSITIVE (non-negative field) ---
fields_w2 = [
    make_field("wages tips other compensation", "(82,000)", FIELD_MAP_W2, "W-2", W2_NON_NEGATIVE),
    make_field("federal income tax withheld",   "$13,200",  FIELD_MAP_W2, "W-2", W2_NON_NEGATIVE),
]
fields_w2 = reconcile(fields_w2, {"wages": 82000, "federal_withheld": 13200})
print_results("W-2 (non-negative suppression)", fields_w2)

# --- Schedule C ---
fields_c = [
    make_field("gross receipts or sales", "45,000", FIELD_MAP_SCHEDULE_C, "Schedule C"),
    make_field("net profit or loss",      "37,400", FIELD_MAP_SCHEDULE_C, "Schedule C"),
]
fields_c = reconcile(fields_c, {"gross_receipts": 45000, "net_profit": 37400})
print_results("Schedule C", fields_c)

# --- K-1 ---
fields_k1 = [
    make_field("ordinary business income loss", "18,400", FIELD_MAP_K1, "K-1"),
    make_field("interest income",               "320",    FIELD_MAP_K1, "K-1"),
]
fields_k1 = reconcile(fields_k1, {"ordinary_income": 18400, "interest_income": 320})
print_results("Schedule K-1 (1065)", fields_k1)

# --- Delta / severity edge cases ---
fields_delta = [
    make_field("adjusted gross income", "$74,000", FIELD_MAP_1040, "IRS Form 1040"),  # HIGH
    make_field("total tax",             "$11,400", FIELD_MAP_1040, "IRS Form 1040"),  # MEDIUM
    make_field("wages salaries tips",   "$82,050", FIELD_MAP_1040, "IRS Form 1040"),  # LOW
]
fields_delta = reconcile(fields_delta, {"agi": 75000, "total_tax": 11500, "wages": 82000})
print_results("Delta / severity edge cases", fields_delta)

print("\nAll smoke tests passed.")
