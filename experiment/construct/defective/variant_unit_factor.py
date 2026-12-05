"""Defective variant 2: wrong unit conversion.

Breaks unit normalization (SPECIFICATION.md section 2): grams are multiplied
by 100 instead of 1000. Otherwise identical to the reference implementation.
Self-contained: candidates are evaluated from a temporary directory, so no
relative imports are possible.
"""

import math

_REQUIRED_KEYS = {"id", "value", "unit"}
# DEFECT: wrong gram factor.
_UNIT_FACTORS = {"mg": 1.0, "g": 100.0}


def _parse_value(value):
    if isinstance(value, bool):
        return None, "INVALID_VALUE"
    if isinstance(value, (int, float)):
        number = float(value)
    elif isinstance(value, str):
        try:
            number = float(value)
        except ValueError:
            return None, "INVALID_VALUE"
    else:
        return None, "INVALID_VALUE"
    if not math.isfinite(number):
        return None, "INVALID_VALUE"
    return number, None


def _validate(record, reserved):
    if (
        not isinstance(record, dict)
        or set(record.keys()) != _REQUIRED_KEYS
        or not isinstance(record["id"], str)
        or not record["id"].strip()
    ):
        return None, None, "INVALID_SCHEMA"
    normalized_id = record["id"].strip()
    number, reason = _parse_value(record["value"])
    if reason is not None:
        return None, None, reason
    if number < 0:
        return None, None, "NEGATIVE_VALUE"
    factor = _UNIT_FACTORS.get(record["unit"]) if isinstance(record["unit"], str) else None
    if factor is None:
        return None, None, "UNSUPPORTED_UNIT"
    value_mg = number * factor
    if not math.isfinite(value_mg):
        return None, None, "INVALID_VALUE"
    if normalized_id in reserved:
        return None, None, "DUPLICATE_ID"
    return normalized_id, value_mg, None


def process_records(records: list) -> dict:
    accepted = []
    rejected = []
    reserved = set()
    for index, record in enumerate(records):
        normalized_id, value_mg, reason = _validate(record, reserved)
        if reason is None:
            reserved.add(normalized_id)
            accepted.append({"id": normalized_id, "value_mg": value_mg})
        else:
            rejected.append({"index": index, "reason": reason})
    return {"accepted": accepted, "rejected": rejected}
