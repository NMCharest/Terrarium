# EXPERIMENTAL_REQUIREMENTS-6: Implementation Requirements and Required User Inputs (Revised Construct)

**Status:** Draft for investigator review
**Sequence:** Follows EXPERIMENTAL_NEXT_DRAFT-5 (construct simplification). **Supersedes EXPERIMENTAL_REQUIREMENTS-4**, which targeted the CSV-to-SQLite ETL construct; requirements-4 remains in the record as history only.
**Authority:** ARCHITECTURAL_RESOLUTIONS-3 governs architecture (AD-01 through AD-10, unchanged). NEXT_DRAFT-5 §3 is a **proposed** construct contract requiring investigator approval; nothing in this document treats it as frozen.
**Scope rule:** Pilot research instrument only.

---

## 1. Purpose and What Changed

This revision reflects the accepted scope simplification in NEXT_DRAFT-5:

| Aspect | Requirements-4 (superseded) | Requirements-6 (this document) |
|---|---|---|
| Construct | File-based ETL: CSV → SQLite + quarantine file | Pure function `process_records(records: list[dict]) -> dict`, JSON-in/JSON-out, no I/O |
| Fixtures | CSV files, SQLite goldens, quarantine goldens | In-test JSON values only; no fixture files required |
| Candidate environment | TBD package list | Python standard library only; no external packages |
| Construct spec input (UI-1) | Written from scratch by investigator | Drafted in NEXT_DRAFT-5 §3; investigator **adjudicates** the short list in §3.4 |
| Identities | `generation_config_id`, `apparatus_id` | Same, plus explicit `analysis_version` |
| Evaluation workspace | Temp dir with input/output/DB files | Temp dir with candidate file only; probes pass values in memory |

Everything else — phase separation, immutable artifacts, JSONL persistence, subprocess isolation, frozen probe apparatus, three prompt conditions, small-N analysis — carries forward unchanged.

---

## 2. Deliverable Overview

One Python project, three sequentially runnable phases (layout per NEXT_DRAFT-5 §7; names may vary, logical separation may not):

```text
experiment/
  config/
    experiment.json          # single human-readable configuration
    prompts/p1.txt           # frozen prompt, condition P1 (minimal)
    prompts/p2.txt           # frozen prompt, condition P2 (intermediate)
    prompts/p3.txt           # frozen prompt, condition P3 (detailed)
  construct/
    SPECIFICATION.md         # approved construct contract (normative)
    reference.py             # hand-written passing implementation
    defective/               # 2+ deliberately failing variants
  tests/
    test_construct.py        # frozen pytest probe/oracle suite
  harness/
    generate.py              # Phase 1
    evaluate.py              # Phase 2
    analyze.py               # Phase 3
    common.py                # hashing, IDs, JSONL I/O
  results/
    generations/
      manifest.jsonl
      artifacts/             # raw responses + extracted code, by realization_id
    evaluations/
      evaluation_v1.jsonl
    analyses/
  requirements.lock          # harness dependencies only; candidates get stdlib
```

No database, services, containers, parallelism, orchestration, repair loops, or multi-model support.

---

## 3. Implementation Requirements

### IR-1 Configuration and identity (AD-06; phase-scoped)

1. `experiment.json` SHALL contain: model identifier, provider, sampling parameters, per-condition sample size, evaluation timeout, interpreter version, and paths to frozen components.
2. The harness SHALL compute SHA-256 hashes of exact file bytes and maintain **three** scoped identities:
   - **`generation_config_id`** — prompt files, model identifier and sampling parameters, interpreter version (part of the construct environment stated in prompts), per-condition sample size, schedule seed. Change → new generation dataset.
   - **`apparatus_id`** — probe suite (`test_construct.py`), outcome-normalization rules, extraction-rule version, evaluation timeout, harness version. Change → new evaluation version over existing archived realizations; no regeneration required.
   - **`analysis_version`** — analysis script revision and parameters. Change → new analysis outputs only.
3. Generation records carry `generation_config_id`; evaluation records carry `generation_config_id` + `apparatus_id`; analysis outputs carry all three.
4. No silent pooling across differing identities in any dimension. Cross-apparatus comparison is permitted only as an explicit, labeled comparison.
5. `construct/SPECIFICATION.md` is normative input to both prompts and probes; its hash SHALL be recorded in both identity manifests so a contract change is visible in both dimensions.

### IR-2 Generation phase (`generate.py`)

Unchanged in substance from requirements-4:

1. Per realization: UUID `realization_id`; condition drawn from a precomputed randomized/interleaved schedule generated once from a recorded seed (AD-10); one independent API call; persist before continuing.
2. Persist verbatim raw response (separate file) plus condition, `generation_config_id`, timestamp, status, and available provider metadata, appended to `manifest.jsonl`.
3. Explicit failure records for API errors/empty responses; no silent retry or discard; technical retries logged and content-blind.
4. No execution, evaluation, repair, or evaluation feedback during generation; `generate.py` SHALL NOT import evaluation code.

### IR-3 Deterministic extraction

1. Frozen rule (default, subject to UI-6): take the **first fenced `python` code block**; if no fence is present, treat the entire response as source. Prompts instruct the model to return exactly one fenced block (NEXT_DRAFT-5 §6), making the fallback rare.
2. Extraction is re-runnable from archived raw responses and carries a version identifier inside `apparatus_id`.
3. Extraction failure is a recorded outcome (`extraction_failure`), never repaired by hand or by code.

### IR-4 Evaluation phase (`evaluate.py`)

1. Operates solely on archived artifacts; no network or credentials.
2. Per realization, sequentially: fresh temporary directory containing only the extracted candidate; fresh subprocess with the pinned interpreter running the frozen pytest suite against the candidate (import by fixed module path); configured timeout; capture stdout/stderr/exit status and machine-readable per-test outcomes; cleanup.
3. Because the construct is a pure in-memory function, probes SHALL construct inputs and compare outputs as JSON-compatible Python values inside the test suite. No fixture files, no filesystem assertions, no golden databases.
4. Probes SHOULD verify, where cheap: output equality under the approved comparison policy, input nonmutation, and deterministic repeated calls (NEXT_DRAFT-5 §4). No general purity instrumentation — purity violations beyond these checks are out of pilot scope.
5. Outcome taxonomy (minimum): `success`, `construct_failure`, `realization_execution_failure` (import error, missing/wrong-signature function, timeout, crash), `infrastructure_failure`, `extraction_failure`, `generation_failure`. A candidate-caused timeout or syntax error is not an infrastructure failure.
6. **Primary signature:** ordered vector of normalized per-probe outcomes (AD-07/08). Normalization SHALL map each probe to a stable category (e.g., `pass`, `wrong_output`, `exception:<ClassName>`, `timeout`) and SHALL NOT depend on exception message text, memory addresses, or other nondeterministic diagnostics.
7. **Secondary signature:** frozen deterministic aggregation of the primary vector by failure dimension — schema, numeric, domain, unit, duplicate, plus execution-level categories (per NEXT_DRAFT-5 §4; exact grouping supplied via UI-5).
8. **Binary success:** all probes pass (AD-09).
9. Records appended to versioned JSONL referencing `realization_id`, both identities, probe outcomes, signatures, status, diagnostics. Reevaluation under a corrected apparatus is a first-class operation: rerun any subset of archived realizations into a new `evaluation_vN.jsonl` keyed by the new `apparatus_id`; prior records retained.

### IR-5 Analysis phase (`analyze.py`)

1. Operates solely on persisted evaluation records.
2. Minimum outputs per condition (NEXT_DRAFT-5 §8): first-attempt pass fraction with a simple interval (Wilson suggested); primary-signature counts/proportions; plug-in Shannon entropy of primary and secondary signatures with log base recorded and finite-sample caveat stated; dominant-class and collision probability; failure-category breakdown separating construct / execution / infrastructure failures; one concise table or figure linking condition, success rate, and failure diversity.
3. Outputs are CSV/JSON (figures optional) in `results/analyses/`, stamped with `analysis_version`.
4. No advanced entropy estimators, power analysis, or inferential machinery beyond the preregistered descriptive comparisons. The report SHALL NOT claim the signature independently predicts success, since both derive from the same apparatus.

### IR-6 Apparatus self-validation

Before the freeze gate, executed **through the same evaluation harness** used for real candidates:

1. `reference.py` passes the full frozen suite.
2. Each defective variant (minimum two) fails on its intended probes. Variants SHOULD each target a distinct rule dimension (e.g., one breaking duplicate reservation semantics, one breaking unit conversion).

This validates discrimination, not oracle completeness, and SHALL be documented as such.

### IR-7 Environment and isolation

1. One pinned interpreter version. Candidate code uses the **standard library only**; any other import is a `realization_execution_failure`. `requirements.lock` pins harness-side dependencies (e.g., pytest) and is hashed into `apparatus_id`.
2. Generated code SHALL NOT install packages; no dynamic dependency acquisition.
3. Subprocess + temp dir + timeout is the isolation mechanism; it is not a security sandbox. Run collection under a low-privilege account where practical; keep credentials and sensitive data out of reach. No container or custom sandbox framework.

---

## 4. Required User Inputs

The construct draft in NEXT_DRAFT-5 §3 reduces UI-1 from "write a specification" to "adjudicate a short list." The implementation SHALL NOT treat §3 examples as approved requirements (NEXT_DRAFT-5 §9.1).

### Tier A — blocks completing the construct, probes, and prompts

| ID | Input | Content | Form |
|---|---|---|---|
| UI-1 | **Construct contract adjudication** (NEXT_DRAFT-5 §3.4) | (a) exact schema, ID normalization, extra-field treatment; (b) numeric parsing/comparison policy, incl. bool exclusion, nonfinite, overflow on ×1000, negative zero; (c) error precedence and duplicate-reservation semantics; (d) output shape, ordering, comparison tolerance; (e) malformed top-level input: defined behavior or excluded from domain | Approve/amend each item; result recorded in `construct/SPECIFICATION.md` |
| UI-2 | **Prompt texts P1/P2/P3** derived from the approved contract per the §6 information ladder; identical shared framing and output-format instructions; each tier a strict information-superset | Three files; DevBots may draft, investigator approves | Three text files |
| UI-3 | **Model and provider**: one provider, one exact model identifier, data-use confirmation | — | Name + identifier |
| UI-4 | **Sampling configuration**: temperature, top-p, max tokens, seed policy, system prompt (if any) | — | Values for `experiment.json` |

### Tier B — blocks the freeze gate

| ID | Input | Content | Form |
|---|---|---|---|
| UI-5 | **Secondary coarse-graining rule**: approved grouping of primary-vector outcomes into the failure-dimension categories of NEXT_DRAFT-5 §4 | Suggested default: {schema, numeric, domain, unit, duplicate, ordering/shape, execution-level} | Short rule statement or default acceptance |
| UI-6 | **Approval of harness defaults**: extraction rule incl. no-fence fallback (IR-3), entropy log base (suggested: 2), success = all probes pass, interval method (Wilson), evaluation timeout (suggested: 30 s — the construct is in-memory and fast) | — | Approve or override each |
| UI-7 | **Per-condition sample size** `n` with one-sentence rationale and cost/rate-limit confirmation | Protocol suggests 30–90 total | Integer + sentence |
| UI-8 | **Interpreter version** (3.11+ per protocol) | Stated in prompts and pinned in harness | Version string |

### Tier C — operational, never stored in the repository

| ID | Input |
|---|---|
| UI-9 | API credential for the selected provider, via environment variable only; never in `experiment.json`, code, or results |

Accepting a suggested default satisfies the item; acceptance SHALL be recorded in the configuration or a decision note.

---

## 5. Implementation Order

```text
Step 1  Scaffold project; common.py (hashing, identities, JSONL); experiment.json schema
Step 2  Draft SPECIFICATION.md resolving §3.4 items as *proposals*; present UI-1 choice set
Step 3  [after UI-1] Freeze SPECIFICATION.md; write reference.py + defective variants
Step 4  [after UI-1] Frozen probe suite (test_construct.py) + normalization rules
Step 5  Evaluation harness; validate via IR-6 (reference passes, variants fail, through harness)
Step 6  [after UI-2..4] Generation harness; dry-run 1-2 throwaway calls per condition
Step 7  Analysis script; validate against dry-run + reference/variant records
Step 8  [after all Tier A/B] Freeze, hash, record generation_config_id + apparatus_id
Step 9  Collection run
```

Steps 1-2 and 5-7 proceed with placeholders; steps 3-4 are blocked on UI-1; step 9 is blocked on the freeze gate. The removal of file I/O means no CSV fixture or golden-database work from requirements-4 carries over; any such scaffolding already present SHALL be removed from the active pilot path (NEXT_DRAFT-5 §10).

---

## 6. Freeze Gate

Collection begins only when:

- [ ] Investigator has approved the construct contract (UI-1) and all Tier A/B inputs are supplied or defaults accepted.
- [ ] `reference.py` passes and all defective variants fail, through the evaluation harness (IR-6).
- [ ] Full dry run (generate → extract → evaluate → analyze) completed for ≥1 throwaway realization per condition; dry-run artifacts marked excluded.
- [ ] `generation_config_id` and `apparatus_id` computed; all frozen components hashed; `SPECIFICATION.md` hash present in both manifests.
- [ ] Condition schedule generated from a recorded seed.
- [ ] No obsolete CSV/SQLite/ETL requirements remain in the active pilot path.
- [ ] RESOLUTIONS-3 §13 checklist reviewed against the actual repository.

Post-gate change consequences are phase-scoped per IR-1.2:

- **Generation configuration change** → new `generation_config_id` → new generation dataset; prior realizations remain valid under their original identity.
- **Evaluation apparatus change** (including harness corrections) → new `apparatus_id` → reevaluate archived realizations; no regeneration. Prior evaluation records retained; interpretation-affecting changes documented. This reprocessing capability is not a license to tune the apparatus toward desired results; the frozen protocol remains authoritative.
- **Analysis change** → new `analysis_version` outputs; upstream records untouched.
- **Construct contract change** → appears in both identities (IR-1.5): it redefines both what was asked for and what is measured, and therefore starts a new experiment version.

---

## 7. Explicit Out-of-Scope Confirmations

- No CSV parsing, SQLite, filesystem I/O, or transaction semantics in the construct — removed by NEXT_DRAFT-5.
- No general numeric-semantics framework; one simple deterministic policy per UI-1(b).
- No general purity enforcement beyond the cheap probe-level checks in IR-4.4.
- No refinement/repair loops, multi-model support, retry-until-pass, databases, dashboards, containers, custom sandboxes, structural/AST classification before collection, or advanced entropy estimation.
- No claim of behavioral equivalence beyond the finite probe suite, and no claim of independent predictive validation of the signature.

> **Governing constraint (NEXT_DRAFT-5):** Preserve a controlled, interpretable solution space and a reproducible experimental record. Build the research instrument, not a production platform.
