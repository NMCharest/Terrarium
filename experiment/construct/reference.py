"""Reference implementation of the process_records construct.

Implements construct/SPECIFICATION.md exactly. Used only for apparatus
self-validation (IR-6); never shown to the generator model.
"""

import math

_REQUIRED_KEYS = {"id", "value", "unit"}
_UNIT_FACTORS = {"mg": 1.0, "g": 1000.0}


def _parse_value(value):
    """Return (number, None) or (None, reason_code) per SPECIFICATION.md section 4."""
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
    """Return (normalized_id, value_mg, None) or (None, None, reason_code)."""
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
        # Overflow rule [ADJ-b]: value defect detected post-conversion.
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
