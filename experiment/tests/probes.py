"""Frozen probe suite data for the process_records construct.

PROBE ORDER IS FROZEN: the primary behavioral signature is the ordered vector of
normalized outcomes over PROBES as listed here. Any change to this file is an
apparatus change (new apparatus_id).

Probe kinds:
  io            -- call process_records(input), compare output to expected via ==
  nonmutation   -- call and verify the input structure is unchanged
  deterministic -- call twice on equal fresh inputs, verify equal outputs

Outcome categories (normalized; stable, no diagnostic text):
  pass, wrong_output, exception:<ClassName>, mutated_input, nondeterministic,
  missing_function, import_error
"""

APPARATUS_VERSION = "probes-1.0.0"

OUTCOME_GROUPS = {
    "basic": "basic",
    "schema": "schema",
    "numeric": "numeric",
    "domain": "domain",
    "unit": "unit",
    "duplicate": "duplicate",
    "shape": "shape",
}


def _rec(id_, value, unit):
    return {"id": id_, "value": value, "unit": unit}


def _out(accepted, rejected):
    return {"accepted": accepted, "rejected": rejected}


PROBES = [
    # --- basic ---
    {
        "probe_id": "basic_empty",
        "group": "basic",
        "kind": "io",
        "input": [],
        "expected": _out([], []),
    },
    {
        "probe_id": "basic_single_mg",
        "group": "basic",
        "kind": "io",
        "input": [_rec("A1", 1, "mg")],
        "expected": _out([{"id": "A1", "value_mg": 1.0}], []),
    },
    {
        "probe_id": "basic_string_value",
        "group": "basic",
        "kind": "io",
        "input": [_rec("A1", "12.5", "mg")],
        "expected": _out([{"id": "A1", "value_mg": 12.5}], []),
    },
    {
        "probe_id": "basic_spec_example",
        "group": "basic",
        "kind": "io",
        "input": [
            _rec("A01", "12.5", "mg"),
            _rec("A02", -3, "mg"),
            _rec("A03", 5, "g"),
            _rec("A01", 2, "mg"),
        ],
        "expected": _out(
            [{"id": "A01", "value_mg": 12.5}, {"id": "A03", "value_mg": 5000.0}],
            [
                {"index": 1, "reason": "NEGATIVE_VALUE"},
                {"index": 3, "reason": "DUPLICATE_ID"},
            ],
        ),
    },
    # --- schema ---
    {
        "probe_id": "schema_missing_key",
        "group": "schema",
        "kind": "io",
        "input": [{"id": "A1", "value": 1}],
        "expected": _out([], [{"index": 0, "reason": "INVALID_SCHEMA"}]),
    },
    {
        "probe_id": "schema_extra_key",
        "group": "schema",
        "kind": "io",
        "input": [{"id": "A1", "value": 1, "unit": "mg", "note": "x"}],
        "expected": _out([], [{"index": 0, "reason": "INVALID_SCHEMA"}]),
    },
    {
        "probe_id": "schema_nondict_element",
        "group": "schema",
        "kind": "io",
        "input": ["not-a-record"],
        "expected": _out([], [{"index": 0, "reason": "INVALID_SCHEMA"}]),
    },
    {
        "probe_id": "schema_id_not_string",
        "group": "schema",
        "kind": "io",
        "input": [_rec(7, 1, "mg")],
        "expected": _out([], [{"index": 0, "reason": "INVALID_SCHEMA"}]),
    },
    {
        "probe_id": "schema_id_whitespace_only",
        "group": "schema",
        "kind": "io",
        "input": [_rec("   ", 1, "mg")],
        "expected": _out([], [{"index": 0, "reason": "INVALID_SCHEMA"}]),
    },
    {
        "probe_id": "schema_id_strip_normalized",
        "group": "schema",
        "kind": "io",
        "input": [_rec("  A1  ", 1, "mg")],
        "expected": _out([{"id": "A1", "value_mg": 1.0}], []),
    },
    # --- numeric ---
    {
        "probe_id": "numeric_bool_value",
        "group": "numeric",
        "kind": "io",
        "input": [_rec("A1", True, "mg")],
        "expected": _out([], [{"index": 0, "reason": "INVALID_VALUE"}]),
    },
    {
        "probe_id": "numeric_unparseable_string",
        "group": "numeric",
        "kind": "io",
        "input": [_rec("A1", "12,5", "mg")],
        "expected": _out([], [{"index": 0, "reason": "INVALID_VALUE"}]),
    },
    {
        "probe_id": "numeric_nan_string",
        "group": "numeric",
        "kind": "io",
        "input": [_rec("A1", "nan", "mg")],
        "expected": _out([], [{"index": 0, "reason": "INVALID_VALUE"}]),
    },
    {
        "probe_id": "numeric_nonnumeric_type",
        "group": "numeric",
        "kind": "io",
        "input": [_rec("A1", [1], "mg")],
        "expected": _out([], [{"index": 0, "reason": "INVALID_VALUE"}]),
    },
    {
        "probe_id": "numeric_scientific_string",
        "group": "numeric",
        "kind": "io",
        "input": [_rec("A1", "1e3", "mg")],
        "expected": _out([{"id": "A1", "value_mg": 1000.0}], []),
    },
    {
        "probe_id": "numeric_overflow_on_conversion",
        "group": "numeric",
        "kind": "io",
        "input": [_rec("A1", 1e308, "g")],
        "expected": _out([], [{"index": 0, "reason": "INVALID_VALUE"}]),
    },
    # --- domain ---
    {
        "probe_id": "domain_negative_number",
        "group": "domain",
        "kind": "io",
        "input": [_rec("A1", -3, "mg")],
        "expected": _out([], [{"index": 0, "reason": "NEGATIVE_VALUE"}]),
    },
    {
        "probe_id": "domain_negative_string",
        "group": "domain",
        "kind": "io",
        "input": [_rec("A1", "-0.5", "mg")],
        "expected": _out([], [{"index": 0, "reason": "NEGATIVE_VALUE"}]),
    },
    {
        "probe_id": "domain_zero_value",
        "group": "domain",
        "kind": "io",
        "input": [_rec("A1", 0, "mg")],
        "expected": _out([{"id": "A1", "value_mg": 0.0}], []),
    },
    {
        "probe_id": "domain_negative_beats_unit",
        "group": "domain",
        "kind": "io",
        "input": [_rec("A1", -1, "kg")],
        "expected": _out([], [{"index": 0, "reason": "NEGATIVE_VALUE"}]),
    },
    # --- unit ---
    {
        "probe_id": "unit_gram_conversion",
        "group": "unit",
        "kind": "io",
        "input": [_rec("A1", 5, "g")],
        "expected": _out([{"id": "A1", "value_mg": 5000.0}], []),
    },
    {
        "probe_id": "unit_unsupported",
        "group": "unit",
        "kind": "io",
        "input": [_rec("A1", 1, "kg")],
        "expected": _out([], [{"index": 0, "reason": "UNSUPPORTED_UNIT"}]),
    },
    {
        "probe_id": "unit_case_sensitive",
        "group": "unit",
        "kind": "io",
        "input": [_rec("A1", 1, "MG")],
        "expected": _out([], [{"index": 0, "reason": "UNSUPPORTED_UNIT"}]),
    },
    {
        "probe_id": "unit_nonstring",
        "group": "unit",
        "kind": "io",
        "input": [_rec("A1", 1, 5)],
        "expected": _out([], [{"index": 0, "reason": "UNSUPPORTED_UNIT"}]),
    },
    # --- duplicate ---
    {
        "probe_id": "dup_second_rejected",
        "group": "duplicate",
        "kind": "io",
        "input": [_rec("A1", 1, "mg"), _rec("A1", 2, "mg")],
        "expected": _out(
            [{"id": "A1", "value_mg": 1.0}],
            [{"index": 1, "reason": "DUPLICATE_ID"}],
        ),
    },
    {
        "probe_id": "dup_invalid_first_does_not_reserve",
        "group": "duplicate",
        "kind": "io",
        "input": [_rec("A1", -1, "mg"), _rec("A1", 2, "mg")],
        "expected": _out(
            [{"id": "A1", "value_mg": 2.0}],
            [{"index": 0, "reason": "NEGATIVE_VALUE"}],
        ),
    },
    {
        "probe_id": "dup_normalized_id_collision",
        "group": "duplicate",
        "kind": "io",
        "input": [_rec("A1", 1, "mg"), _rec("  A1 ", 2, "mg")],
        "expected": _out(
            [{"id": "A1", "value_mg": 1.0}],
            [{"index": 1, "reason": "DUPLICATE_ID"}],
        ),
    },
    {
        "probe_id": "dup_lowest_precedence",
        "group": "duplicate",
        "kind": "io",
        "input": [_rec("A1", 1, "mg"), _rec("A1", 2, "kg")],
        "expected": _out(
            [{"id": "A1", "value_mg": 1.0}],
            [{"index": 1, "reason": "UNSUPPORTED_UNIT"}],
        ),
    },
    # --- shape ---
    {
        "probe_id": "shape_order_preserved",
        "group": "shape",
        "kind": "io",
        "input": [
            _rec("B2", 2, "mg"),
            _rec("A1", "x", "mg"),
            _rec("C3", 1, "g"),
            _rec("D4", 4, "oz"),
        ],
        "expected": _out(
            [{"id": "B2", "value_mg": 2.0}, {"id": "C3", "value_mg": 1000.0}],
            [
                {"index": 1, "reason": "INVALID_VALUE"},
                {"index": 3, "reason": "UNSUPPORTED_UNIT"},
            ],
        ),
    },
    {
        "probe_id": "shape_input_not_mutated",
        "group": "shape",
        "kind": "nonmutation",
        "input": [
            _rec("  A1 ", "12.5", "mg"),
            _rec("A2", -3, "mg"),
            _rec("A3", 5, "g"),
        ],
        "expected": None,
    },
    {
        "probe_id": "shape_deterministic_repeat",
        "group": "shape",
        "kind": "deterministic",
        "input": [
            _rec("A1", "12.5", "mg"),
            _rec("A2", -3, "mg"),
            _rec("A1", 2, "mg"),
            _rec("A4", 1, "g"),
        ],
        "expected": None,
    },
]

PROBE_IDS = [p["probe_id"] for p in PROBES]
assert len(PROBE_IDS) == len(set(PROBE_IDS)), "probe ids must be unique"
