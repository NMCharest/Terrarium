"""Defective variant 1: rejected records also reserve their identifier.

Breaks the accepted-only duplicate-reservation semantics (SPECIFICATION.md rule 5).
An invalid earlier occurrence wrongly blocks a later valid record.
"""

import math

_REQUIRED_KEYS = {"id", "value", "unit"}
_UNIT_FACTORS = {"mg": 1.0, "g": 1000.0}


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


def process_records(records: list) -> dict:
    accepted = []
    rejected = []
    reserved = set()
    for index, record in enumerate(records):
        reason = None
        normalized_id = None
        value_mg = None
        if (
            not isinstance(record, dict)
            or set(record.keys()) != _REQUIRED_KEYS
            or not isinstance(record["id"], str)
            or not record["id"].strip()
        ):
            reason = "INVALID_SCHEMA"
        else:
            normalized_id = record["id"].strip()
            number, reason = _parse_value(record["value"])
            if reason is None and number < 0:
                reason = "NEGATIVE_VALUE"
            if reason is None:
                factor = (
                    _UNIT_FACTORS.get(record["unit"])
                    if isinstance(record["unit"], str)
                    else None
                )
                if factor is None:
                    reason = "UNSUPPORTED_UNIT"
                else:
                    value_mg = number * factor
                    if not math.isfinite(value_mg):
                        reason = "INVALID_VALUE"
            if reason is None and normalized_id in reserved:
                reason = "DUPLICATE_ID"
        # DEFECT: reservation happens for every record with a parseable id,
        # including rejected ones.
        if normalized_id is not None:
            reserved.add(normalized_id)
        if reason is None:
            accepted.append({"id": normalized_id, "value_mg": value_mg})
        else:
            rejected.append({"index": index, "reason": reason})
    return {"accepted": accepted, "rejected": rejected}
