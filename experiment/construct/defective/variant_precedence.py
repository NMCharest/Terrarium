"""Defective variant 3: wrong error precedence.

Breaks SPECIFICATION.md section 3: checks the unit before the value sign, so a
record that is both negative and has an unsupported unit is rejected as
UNSUPPORTED_UNIT instead of NEGATIVE_VALUE. Also omits id normalization
(no whitespace strip), breaking [ADJ-a].
"""

import math

_REQUIRED_KEYS = {"id", "value", "unit"}
_UNIT_FACTORS = {"mg": 1.0, "g": 1000.0}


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
            # DEFECT: no strip-normalization of the identifier.
            normalized_id = record["id"]
            number = None
            value = record["value"]
            if isinstance(value, bool):
                reason = "INVALID_VALUE"
            elif isinstance(value, (int, float)):
                number = float(value)
            elif isinstance(value, str):
                try:
                    number = float(value)
                except ValueError:
                    reason = "INVALID_VALUE"
            else:
                reason = "INVALID_VALUE"
            if reason is None and not math.isfinite(number):
                reason = "INVALID_VALUE"
            # DEFECT: unit checked before sign.
            if reason is None:
                factor = (
                    _UNIT_FACTORS.get(record["unit"])
                    if isinstance(record["unit"], str)
                    else None
                )
                if factor is None:
                    reason = "UNSUPPORTED_UNIT"
                elif number < 0:
                    reason = "NEGATIVE_VALUE"
                else:
                    value_mg = number * factor
                    if not math.isfinite(value_mg):
                        reason = "INVALID_VALUE"
            if reason is None and normalized_id in reserved:
                reason = "DUPLICATE_ID"
        if reason is None:
            reserved.add(normalized_id)
            accepted.append({"id": normalized_id, "value_mg": value_mg})
        else:
            rejected.append({"index": index, "reason": reason})
    return {"accepted": accepted, "rejected": rejected}
