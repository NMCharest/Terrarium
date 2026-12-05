## Architectural Decision: Separation of Generation and Evaluation

**Status:** ACCEPTED  
**Scope:** Pilot experiment  
**Decision:** Adopt Architecture B: Separated Generation and Evaluation  
**Priority:** Required for implementation fidelity

### 1. Architectural Principle

The pilot experiment SHALL separate software realization generation from
the subsequent execution, evaluation, classification, and analysis of those
realizations.

Generation and evaluation constitute distinct experimental phases,
separated by a persistent, immutable record of generated artifacts.

This separation is a requirement of experimental integrity, not a
requirement for independent applications, services, or elaborate
software infrastructure.

### 2. Required Experimental Workflow

The experiment SHALL follow this logical sequence:

    Phase 1: Generation
        |
        |-- Load frozen experimental specifications
        |-- Generate software realizations
        |-- Record generation metadata
        |-- Preserve unmodified model outputs
        |
        v
    Immutable Generation Artifacts
        |
        v
    Phase 2: Evaluation
        |
        |-- Load archived realizations
        |-- Execute realizations under controlled conditions
        |-- Apply frozen oracle/probe suite
        |-- Record individual probe outcomes
        |-- Derive behavioral signatures
        |-- Determine construct success
        |
        v
    Evaluation Records
        |
        v
    Phase 3: Analysis
        |
        |-- Estimate success probabilities
        |-- Characterize behavioral distributions
        |-- Estimate behavioral entropy
        |-- Compare experimental conditions
        |-- Quantify sampling uncertainty

### 3. Generation Phase

The generation phase SHALL:

1. Use the frozen experimental prompts and model configuration.
2. Generate independent software realizations under the assigned
   experimental conditions.
3. Preserve each raw model response without modification.
4. Assign each realization a unique identifier.
5. Record the experimental condition and available generation metadata.
6. Persist generated artifacts before evaluation begins.

Generation order SHOULD be randomized or interleaved across experimental
conditions to reduce potential temporal confounding.

The generation phase SHALL NOT:

- Execute generated software.
- Evaluate construct compliance.
- Classify behavioral outcomes.
- Modify subsequent prompts based on evaluation results.
- Automatically repair or refine generated implementations.

Generation failures SHALL be recorded rather than silently discarded.

### 4. Immutable Artifact Boundary

The boundary between generation and evaluation SHALL consist of
persisted generation artifacts.

At minimum, each artifact SHALL preserve:

- Unique realization identifier.
- Experimental condition identifier.
- Exact prompt or immutable prompt reference.
- Model identifier and available configuration metadata.
- Raw model response.
- Generation timestamp.
- Generation status.
- Available provider response metadata.

Artifacts SHALL NOT be overwritten during evaluation.

Content hashes SHOULD be recorded to support integrity verification.

Any extraction of executable code from raw model responses SHALL be
deterministic and reproducible.

The original response SHALL remain available independently of the
extracted executable representation.

### 5. Evaluation Phase

The evaluation phase SHALL operate exclusively on persisted generation
artifacts.

It SHALL:

1. Load the archived realization.
2. Prepare the executable representation using frozen extraction rules.
3. Execute the realization under controlled, isolated conditions.
4. Apply the predetermined oracle/probe suite.
5. Record normalized outcomes for individual probes.
6. Derive the full behavioral signature.
7. Determine binary construct success.
8. Persist evaluation results separately from generation artifacts.

The evaluation phase SHALL NOT modify archived model outputs.

Evaluation failures, including infrastructure failures, SHALL be
distinguishable from observed construct failures.

### 6. Behavioral Characterization

The primary behavioral representation SHALL be the complete normalized
probe-response signature.

A secondary, coarse-grained behavioral classification MAY be derived
from that signature.

Both representations SHALL be defined by frozen, deterministic rules.

The oracle and behavioral characterization MAY use the same frozen
test apparatus.

No independent validation apparatus is required for the pilot.

### 7. Analysis Phase

Analysis SHALL operate on persisted evaluation records.

The analysis phase SHALL support:

- Estimation of construct success probability.
- Characterization of behavioral class distributions.
- Estimation of empirical behavioral entropy.
- Comparison of distributions across prompt conditions.
- Assessment of uncertainty appropriate to the pilot sample size.

Analytical procedures SHALL NOT modify generation artifacts or
evaluation observations.

Alternative analytical methods MAY be applied to the same archived
observations without repeating generation.

### 8. Reproducibility and Reprocessing

The architecture SHALL permit evaluation and analysis to be repeated
without issuing additional model-generation requests.

Evaluation records SHOULD identify the versions or hashes of the
evaluation apparatus used to produce them.

If evaluation logic is corrected or revised:

1. Original generation artifacts SHALL remain unchanged.
2. Previous evaluation results SHALL remain identifiable.
3. Revised evaluations SHALL be distinguishable from earlier evaluations.
4. Changes affecting experimental interpretation SHALL be documented.

This capability does not imply that evaluation specifications may be
changed arbitrarily during the experiment.

The frozen experimental protocol remains authoritative.

### 9. Implementation Simplicity

Logical separation SHALL NOT be interpreted as a requirement for
physical or infrastructural separation.

The pilot MAY implement all phases within one Python project.

Acceptable implementations include:

- Separate Python functions.
- Separate modules.
- Sequential command-line operations.
- A single orchestrating script with explicit phase boundaries.

The following are NOT required:

- Microservices.
- Distributed task queues.
- Workflow orchestration frameworks.
- Database servers.
- Plugin architectures.
- Generalized experiment-management platforms.

Simple filesystem persistence using ordinary files and structured
metadata is sufficient, provided artifact integrity and traceability
are maintained.

### 10. Scientific Rationale

The separation provides four essential guarantees:

**Independence of generation from evaluation**

Evaluation results cannot influence subsequent realizations through
an automated feedback mechanism.

**Preservation of experimental observations**

Generated realizations remain available as originally produced.

**Reproducibility of measurement**

Evaluation procedures can be repeated against identical archived
realizations.

**Separation of experimental failure modes**

Generation failures, execution failures, construct failures, and
analytical failures can be distinguished.

These guarantees support experimental validity without requiring
unnecessary software engineering complexity.

### 11. Explicit Non-Goals

This architectural decision does not require:

- Perfect reproducibility of stochastic model generation.
- Multiple model providers.
- Iterative refinement or repair loops.
- Independent oracle and behavioral probe suites.
- General-purpose experiment orchestration.
- Production-scale infrastructure.
- A comprehensive theory of measurement uncertainty.

These concerns remain outside the pilot unless separately justified.

### 12. Acceptance Criteria

The architectural decision is satisfied when:

- [ ] Generation can run without invoking evaluation.
- [ ] Raw model outputs are persisted before evaluation.
- [ ] Generated artifacts remain unchanged after persistence.
- [ ] Evaluation can run using only archived realizations.
- [ ] Evaluation results are stored separately.
- [ ] Behavioral signatures are reproducibly derived from probe outcomes.
- [ ] Analysis can run without model-generation requests.
- [ ] Every result is traceable to its realization and condition.
- [ ] Evaluation failures are distinguishable from construct failures.
- [ ] Reprocessing does not destroy previous experimental records.

### 13. Final Architectural Constraint

The implementation SHALL preserve separation of experimental
responsibilities while minimizing unnecessary software abstractions.

**Logical separation is mandatory. Architectural elaboration is not.**

The governing principle is:

> Preserve the experimental boundaries necessary for scientific
> validity, but introduce no infrastructure complexity without a
> corresponding experimental requirement.