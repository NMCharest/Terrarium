# Required Experimental Priors for Pilot Implementation

**Document status:** Draft requirements specification
**Applies to:** `docs/experimental/experimental_plans-1.md` (Low-Resource Pilot Study Protocol)
**Purpose:** Enumerate every prior decision, artifact, and specification that must be fixed **before** experimental implementation and data collection can begin
**Rule:** No generation run counts as experimental data until every item in this document is resolved and frozen

---

## 1. Rationale

A feasibility review of the pilot protocol determined that the study is conceptually sound but not currently implementable. The workspace contains protocol and theory documents only; no benchmark code, test oracle, generation harness, or analysis tooling exists.

More importantly, several *scientific priors* — decisions that define the construct, the prompts, and the measurement quotient — remain unspecified. Building infrastructure before fixing these priors would risk producing non-reproducible measurements for an undefined construct.

This document lists those priors as discrete, checkable requirements. Each requirement has:

- **ID** — stable reference for review and sign-off.
- **Blocking status** — whether implementation can begin without it.
- **Freeze rule** — what must remain immutable once collection begins.

---

## 2. Requirement Summary

| ID | Requirement | Blocking |
|---|---|---|
| R1 | Complete benchmark construct specification | Yes |
| R2 | Frozen prompt conditions P1, P2, P3 | Yes |
| R3 | Deterministic behavioral-quotient definition | Yes |
| R4 | Frozen `pytest` oracle | Yes |
| R5 | Executable project structure | Yes |
| R6 | Model, provider, and generation configuration | Yes |
| R7 | Candidate execution sandbox | Yes |
| R8 | Sample-size and statistical-analysis plan | Yes |
| R9 | Metadata capture and provenance schema | No (required before publication of results) |
| R10 | Fixture data and golden artifacts | Yes |

---

## 3. R1 — Complete Benchmark Construct Specification

The protocol currently ends at the candidate entrypoint signature (`run_etl(csv_path, db_path, quarantine_path)`). The construct itself is unspecified.

### Required decisions

1. **Input CSV schema**
   - Exact column names, order, and types.
   - Header presence and encoding (recommend UTF-8, header required).
   - Chemical-data fields (e.g., CAS number, compound name, concentration, units) and their formats.
2. **Validation rules**
   - Exhaustive list of conditions that make a record *invalid*.
   - Exact precedence when a record violates multiple rules.
   - Canonical rule identifiers (used later by R3 for quarantine-reason classes).
3. **Output SQLite schema**
   - Exact table name(s), column names, types, and constraints.
   - Whether the candidate must create the schema or may assume it exists.
   - Transaction/idempotency expectations (e.g., behavior when `db_path` already exists).
4. **Quarantine behavior**
   - Exact file format (recommend CSV or JSONL), required fields, and whether a reason code is required.
   - Behavior when zero records are quarantined (empty file vs. no file).
5. **Fatal-error behavior**
   - Conditions under which `run_etl` must raise vs. quarantine (e.g., missing input file, malformed header).
   - Which exception types, if any, are prescribed.
6. **Explicit edge cases**
   - Empty input file; header-only file; duplicate records; whitespace/case normalization; numeric parsing boundaries.

### Freeze rule

The construct specification document is versioned and immutable once collection begins. Any change creates a new experiment version.

---

## 4. R2 — Frozen Prompt Conditions P1, P2, P3

The protocol names three prompt tiers but provides no prompt text and no controlled scheme for what distinguishes the tiers.

### Required decisions

1. **Specification-increment scheme.** A declared rule for what information each tier adds, for example:
   - **P1 (minimal):** task statement and entrypoint signature only.
   - **P2 (intermediate):** P1 plus validation rules and output schemas.
   - **P3 (maximal):** P2 plus edge-case behavior, error contracts, and quarantine format.
2. **Exact immutable prompt text** for all three tiers, stored as versioned files.
3. **Monotonicity constraint.** Each tier must be a strict superset of the prior tier's task-relevant information; wording of shared content must be identical across tiers.
4. **Prohibited content.** No tier may contain oracle test code or fixture data verbatim.
5. **Fixed system-prompt / wrapper template** used for all generations, if any.

### Freeze rule

Prompt files are hashed; the hash is recorded with every generation. Any edit invalidates subsequent comparisons with prior data.

---

## 5. R3 — Deterministic Behavioral-Quotient Definition

The theoretical background proposes a composite quotient `B(X) = (h_valid, m_quarantine, e_fatal, b_struct)` but no executable definition exists.

### Required decisions

1. **Probe-input suite.** A fixed, versioned set of probe CSV inputs (distinct from oracle fixtures) over which behavior is observed.
2. **Component definitions**, each deterministic and machine-extractable:
   - `h_valid` — hash of canonicalized valid-record output (declared canonicalization: row ordering, float rounding, text normalization).
   - `m_quarantine` — multiset or vector of quarantine-reason assignments per probe record.
   - `e_fatal` — fatal-outcome signature (exception class or exit status) per probe input.
   - `b_struct` — declared structural features, if retained (e.g., uses `csv` vs. `pandas`); must be extracted by static analysis with a fixed tool version.
3. **Canonicalization rules** sufficient that re-running classification on the same artifact always yields the same class label.
4. **Sensitivity check plan.** At least one alternative quotient definition to test whether entropy conclusions are quotient-stable (per the falsification criterion in the theoretical background, §15).

### Freeze rule

The classifier implementation and probe suite are frozen and versioned before collection. Classification is re-runnable from archived artifacts.

---

## 6. R4 — Frozen `pytest` Oracle

The oracle is stipulated as the operational definition of construct success (`A_C(X) ≡ I[T(X) = pass]`) but does not exist.

### Required decisions

1. Complete `pytest` suite covering every rule and edge case declared in R1.
2. Test-fixture isolation: temporary directories per test, no shared mutable state, no network access.
3. Deterministic fixtures — no randomness without fixed seeds.
4. A declared pass criterion (recommend: all tests pass, zero skips, zero warnings treated as errors optional but declared).
5. Per-test stable identifiers so failure patterns can be recorded as failure-signature vectors.
6. Oracle self-validation: the suite must pass against at least one hand-written reference implementation and fail against at least two deliberately defective mutants.

### Freeze rule

The oracle is content-hashed and immutable once collection begins. Discovered oracle defects are documented; fixing them creates a new experiment version.

---

## 7. R5 — Executable Project Structure

No runnable project exists.

### Required artifacts

1. Repository layout, for example:
   ```text
   src/            # harness, classifier, analysis
   prompts/        # P1.md, P2.md, P3.md (frozen)
   oracle/         # frozen pytest suite + fixtures
   probes/         # behavioral-quotient probe inputs
   reference/      # reference implementation and mutants
   runs/           # archived generations, outputs, metadata
   ```
2. Pinned dependency manifest (`pyproject.toml` or `requirements.txt` with exact versions) and a recorded Python version (3.11+ per protocol).
3. An experiment-runner CLI covering: generate → archive → execute oracle → classify → append results.
4. Environment capture (OS, Python version, package lock hash) recorded per run.

---

## 8. R6 — Model, Provider, and Generation Configuration

The protocol permits three access options (hosted low-cost, hosted with sampling controls, local open-weight) but defers selection.

### Required decisions

1. One provider and one exact model identifier.
2. Fixed generation configuration: temperature, top-p, max tokens, seed policy, and any system prompt.
3. Confirmation of data-use terms acceptable for transmitting experimental prompts.
4. Confirmed rate-limit headroom for the planned number of generations (R8) plus pilot shakedown runs.
5. A declared contingency rule: what happens to in-flight data if the provider deprecates or silently updates the model (recommend: dataset is closed and labeled, never mixed).

### Freeze rule

Per protocol §7: once collection begins, model, provider, API version, and generation configuration are immutable. Any change creates a new dataset.

---

## 9. R7 — Candidate Execution Sandbox

Generated code is untrusted and must be executed safely and uniformly.

### Required decisions

1. Subprocess isolation with a fixed timeout (declared, e.g., 60 s per oracle run).
2. Filesystem confinement to a per-candidate temporary directory.
3. No network access during candidate execution.
4. Uniform import/loading procedure for single-file candidates, including the declared handling of candidates that fail to import, define the wrong signature, or contain non-Python output.
5. A declared taxonomy of harness-level outcomes distinct from test failures: `import_error`, `signature_error`, `timeout`, `crash`, `oracle_fail`, `oracle_pass`.

---

## 10. R8 — Sample-Size and Statistical-Analysis Plan

The protocol estimates "approximately 30–90 generations" but provides no justification or analysis specification.

### Required decisions

1. **Per-condition sample size** `n` with a stated rationale (even a pilot-grade one, e.g., detectable difference in pass probability at given width of confidence interval).
2. **Entropy estimator** — declared choice (plug-in, Miller–Madow, or Chao–Shen) and a bias acknowledgment for small `n`.
3. **Uncertainty quantification** — bootstrap confidence intervals for entropy, dominant-class probability, and collision probability.
4. **Pass-probability comparison** — declared test (e.g., Fisher's exact across conditions) and significance conventions.
5. **H1 adequacy criterion** — a declared numeric threshold for "recurring behavioral classes" (e.g., fewer than `n−k` unique classes per condition), below which the quotient or sample size is deemed inadequate.
6. **Preregistration of all of the above** in a versioned analysis plan before collection.

---

## 11. R9 — Metadata Capture and Provenance Schema

Required before results are reported; implementation may begin without final schema.

### Required fields per generation

- Run ID, timestamp, condition (P1/P2/P3), prompt hash.
- Model identifier, provider-reported version metadata, full sampling parameters.
- Raw model response, extracted candidate file, candidate content hash.
- Harness outcome, per-test oracle results, failure signature, behavioral class label.
- Harness version hash, oracle hash, classifier hash, environment capture.

### Storage rule

Append-only archive under `runs/`; no record is edited or deleted after creation.

---

## 12. R10 — Fixture Data and Golden Artifacts

### Required artifacts

1. Oracle fixture CSVs exercising every R1 rule.
2. Probe-suite CSVs for R3 (disjoint from oracle fixtures).
3. Golden expected outputs (SQLite contents, quarantine files) for the reference implementation.
4. At least two defective mutant implementations for oracle self-validation (R4.6).
5. All fixtures versioned and hashed with the oracle.

---

## 13. Dependency Order

```text
R1 (construct spec)
 ├─→ R2 (prompts)        — tiers add R1 content incrementally
 ├─→ R4 (oracle)         — tests encode R1 rules
 │     └─→ R10 (fixtures/golden/mutants)
 ├─→ R3 (quotient)       — reason codes and probes derive from R1 rules
 └─→ R5 (project)        — structure hosts all of the above
R6 (model) — independent; must close before collection
R7 (sandbox) — depends on R5
R8 (analysis plan) — depends on R3, R4; must close before collection
R9 (metadata) — depends on R5, R6, R7
```

**Critical path:** R1 → R4/R2/R3 → R8. R1 is the sole upstream blocker for all scientific content and should be completed first.

---

## 14. Readiness Gate

Data collection may begin only when:

1. Every blocking requirement (R1–R8, R10) is resolved, versioned, and hashed.
2. The oracle passes the reference implementation and fails all mutants.
3. A full dry run (generate → execute → classify → record) completes for at least one throwaway generation per condition, and those dry-run artifacts are excluded from the experimental dataset.
4. The analysis plan (R8) is committed before the first retained generation.
