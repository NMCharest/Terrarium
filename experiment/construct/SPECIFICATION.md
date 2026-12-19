# Bounded Numeric Filter: Reference Contract

Behavioral contract:
- Accept integers, floats, and strings that Python float() can parse as finite numbers.
- Reject booleans, None, invalid strings, and other nonnumeric values.
- Reject nonfinite values and values outside the inclusive interval 0 <= x <= 100.
- Convert every retained value to float.
- Preserve the original relative order and duplicates of retained values.
- Do not mutate the input; equal inputs must produce equal outputs.
- Invalid elements are omitted, not replaced with placeholders. Return [] if nothing qualifies.

Function: `process_records(values: list) -> list`. The interval is inclusive: [0, 100].
