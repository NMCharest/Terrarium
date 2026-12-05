# EXPERIMENTAL_NEXT_DRAFT-5

**Status:** Proposed revision for DevBot review; not yet frozen  
**Purpose:** Replace the CSV-to-SQLite ETL construct with a small, deterministic, JSON-compatible record-processing construct while retaining the accepted pilot architecture.  
**Authority:** Investigator approval required before freezing prompts, reference implementation, fixtures, and probe suite.

## 1. Executive decision summary

The pilot studies relationships between prompt specification and the distributions of independently generated software realizations. Its aim is to demonstrate operational feasibility and potentially decision-relevant differences, not to establish an intrinsic entropy of software or validate a general theory.

**Accepted direction:** Use a pure-Python, pure-function record processor accepting and returning JSON-compatible values. Remove CSV parsing, filesystem input/output, SQLite, SQL schemas, transaction semantics, and dynamic dependencies from the experimental construct.

**Preserve:** One model, three prompt specification conditions, independent single-shot realizations, frozen finite probe/oracle apparatus, immutable raw responses, separate generation/evaluation/analysis, lightweight subprocess execution, filesystem/JSONL records, and reproducible configuration identities.

**Proposed for investigator adjudication:** The exact construct contract in Section 3 and the prompt information ladder in Section 6. Do not silently treat examples as approved scientific requirements.

## 2. Scientific and engineering boundaries

1. The three conditions target **the same underlying construct**, with progressively more explicit specification. They are not different tasks.
2. The treatment is a compound prompt-specification intervention, not an isolated measure of semantic uncertainty.
3. Behavioral equivalence is operational: identical normalized responses to a frozen finite probe suite.
4. Binary oracle success and the behavioral signature may derive from that same suite. No claim of independent validation follows.
5. Primary signature: full ordered probe-response vector. Secondary signature: predetermined deterministic coarse-graining.
6. Low N is acceptable for the pilot; uncertainty and limited generalizability must be reported without adding unnecessary infrastructure.
7. Keep the implementation and apparatus proportional to a pilot research study.

## 3. Proposed controlled solution construct (requires approval)

### 3.1 Function interface

```python
def process_records(records: list[dict]) -> dict:
    """Process JSON-compatible records into accepted and rejected lists."""
```

- Input is a JSON-compatible list of record objects; output is a JSON-compatible object.
- The function is pure: no external files, network, database, environment mutation, or persistent state; no mutation of input objects.
- Python standard library is sufficient. No external package is required.
- The output contains exactly two keys: `accepted` and `rejected`, each a list.

### 3.2 Proposed input and output contract

Each input record is expected to contain `id`, `value`, and `unit`. The following **proposed rules** deliberately provide several distinct failure dimensions and one modest interaction:

| Dimension | Proposed rule |
|---|---|
| Schema | Required keys `id`, `value`, `unit`; extra keys rejected. `id` must be a nonempty string after trimming. |
| Numeric interpretation | `value` must be a finite JSON number (excluding bool) or a string parseable as a finite decimal number. |
| Domain | Value must be nonnegative. |
| Unit normalization | Supported units: `mg` and `g` (case-sensitive); output normalized to milligrams (`g` multiplied by 1000). |
| Duplicate handling | The first **accepted** occurrence of a normalized `id` reserves that identifier. Rejected earlier records do not reserve it. Later otherwise-valid occurrences with the same normalized ID are rejected as duplicates. |

**Proposed normalization:** `id` is stripped of leading/trailing whitespace and remains case-sensitive; accepted output preserves input order and contains `{"id": <normalized_id>, "value_mg": <number>}`. Rejected output preserves input order and contains `{"index": <zero_based_input_index>, "reason": <reason_code>}`. No record may appear in both lists.

**Proposed error precedence:**

1. `INVALID_SCHEMA` (missing/extra fields, invalid ID or non-dict record)
2. `INVALID_VALUE` (unparseable/nonfinite/boolean value)
3. `NEGATIVE_VALUE`
4. `UNSUPPORTED_UNIT`
5. `DUPLICATE_ID`

Exactly one rejection reason is emitted per rejected record. Duplicate status is evaluated only after all other validations pass. This is a deliberately interacting requirement: an invalid earlier occurrence does not claim the identifier.

**Numeric caution for DevBots:** Specify and test the accepted numeric representation and equality policy before freeze. JSON numbers, Python floats, decimal parsing, overflow during unit conversion, and negative zero can create avoidable ambiguity. Prefer one simple deterministic policy; do not build a general numeric semantics framework.

### 3.3 Illustrative behavior (not yet frozen fixtures)

Input:

```json
[
  {"id":"A01","value":"12.5","unit":"mg"},
  {"id":"A02","value":-3,"unit":"mg"},
  {"id":"A03","value":5,"unit":"g"},
  {"id":"A01","value":2,"unit":"mg"}
]
```

Expected output under the proposed rules:

```json
{
  "accepted": [
    {"id":"A01","value_mg":12.5},
    {"id":"A03","value_mg":5000.0}
  ],
  "rejected": [
    {"index":1,"reason":"NEGATIVE_VALUE"},
    {"index":3,"reason":"DUPLICATE_ID"}
  ]
}
```

### 3.4 Required scientific freeze decisions

Before building the final oracle, the investigator and DevBots must settle only these construct-level ambiguities:

- Exact schema, ID normalization, and treatment of extra fields.
- Numeric parsing and comparison policy, including overflow/nonfinite outcomes.
- Error precedence and duplicate reservation semantics.
- Output shape, ordering, and comparison tolerance (if any).
- Behavior for malformed top-level input (e.g., non-list), or explicit exclusion of such input from the domain.

Keep this list short. The aim is a testable microcosm, not a production validator.

## 4. Oracle and behavioral characterization

Build one frozen pytest-based probe apparatus against the approved contract. Use a small, deliberately varied set of probes covering:

- Empty input and basic valid records.
- Missing/extra fields and invalid IDs.
- Numeric strings, invalid numbers, negative values, and supported unit conversion.
- Unsupported units and multi-error precedence.
- Duplicate IDs, including invalid-first/valid-later interactions.
- Ordering, nonmutation, and deterministic repeated calls where feasible.

Record a normalized outcome **per probe**, including the expected-versus-observed result or a stable failure category. Avoid classifying distinct outcomes by unstable exception strings, memory addresses, or nondeterministic diagnostic text.

Define:

```text
B_P(x) = (O(x,p1), ..., O(x,pk))
x ~_P y  iff  B_P(x) == B_P(y)
```

The primary behavioral class is the full signature. A secondary frozen aggregation may summarize classes by schema, numeric, domain, normalization, and duplicate-related failures. Binary success is passing the frozen suite. The probe apparatus is a finite operational instrument, not a proof of equivalence to an ideal program.

**Sanity check:** The approved reference implementation must pass. At least two intentionally defective variants should fail in expected ways. This verifies basic discrimination, not completeness of the oracle.

## 5. Implementation architecture: retained and locked

```text
Frozen configuration + prompts + model settings
                    |
                    v
              GENERATION
       independent single-shot calls
       raw responses and metadata
                    |
                    v
          IMMUTABLE ARTIFACTS
                    |
                    v
              EVALUATION
       deterministic code extraction
       fresh subprocess/workspace
       frozen probes and normalization
                    |
                    v
           EVALUATION JSONL
                    |
                    v
                ANALYSIS
       success, class distributions,
       empirical entropy, uncertainty
```

- Sequential evaluation in fresh subprocesses and temporary workspaces; explicit timeout, process cleanup, stdout/stderr/exit capture.
- Fixed Python version and permitted dependencies; no runtime installation. A subprocess is **not** a security sandbox: use restricted host permissions and avoid secrets where practical.
- Raw generation responses are immutable and separately retained from extracted executable code.
- Use filesystem artifacts and append-only/recoverable JSONL manifests. No database, ORM, container platform, distributed queue, or orchestration framework.
- Evaluation records reference realization IDs and apparatus versions; analyses read persisted evaluation records.
- Randomize/interleave generation condition order and record timestamps and provider metadata.

### Configuration identity nuance

Use one human-readable experiment configuration, three prompt files, frozen probes and normalization rules, and SHA-256 hashes of relevant components.

**Keep identities distinct:**

- `generation_config_id`: prompt/model/generation settings and other generation-defining components. Changing these defines a new generation condition/dataset.
- `apparatus_id`: evaluation suite, extraction, normalization, and execution specification. Changing these creates a new evaluation version; existing archived realizations may be reevaluated.
- `analysis_version`: analysis logic/parameters; changing these does not require new generation or evaluation unless their inputs change.

Do not silently pool incompatible versions. This preserves the accepted separation of generation from measurement.

## 6. Three prompt conditions: proposed information ladder

Do **not** finalize prompt texts until the construct contract is approved. Derive all three from the same normative specification and retain identical shared framing and output-format instructions.

- **P1, minimal:** Name the function, input/output types, and high-level record processing goal. Omit detailed validation precedence and edge cases.
- **P2, intermediate:** Add the required fields, normalization behavior, and basic rejection/duplicate semantics.
- **P3, detailed:** State the complete approved contract, precedence, ordering, edge cases, and output schema.

All conditions must ask for **one complete Python source file in one fenced `python` block**, containing the required function and no extra commentary. Use one frozen deterministic extraction rule (first fenced Python block; optionally the full response if no fence is present, if approved). Record extraction failures rather than repairing outputs.

**Interpretive caution:** More detailed prompts change information, length, and salience together. The pilot estimates effects of the controlled prompt intervention, not a unique causal contribution from any one mechanism.

## 7. Minimal project layout

```text
experiment/
  config/
    experiment.json
    prompts/p1.txt
    prompts/p2.txt
    prompts/p3.txt
  construct/
    SPECIFICATION.md
    reference.py
  tests/
    test_construct.py
  harness/
    generate.py
    evaluate.py
    analyze.py
  results/
    generations/manifest.jsonl
    generations/artifacts/
    evaluations/evaluation_v1.jsonl
    analyses/
```

This is a suggested layout, not a mandate to rewrite conformant repository structure.

## 8. Analysis: minimal outputs

- First-attempt oracle pass fraction per prompt condition.
- Frequency distribution of primary behavioral signatures and predefined coarse categories.
- Empirical Shannon entropy of each observed distribution, with explicit finite-sample limitations.
- Descriptive uncertainty and comparisons across conditions.
- Separation of construct failures, realization execution failures, and infrastructure failures.
- A concise figure/table connecting prompt condition, success rate, and observed failure diversity.

Do not claim that the behavioral signature independently predicts binary success when success is derived from the same probes. It may provide **additional descriptive information** beyond pass/fail. Do not add advanced estimators or elaborate power analysis as prerequisites to pilot execution.

## 9. Instructions to DevBots

1. **Review, do not silently implement** the proposed contract in Section 3 as though it were already frozen.
2. Identify any genuine ambiguity that prevents a deterministic reference implementation or oracle; present the smallest possible choice set.
3. Compare the current scaffold against the retained architecture. Mark items **conformant**, **missing**, **nonconformant**, or **reducible complexity**.
4. Remove or defer CSV/SQLite-specific machinery and other obsolete ETL assumptions once the new construct is approved.
5. Propose a minimal reference implementation, frozen probe matrix, and P1/P2/P3 prompt texts for investigator review.
6. Keep the shared output contract identical across prompt conditions and prevent evaluation feedback from influencing generation.
7. Demonstrate that generation artifacts can be replayed through evaluation without additional model calls, and that analysis can be regenerated from saved evaluation records.
8. Do not introduce databases, container orchestration, generalized plugins, automatic repairs, dynamic dependencies, or other production infrastructure.
9. Report concrete gaps, decisions needing investigator approval, and a minimal implementation sequence. Avoid reopening accepted architectural decisions without a specific scientific or operational contradiction.

## 10. Freeze gate and acceptance criteria

Before sampling begins:

- [ ] Investigator approves the exact construct contract and its domain.
- [ ] Reference implementation passes the frozen probe suite.
- [ ] Defective variants fail on intended probes.
- [ ] P1/P2/P3 prompts are approved, versioned, and frozen.
- [ ] Extraction, probe order, normalization, and behavioral aggregation are frozen.
- [ ] Generation and apparatus identities are recorded separately.
- [ ] Raw artifacts can be archived unchanged and evaluated offline.
- [ ] Subprocess execution, timeouts, cleanup, and failure classification work.
- [ ] Filesystem/JSONL persistence and replayable analysis work.
- [ ] No obsolete CSV/SQLite requirements remain in the active pilot path.

> **Governing constraint:** Preserve a controlled, interpretable solution space and a reproducible experimental record. Do not turn the pilot into a production ETL system or a general software-evaluation platform.
