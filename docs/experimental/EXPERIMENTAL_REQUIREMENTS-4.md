# EXPERIMENTAL_REQUIREMENTS-4: Implementation Requirements and Required User Inputs

**Status:** Draft for investigator review
**Sequence:** Follows EXPERIMENTAL_ARCHITECTURE-2 (phase-separation decision) and ARCHITECTURAL_RESOLUTIONS-3 (locked decisions AD-01 through AD-10)
**Authority:** ARCHITECTURAL_RESOLUTIONS-3 governs architecture; the frozen experimental protocol governs scientific definitions. This document specifies the concrete implementation and enumerates every input the investigator must supply.
**Scope rule:** Pilot research instrument only. Anything not required to collect, evaluate, and analyze one pilot dataset is out of scope.

---

## 1. Purpose

This document answers two questions:

1. **What will be built** — the minimal set of modules, files, and behaviors that satisfy AD-01 through AD-10.
2. **What the investigator must provide** — the scientific and operational inputs that implementation cannot and must not invent (per RESOLUTIONS-3 §1.3 and §14.5).

Implementation work may begin against Section 3 immediately. Data collection may not begin until every item in Section 4 is supplied and the freeze gate in Section 6 is satisfied.

---

## 2. Deliverable Overview

One Python project implementing three sequentially runnable phases:

```text
experiment/
  config/
    experiment.json          # single human-readable configuration
    prompts/p1.txt           # frozen prompt, condition P1
    prompts/p2.txt           # frozen prompt, condition P2
    prompts/p3.txt           # frozen prompt, condition P3
  tests/
    test_construct.py        # frozen oracle/probe suite (pytest)
    fixtures/                # frozen probe input CSVs
  harness/
    generate.py              # Phase 1
    evaluate.py              # Phase 2
    analyze.py               # Phase 3
    common.py                # hashing, IDs, JSONL I/O (shared helpers)
  reference/
    reference_etl.py         # hand-written passing implementation
    mutants/                 # 2+ deliberately failing implementations
  results/
    generations/
      manifest.jsonl         # one record per generation request
      artifacts/             # raw responses + extracted code, by realization_id
    evaluations/
      evaluation_v1.jsonl    # one record per evaluation attempt
    analyses/                # derived CSV/JSON tables and figures
  requirements.lock          # pinned dependency environment
```

No database, services, containers, parallelism, or orchestration frameworks (AD-04, AD-05, RESOLUTIONS-3 §12). Each phase is a plain script invokable from the command line.

---

## 3. Implementation Requirements

### IR-1 Configuration and identity (AD-06)

Identity is **phase-scoped**, mirroring the phase separation of ARCHITECTURE-2: a correction to the evaluation apparatus must not invalidate or require regenerating archived realizations (ARCHITECTURE-2 §8).

1. `experiment.json` SHALL contain: model identifier, provider, sampling parameters, per-condition sample size, evaluation timeout, interpreter version, and paths to frozen components.
2. The harness SHALL compute SHA-256 hashes of exact file bytes and derive **two** identities from canonical sorted manifests of component names and hashes:
   - **`generation_config_id`** — prompt files, model identifier and sampling parameters, candidate dependency environment (`requirements.lock`), per-condition sample size, and schedule seed. Fixes the generative mechanism.
   - **`apparatus_id`** — oracle/probe suite, fixtures, extraction-rule version, outcome-normalization rules, evaluation timeout, and evaluation-harness version. Fixes the measurement instrument.
3. Generation records SHALL carry `generation_config_id`. Evaluation records SHALL carry both `generation_config_id` (inherited from the realization) and `apparatus_id`.
4. Change-impact rules:

| What changed | Consequence |
|---|---|
| Generation configuration | New `generation_config_id`; new generation dataset; existing archived realizations remain valid under their original identity |
| Evaluation apparatus | New `apparatus_id`; archived realizations MAY be reevaluated under the new apparatus; prior evaluation records are retained and remain identifiable; changes affecting experimental interpretation SHALL be documented (ARCHITECTURE-2 §8) |
| Analysis procedures | New analysis outputs recorded with script revision; generation artifacts and evaluation records untouched |

5. A single analysis SHALL NOT silently pool records across differing `generation_config_id`s, nor across differing `apparatus_id`s. Cross-apparatus comparison is permitted only as an explicit, labeled comparison (for example, to show a harness correction's effect).

### IR-2 Generation phase (`generate.py`)

1. For each requested realization: assign a UUID `realization_id`, select the condition from a precomputed randomized/interleaved schedule (AD-10), issue one independent API call, and persist before continuing.
2. Persist per realization: raw provider response (verbatim, separate file), condition, `generation_config_id`, timestamp, generation status, and available provider metadata (model version, request/response IDs), appended to `manifest.jsonl`.
3. Generation failures (API errors, empty responses) SHALL be recorded as explicit failure records, never discarded or silently retried. Technical retries, if implemented, SHALL be logged and SHALL NOT condition on response content.
4. `generate.py` SHALL NOT import or invoke any evaluation code.
5. The condition schedule SHALL be generated once from a recorded seed and stored with the manifest.

### IR-3 Deterministic extraction

1. One frozen extraction rule SHALL convert a raw response to a single candidate `.py` file (recommended default, subject to UI-9: take the first fenced Python code block; if no fence, treat the entire response as source).
2. Extraction SHALL be re-runnable from archived raw responses and SHALL carry a version identifier in evaluation records.
3. Extraction failure is a recorded evaluation outcome, not an exception that halts the run.

### IR-4 Evaluation phase (`evaluate.py`)

1. Operates solely on archived artifacts; SHALL NOT require network or API credentials.
2. Per realization, sequentially: create a fresh temporary directory, copy the extracted candidate and fixtures, run the frozen pytest suite in a fresh subprocess with the pinned interpreter, enforce the configured timeout, capture stdout/stderr/exit status and per-test outcomes (machine-readable report, e.g. `pytest --json-report` or junit-xml), then clean up.
3. Outcome taxonomy (minimum): `success`, `construct_failure`, `realization_execution_failure` (import error, wrong signature, timeout, crash), `infrastructure_failure` (harness/apparatus fault), `extraction_failure`, `generation_failure` (pass-through from Phase 1).
4. **Primary behavioral signature:** the ordered vector of normalized per-test outcomes (AD-07, AD-08). Normalization rules (pass / fail / error / timeout collapsing) SHALL be frozen before collection.
5. **Secondary signature:** a frozen deterministic coarse-graining of the primary vector (definition supplied via UI-8).
6. **Binary success:** all oracle tests pass (AD-09).
7. Evaluation records SHALL be appended to a versioned JSONL file referencing `realization_id`, `generation_config_id`, `apparatus_id`, probe outcomes, signatures, status, and diagnostics. Reruns append under the applicable `apparatus_id`; nothing is overwritten.
8. Reevaluation of archived realizations under a corrected apparatus is an expected operation, not an exception path: `evaluate.py` SHALL support rerunning any subset of archived realizations and SHALL write results to a new evaluation file (e.g., `evaluation_v2.jsonl`) keyed by the new `apparatus_id`.

### IR-5 Analysis phase (`analyze.py`)

1. Operates solely on evaluation records.
2. Minimum outputs, per condition: success fraction with a simple pilot-appropriate interval (e.g., Wilson); counts and proportions of primary signatures; plug-in Shannon entropy of primary and secondary signatures (log base recorded); dominant-class probability; collision probability; failure-category breakdown.
3. Outputs are CSV/JSON tables (figures optional) written to `results/analyses/` with the analysis script revision recorded.
4. No advanced entropy estimators, asymptotic corrections, or hypothesis-testing machinery beyond the preregistered comparisons (RESOLUTIONS-3 §11-12). Note known small-sample bias in reported entropy rather than building machinery to remove it.

### IR-6 Oracle self-validation

Before the freeze gate: the frozen suite SHALL pass against `reference_etl.py` and fail against every mutant, executed through the same evaluation harness used for real candidates. This validates both oracle and harness in one step.

### IR-7 Environment

1. One pinned interpreter version and one `requirements.lock`; its hash is a `generation_config_id` component (AD-03), since the dependency vocabulary is part of the construct environment communicated to the model.
2. Generated code SHALL NOT install packages. Imports outside the frozen environment are `realization_execution_failure`.
3. Candidate subprocesses run with the configured timeout and, where the OS makes it easy, memory limits. A subprocess is not a security sandbox; collection SHOULD run under a low-privilege account with no sensitive data in reach (RESOLUTIONS-3 §6). No custom sandbox framework.

---

## 4. Required User Inputs

These are investigator decisions. The implementation SHALL NOT fabricate them; placeholders may be used during development but the freeze gate requires real values.

### Tier A — required before implementation can be completed

| ID | Input | Why it is needed | Form |
|---|---|---|---|
| UI-1 | **Construct specification**: exact input CSV schema (columns, types, encoding), complete validation rules with precedence and canonical reason codes, output SQLite table/column definitions, quarantine file format, fatal-error contract, declared edge-case behavior | Defines the oracle, fixtures, prompts, and reference implementation; sole upstream blocker | Short spec document or direct edits to a provided template |
| UI-2 | **Prompt texts P1, P2, P3**: exact wording per tier, with each tier a strict information-superset of the previous and shared text identical across tiers | Independent variable of the experiment | Three text files |
| UI-3 | **Model and provider**: one provider, one exact model identifier, confirmation that data-use terms permit sending experimental prompts | Fixes the generative mechanism (protocol §7) | Name + identifier |
| UI-4 | **Sampling configuration**: temperature, top-p, max tokens, seed policy, system prompt (if any) | Part of frozen generation configuration | Values for `experiment.json` |

### Tier B — required before the freeze gate / first retained generation

| ID | Input | Why it is needed | Form |
|---|---|---|---|
| UI-5 | **Per-condition sample size** `n` (protocol suggests 30-90 total) with one-sentence rationale and confirmation of rate-limit and cost headroom | Determines schedule and cost | Integer + sentence |
| UI-6 | **Evaluation timeout** per candidate (suggested default: 60 s) | Execution control | Integer seconds |
| UI-7 | **Interpreter + dependency vocabulary**: Python version (3.11+ per protocol) and the package list available to candidates (suggested default: standard library only — `csv`, `sqlite3`, `json`) | Frozen environment (AD-03); affects prompt wording | Version + package list |
| UI-8 | **Secondary coarse-graining definition**: rule mapping the primary probe vector to a small set of interpretable categories (suggested default: outcome-category + failure-stage grouping) | AD-08 requires it frozen before sampling | Short rule statement |
| UI-9 | **Approval of defaults**: extraction rule (IR-3), entropy log base (suggested: base 2), success criterion (all tests pass, zero skips), interval method (Wilson) | Declared-choice items the harness otherwise defaults | Approve or override each |

### Tier C — operational (needed at run time, never stored in the repository)

| ID | Input |
|---|---|
| UI-10 | API credential for the selected provider, supplied via environment variable; SHALL NOT appear in `experiment.json`, code, or results |

A Tier A/B item may be satisfied by explicitly accepting a documented default where one is suggested above. Acceptance SHALL be recorded in the configuration or an accompanying decision note so the choice is traceable.

---

## 5. Implementation Order

```text
Step 1  Scaffold project, common.py (hashing, JSONL, IDs), experiment.json schema
Step 2  [after UI-1] Reference implementation + mutants + fixtures
Step 3  [after UI-1] Frozen pytest oracle (test_construct.py)
Step 4  Evaluation harness; validate via IR-6 (oracle vs reference/mutants)
Step 5  [after UI-3, UI-4] Generation harness; dry-run 1-2 throwaway calls per condition
Step 6  Analysis script; validate against dry-run + reference/mutant records
Step 7  [after all Tier A/B inputs] Freeze, hash, record generation_config_id + apparatus_id
Step 8  Collection run
```

Steps 1 and 4-6 can proceed with placeholder values; steps 2-3 are blocked on UI-1; step 8 is blocked on the freeze gate.

---

## 6. Freeze Gate

Collection begins only when all of the following hold:

- [ ] All Tier A and Tier B inputs supplied or defaults explicitly accepted.
- [ ] Oracle passes reference implementation and fails all mutants **through the evaluation harness** (IR-6).
- [ ] Full dry run (generate → extract → evaluate → analyze) completed for at least one throwaway realization per condition; dry-run artifacts marked excluded.
- [ ] `generation_config_id` and `apparatus_id` computed and recorded; all frozen components hashed.
- [ ] Condition schedule generated from a recorded seed.
- [ ] RESOLUTIONS-3 §13 acceptance checklist reviewed against the actual repository.

After the gate, change consequences are phase-scoped per IR-1.4:

- **Generation configuration change** → new `generation_config_id` → new generation dataset. Archived realizations from the prior identity remain valid under that identity.
- **Evaluation apparatus change** (including harness bug fixes) → new `apparatus_id` → reevaluate archived realizations; no regeneration required or implied. Prior evaluation records are retained; interpretation-affecting changes are documented. This is the reprocessing capability Architecture B exists to provide — it is not a license to revise the apparatus until results look right; the frozen protocol remains authoritative (ARCHITECTURE-2 §8).
- **Analysis change** → new analysis outputs with recorded script revision; no upstream records touched.

No silent pooling across differing identities in either dimension.

---

## 7. Explicit Out-of-Scope Confirmations

Restating the boundaries most at risk of scope creep during implementation:

- No refinement/repair loops, multi-model support, or retry-until-pass logic.
- No database, web UI, dashboard, API service, or plugin system.
- No container or custom sandbox framework; subprocess + temp directory + timeout suffices for the pilot.
- No structural/AST classification before pilot data collection.
- No entropy-estimation machinery beyond plug-in estimates with documented caveats.
- No test-suite generality beyond the single bounded ETL construct.

> Build the research instrument, not a production platform (RESOLUTIONS-3, final constraint).
