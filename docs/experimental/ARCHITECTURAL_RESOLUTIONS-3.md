# Pilot Experiment: Implementation Architecture and Requirements

**Status:** Accepted architectural decisions  
**Audience:** Developer AI agents and human implementers  
**Authority:** This document governs implementation architecture; the frozen experimental protocol governs scientific definitions, construct, prompts, and analyses.  
**Purpose:** Build the smallest reproducible pilot apparatus that preserves experimental validity. This is a research study, not a production application.

## 1. Governing principles

1. Preserve scientific controls, original observations, and traceability.
2. Prefer simple Python modules and ordinary files over generalized infrastructure.
3. Do not silently modify scientific specifications to accommodate implementation convenience.
4. Distinguish **required experimental behavior** from **optional engineering choices**.
5. Do not add deferred research arms or features from older design documents unless explicitly approved.
6. If an implementation detail is unspecified, choose the least complex solution consistent with these constraints and document the choice.

## 2. Locked decisions

| ID | Decision | Status |
|---|---|---|
| AD-01 | Separate generation, evaluation, and analysis into logical phases | ACCEPTED |
| AD-02 | Persist raw, immutable generation artifacts before evaluation | ACCEPTED |
| AD-03 | Use one frozen Python/dependency environment; no dynamic installs | ACCEPTED |
| AD-04 | Evaluate sequentially in fresh subprocesses and temporary workspaces; no mandatory containers | ACCEPTED |
| AD-05 | Use filesystem artifacts, JSONL records, and CSV/JSON analytical outputs; no database | ACCEPTED |
| AD-06 | Use one human-readable config, three frozen prompt files, frozen oracle/probes, and SHA-256 identifiers | ACCEPTED |
| AD-07 | Define behavioral equivalence using finite, predetermined, normalized probe outcomes | ACCEPTED |
| AD-08 | Full probe-response vector is primary; deterministic coarse-graining is secondary | ACCEPTED |
| AD-09 | Binary oracle success may be derived from the same frozen probe apparatus | ACCEPTED |
| AD-10 | Pilot sample size may be small; randomize/interleave generation conditions to reduce temporal confounding | ACCEPTED |

## 3. Required workflow and phase boundary

```text
Frozen specification + prompts + model settings
                    |
                    v
            PHASE 1: GENERATE
            - issue independent calls
            - preserve raw responses
            - record generation metadata
                    |
                    v
         IMMUTABLE GENERATION ARTIFACTS
                    |
                    v
            PHASE 2: EVALUATE
            - load archived response
            - deterministic code extraction
            - fresh workspace and subprocess
            - execute frozen probes
            - record normalized outcomes
            - derive success and signatures
                    |
                    v
             EVALUATION RECORDS
                    |
                    v
             PHASE 3: ANALYZE
            - success proportions
            - behavioral distributions
            - empirical entropy
            - uncertainty and comparisons
```

**Mandatory boundary:** Evaluation must be runnable entirely from archived generation artifacts without issuing model calls. Analysis must be runnable entirely from persisted evaluation records. The phases may be functions/modules in one Python project; separate services are not required.

## 4. Generation requirements

- Use exactly the frozen prompts, assigned conditions, model identifier, and generation settings.
- Preserve the **raw provider response**, without editing or overwriting it.
- Assign a unique `realization_id` to every requested realization and link it to a `condition_id` and `config_id`.
- Record timestamp, generation status, model/provider metadata when available, and request/response identifiers when available.
- Record generation failures explicitly; do not silently replace or discard them.
- Randomize or interleave prompt conditions to avoid systematic condition-by-time ordering.
- Do not execute, test, repair, refine, or use evaluation feedback during generation.
- No iterative generation arm, multi-model orchestration, or automatic retry-until-success policy. Technical API retries, if needed, must be logged and must not select on construct quality.

## 5. Immutable artifacts and deterministic extraction

- Store raw responses separately from extracted executable code.
- Extraction rules must be frozen and deterministic; extraction failures must be recorded.
- Use content hashes (SHA-256) for raw responses and key specification components.
- Never overwrite archived realizations. If a derived executable is regenerated, retain the original raw response and record the extraction-rule version.
- Use stable identifiers and references instead of duplicating raw source in evaluation records.

## 6. Evaluation and execution isolation

**Minimum implementation:** sequential evaluation; fresh subprocess and unique temporary working directory for each realization; fixed interpreter and dependencies; explicit timeout; stdout, stderr, exit status, and probe outcomes captured; cleanup after evaluation.

- Launch a fresh interpreter process for every realization; do not reuse mutable Python interpreter state.
- Keep fixtures and the oracle/probe suite frozen and identical across conditions.
- Enforce timeout and terminate remaining child processes where practical.
- Use OS-level memory/CPU limits where available without building a custom sandbox framework.
- Run under a restricted account or dedicated experimental machine where practical. **A subprocess and temporary directory are not security sandboxes**; generated code retains the permissions of its process account.
- Avoid access to credentials, sensitive host data, and unnecessary network resources.
- Do not allow generated code to install packages or alter the dependency environment.
- Distinguish at least: `construct_failure`, `realization_execution_failure`, `infrastructure_failure`, and `success`. A timeout or syntax error caused by the realization is not automatically an infrastructure failure.
- An infrastructure failure may be reevaluated with the same archived realization; record the new evaluation separately.

**Not required:** Docker, Kubernetes, distributed workers, container orchestrators, a custom security-policy engine, or parallel execution.

## 7. Frozen dependency environment

- Define the permitted Python interpreter version and available packages in the experimental configuration or associated lockfile.
- All realizations receive the same environment; record its identifier or hash.
- No `pip install`, dynamic dependency resolution, or runtime package acquisition by generated implementations.
- Missing imports for packages outside the permitted environment are realization execution failures under the stated construct environment.
- Do **not** force implementations to use identical algorithms or subsets of permitted libraries. The vocabulary is fixed; composition may vary.

## 8. Oracle, probes, and behavioral signatures

Let `P = (p1, ..., pk)` be the frozen finite probe suite and `O(x, pi)` the normalized observed outcome for realization `x` on probe `pi`.

```text
B_P(x) = (O(x,p1), ..., O(x,pk))
x ~_P y  iff  B_P(x) == B_P(y)
```

- **Primary signature:** complete ordered vector of normalized probe outcomes.
- **Secondary signature:** a frozen deterministic aggregation of the primary signature into interpretable categories.
- **Success:** binary oracle result derived from the same frozen apparatus, where the protocol permits.
- Freeze probe order, expected outputs, normalization rules, and treatment of exceptions/timeouts before experimental sampling.
- Preserve individual probe results so signatures can be reconstructed.
- Do not claim equivalence outside the finite probe suite, independent validation, or entropy intrinsic to arbitrary programs.
- Different signature granularities can change condition comparisons, not merely absolute entropy. Report whether key relationships persist under the predefined coarse-graining, without turning this into a separate research program.

## 9. Filesystem persistence

Suggested minimal layout (names may vary; logical separation must remain):

```text
experiment/
  config/
    experiment.json
    prompts/p1.txt
    prompts/p2.txt
    prompts/p3.txt
  tests/
    test_construct.py
  harness/
    generate.py
    evaluate.py
    analyze.py
  results/
    generations/
      manifest.jsonl
      artifacts/
    evaluations/
      evaluation_v1.jsonl
    analyses/
```

- Generation manifest: one record per realization/request, including status and artifact paths/hashes.
- Evaluation JSONL: one record per evaluation attempt, referencing `realization_id`, `config_id`, and `apparatus_id` or version, with probe outcomes, signature, status, and captured diagnostics.
- Analysis outputs: derived CSV/JSON and, where useful, figures; retain analysis parameters or script revision for reconstruction.
- Append rather than overwrite evaluation records when rerunning an apparatus or fixing a harness issue.
- Ensure completed JSONL records are written atomically or recoverably; an interrupted run must not silently corrupt prior observations.
- No SQL database, ORM, migration system, provenance service, or event-sourcing framework.

## 10. Configuration identity and freezing

- Use one human-readable configuration file for the pilot settings.
- Store the three prompt conditions in separate files.
- Freeze the test/probe suite and outcome-normalization rules.
- Compute SHA-256 hashes for the exact bytes of the configuration and relevant frozen components. Define a deterministic combined `config_id` (for example, hash a canonical manifest listing component names and hashes in sorted order).
- Record `config_id` with every realization; record evaluation apparatus identity with every evaluation.
- Any substantive change to frozen components produces a new identity and must be documented. Do not silently combine results across differing experimental configurations.
- Keep provider-reported model metadata and generation timestamps; a nominal model name alone does not guarantee provider-side immutability.

## 11. Analysis scope

Minimum analysis should support:

1. Success fraction by prompt condition, with uncertainty appropriate to the pilot.
2. Counts and proportions of observed primary behavioral signatures.
3. Empirical Shannon entropy of those signatures by condition.
4. The same descriptive comparisons for the predefined secondary coarse-graining.
5. Clear identification of realization failures versus apparatus failures.
6. Reproducible plots/tables from archived evaluation records.

Do not treat low sample size as a reason to enlarge the infrastructure. Avoid strong claims about unseen classes, asymptotic entropy, or statistically established effects without supporting evidence. Success is a coarse-graining of the probe response vector when both derive from the same apparatus; do not claim independent predictive validation from this fact alone.

## 12. Explicit non-goals

- Production-grade extensibility, multi-user operations, dashboards, APIs, or generalized orchestration.
- Multiple model providers or iterative repair arms.
- Dependency discovery or installation by generated realizations.
- Separate hidden and visible test systems.
- Exhaustive behavioral equivalence or ideal-construct epistemic error modeling.
- Structural/AST classification as a prerequisite to pilot data collection.
- Advanced entropy estimation machinery or large-sample guarantees.
- A database or distributed execution infrastructure.

## 13. Implementation fidelity acceptance checklist

- [ ] Generation runs without evaluation.
- [ ] Evaluation runs without model API access, using archived raw outputs.
- [ ] Analysis runs without generation or evaluation.
- [ ] Raw responses remain unchanged after evaluation.
- [ ] Every realization has a unique ID, condition, configuration identity, and archived raw response or explicit failure record.
- [ ] Generation order is randomized/interleaved and recorded.
- [ ] Code extraction is deterministic and version-identifiable.
- [ ] Each evaluation uses a fresh subprocess and temporary workspace.
- [ ] Interpreter/dependencies are fixed; dynamic installation is disabled.
- [ ] Timeouts and process termination are handled; diagnostic output is preserved.
- [ ] Oracle/probe suite and normalization are frozen and identifiable.
- [ ] Individual probe outcomes, full signature, coarse signature, and binary success are reconstructible.
- [ ] Construct, execution, and infrastructure failures are distinguishable.
- [ ] Evaluation reruns do not overwrite prior records.
- [ ] JSONL records and artifact hashes allow reconstruction of results.
- [ ] No unapproved production infrastructure or deferred experimental features have been introduced.

## 14. Instructions to developer agents

Before implementing or refactoring:

1. Compare the actual repository against each requirement above.
2. Classify each finding as **conformant**, **missing**, **nonconformant**, or **unnecessary complexity**.
3. Prefer deleting obsolete scaffolding and simplifying existing modules over adding compatibility abstractions.
4. Preserve already-correct code and scientific definitions.
5. Do not infer unspecified scientific decisions from implementation convenience; surface material ambiguities for adjudication.
6. Implement the smallest coherent end-to-end path, then test generation persistence, replayable evaluation, and reproducible analysis.
7. Report what changed, what was tested, and what remains unresolved. Do not claim implementation fidelity without inspecting the repository and executing relevant checks.

> **Final constraint:** Logical experimental separation is mandatory. Architectural elaboration is not. Build the research instrument, not a production platform.
