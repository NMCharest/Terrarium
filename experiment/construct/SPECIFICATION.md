# Construct Specification: `process_records`

**Status:** DRAFT — proposals for the five NEXT_DRAFT-5 §3.4 adjudication items are
resolved below and marked `[ADJ-a]` through `[ADJ-e]`. Not frozen until investigator
approval. This file's hash enters both `generation_config_id` and `apparatus_id`.

## 1. Interface

```python
def process_records(records: list) -> dict:
    ...
```

- Input: a JSON-compatible `list` of records (each record is expected to be a `dict`,
  but non-dict elements are in-domain and rejected; see §3).
- Output: a `dict` with exactly two keys, `"accepted"` and `"rejected"`, each a `list`.
- The function is pure: no file, network, database, or environment access; no mutation
  of the input or its elements; deterministic across repeated calls on equal input.
- Python standard library only.

## 2. Accepted-record processing

A record is accepted when it passes all validation rules in §3. For each accepted
record, append to `"accepted"` (in input order):

```json
{"id": "<normalized_id>", "value_mg": <number>}
```

- `normalized_id` = input `id` stripped of leading/trailing whitespace; case-sensitive. **[ADJ-a]**
- `value_mg` = numeric value normalized to milligrams: `mg` passes through unchanged;
  `g` is multiplied by `1000.0`. Result is a JSON number.

## 3. Validation rules and error precedence

Each rejected record contributes exactly one entry to `"rejected"` (in input order):

```json
{"index": <zero_based_input_index>, "reason": "<REASON_CODE>"}
```

Rules are evaluated in this strict precedence order; the first failing rule's code is
emitted:

1. **`INVALID_SCHEMA`** — the record is not a `dict`; or its key set is not exactly
   `{"id", "value", "unit"}` (missing or extra keys); or `id` is not a `str`; or `id`
   is empty after stripping whitespace. **[ADJ-a]**
2. **`INVALID_VALUE`** — `value` is a `bool`; or is neither a number (`int`/`float`)
   nor a `str`; or is a nonfinite number; or is a `str` that does not parse to a finite
   number under Python `float()` semantics. **[ADJ-b]**
3. **`NEGATIVE_VALUE`** — the parsed value is `< 0`. (`-0.0` is not negative.) **[ADJ-b]**
4. **`UNSUPPORTED_UNIT`** — `unit` is not exactly the string `"mg"` or `"g"`
   (case-sensitive; non-string `unit` falls here, since it is by definition not a
   supported unit). **[ADJ-a]**
5. **`DUPLICATE_ID`** — the normalized `id` was already reserved by an earlier
   **accepted** record. Rejected records never reserve an identifier; an invalid
   earlier occurrence does not claim it.

**Overflow rule [ADJ-b]:** if unit conversion produces a nonfinite result
(e.g., `1e308` g × 1000), the record is rejected as `INVALID_VALUE`. This is the one
place a value defect is detectable only after the unit check; the reason code reflects
the value defect, not the precedence position.

## 4. Numeric policy [ADJ-b]

- Parsing of string values uses Python `float()` semantics: surrounding whitespace is
  tolerated; scientific notation (`"1e3"`) is accepted; underscores (`"1_0"`) are
  accepted as a documented consequence of `float()`; `"nan"`/`"inf"` parse but are
  rejected as nonfinite.
- All accepted values are represented as `float` in the output (`5` g → `5000.0`).
- No rounding or tolerance: arithmetic is plain IEEE-754 double multiplication.

## 5. Output comparison policy [ADJ-d]

Oracle probes compare the entire returned object against the expected object using
Python structural equality (`==`) on JSON-compatible values. No tolerance. Order of
`"accepted"` and `"rejected"` entries follows input order. No record index may appear
in both lists.

## 6. Domain boundary [ADJ-e]

The top-level input is guaranteed to be a `list`. Behavior for non-list top-level
input is **outside the construct domain**: it is unspecified, untested, and carries
no requirement. Non-dict *elements* of the list are in-domain (`INVALID_SCHEMA`).

## 7. Illustrative example (normative once frozen)

Input:

```json
[
  {"id": "A01", "value": "12.5", "unit": "mg"},
  {"id": "A02", "value": -3, "unit": "mg"},
  {"id": "A03", "value": 5, "unit": "g"},
  {"id": "A01", "value": 2, "unit": "mg"}
]
```

Output:

```json
{
  "accepted": [
    {"id": "A01", "value_mg": 12.5},
    {"id": "A03", "value_mg": 5000.0}
  ],
  "rejected": [
    {"index": 1, "reason": "NEGATIVE_VALUE"},
    {"index": 3, "reason": "DUPLICATE_ID"}
  ]
}
```

## 8. Open adjudication items (investigator sign-off required)

| Item | Proposal above | Alternative if rejected |
|---|---|---|
| ADJ-a | Exact key set; `id` str-typed, strip-normalized, case-sensitive; non-str `unit` → `UNSUPPORTED_UNIT` | Extra keys tolerated; non-str unit → `INVALID_SCHEMA` |
| ADJ-b | `float()` parsing incl. underscores/whitespace; bool excluded; overflow → `INVALID_VALUE`; `-0.0` nonnegative | Stricter decimal regex; overflow → `UNSUPPORTED_UNIT` position |
| ADJ-c | Precedence 1-5 as listed; accepted-only reservation | (as drafted in NEXT_DRAFT-5; no alternative proposed) |
| ADJ-d | Structural `==`, no tolerance, floats in output | Round to N decimal places before compare |
| ADJ-e | Non-list top level out of domain | Require raising `TypeError` |
