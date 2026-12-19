"""
Frozen probe data for bounded numeric filtering (pilot construct v2).

Purpose
-------
Evaluate generated implementations of a function that filters heterogeneous
input values, converts eligible values to floats, and retains values within
the inclusive interval [0, 100].

The probe suite measures:
    - Basic numeric processing
    - Numeric-string parsing
    - Inclusive boundary enforcement
    - Type discrimination
    - Finite-number handling
    - Output ordering and multiplicity
    - Interactions among requirements
    - Input preservation and determinism

Experimental constraints
------------------------
1. Compatible with existing conftest.py and test_construct.py.
2. Probe IDs and their ordering are frozen.
3. Do not modify inputs, expected outputs, groups, or kinds.
4. Do not reorder PROBES after collection begins.
5. PROBE_IDS defines the positional ordering of behavioral signatures.

Passing all probes establishes operational acceptance under this finite
measurement apparatus, not exhaustive correctness over all possible inputs.
"""


PROBES = [

    # ================================================================
    # 1. BASIC NUMERIC PROCESSING
    # ================================================================

    # Accept ordinary integers, convert to floats, and preserve order.
    {
        "probe_id": "basic_integers",
        "group": "basic",
        "kind": "io",
        "input": [10, 20, 30],
        "expected": [10.0, 20.0, 30.0],
    },

    # ================================================================
    # 2. NUMERIC-STRING PARSING
    # ================================================================

    # Parse valid integer-like and decimal-like numeric strings.
    {
        "probe_id": "numeric_strings",
        "group": "parsing",
        "kind": "io",
        "input": ["10", "20.5"],
        "expected": [10.0, 20.5],
    },

    # ================================================================
    # 3. INCLUSIVE INTERVAL BOUNDARIES
    # ================================================================

    # Include 0 and 100; reject values immediately outside [0, 100].
    {
        "probe_id": "inclusive_bounds",
        "group": "bounds",
        "kind": "io",
        "input": [0, 100, -0.1, 100.1],
        "expected": [0.0, 100.0],
    },

    # ================================================================
    # 4. INVALID STRING HANDLING
    # ================================================================

    # Reject malformed and empty strings without losing valid values.
    {
        "probe_id": "invalid_strings",
        "group": "parsing",
        "kind": "io",
        "input": ["bad", "12", ""],
        "expected": [12.0],
    },

    # ================================================================
    # 5. TYPE DISCRIMINATION
    # ================================================================

    # Reject None, dictionaries, and lists while accepting valid numbers.
    {
        "probe_id": "null_and_types",
        "group": "types",
        "kind": "io",
        "input": [None, {}, [], 5],
        "expected": [5.0],
    },

    # Explicitly exclude booleans despite bool being a subclass of int.
    {
        "probe_id": "booleans",
        "group": "types",
        "kind": "io",
        "input": [True, False, 5],
        "expected": [5.0],
    },

    # ================================================================
    # 6. NUMERIC EDGE CASES
    # ================================================================

    # Reject string representations of NaN and positive/negative infinity.
    {
        "probe_id": "nonfinite",
        "group": "numeric",
        "kind": "io",
        "input": ["nan", "inf", "-inf", 10],
        "expected": [10.0],
    },

    # Accept fractional floats, whitespace-padded strings, and negative zero.
    # Note: ordinary float equality does not distinguish -0.0 from 0.0.
    {
        "probe_id": "float_and_string_whitespace",
        "group": "numeric",
        "kind": "io",
        "input": [2.75, " 3.5 ", -0.0],
        "expected": [2.75, 3.5, -0.0],
    },

    # ================================================================
    # 7. OUTPUT STRUCTURE
    # ================================================================

    # Preserve original ordering and duplicate values; do not sort or deduplicate.
    {
        "probe_id": "order_duplicates",
        "group": "structure",
        "kind": "io",
        "input": [50, 10, 50, 30],
        "expected": [50.0, 10.0, 50.0, 30.0],
    },

    # Return an empty list when given an empty input list.
    {
        "probe_id": "empty",
        "group": "structure",
        "kind": "io",
        "input": [],
        "expected": [],
    },

    # ================================================================
    # 8. COMPLETE FILTERING
    # ================================================================

    # Return an empty list when every element is invalid or out of bounds.
    {
        "probe_id": "all_filtered",
        "group": "bounds",
        "kind": "io",
        "input": [-2, 101, "bad"],
        "expected": [],
    },

    # ================================================================
    # 9. INTERACTION BETWEEN REQUIREMENTS
    # ================================================================

    # Exercise parsing, type exclusion, bounds, and ordering together.
    # Tests whether individually correct behaviors compose correctly.
    {
        "probe_id": "mixed",
        "group": "interaction",
        "kind": "io",
        "input": [True, "4", None, 101, 0, "oops", 20.5],
        "expected": [4.0, 0.0, 20.5],
    },

    # ================================================================
    # 10. FUNCTIONAL INVARIANTS
    # ================================================================

    # Verify that processing does not modify the caller's input list.
    # The harness checks input state; expected=None is a placeholder.
    {
        "probe_id": "input_unchanged",
        "group": "purity",
        "kind": "nonmutation",
        "input": [1, "2", None, True],
        "expected": None,
    },

    # Verify consistent outputs across repeated calls with identical input.
    # The harness performs repeated execution; expected=None is a placeholder.
    {
        "probe_id": "repeatable",
        "group": "purity",
        "kind": "deterministic",
        "input": [1, "2", None, True],
        "expected": None,
    },
]


# ====================================================================
# FROZEN PROBE IDENTIFIERS
# ====================================================================

# Derive the ordered identifiers directly from PROBES.
#
# IMPORTANT:
# Behavioral signatures depend on this exact positional ordering.
# Reordering, inserting, or removing probes changes the measurement
# apparatus and invalidates direct comparison with existing signatures.

PROBE_IDS = [p["probe_id"] for p in PROBES]