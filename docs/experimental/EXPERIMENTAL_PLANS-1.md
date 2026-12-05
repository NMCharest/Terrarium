# Low-Resource Pilot Study Protocol for Quantitative AI Orchestration

**Working title:** *Prompt Specification and Software-Realization Distributions in a Bounded Chemical ETL Task*  
**Protocol status:** Draft for collaborator and coding-agent review  
**Study type:** Single-model, repeated-generation feasibility experiment  
**Primary language:** Python 3.11+  
**Operational oracle:** Frozen `pytest` suite  
**Primary aim:** Establish measurability and prompt-tier sensitivity, not validate a universal theory

---

## 1. Study Overview

This pilot will:

1. Hold one chemical-ETL task, one model, one model configuration, one runtime environment, and one test oracle fixed.
2. Vary only the amount of task-relevant specification supplied in three prompt conditions.
3. Generate repeated, independent single-file Python implementations.
4. Execute each implementation in an isolated environment.
5. Define construct success operationally as passing the entire frozen `pytest` oracle.
6. Group implementations into deterministic behavioral classes.
7. Compare prompt conditions using:
   - Oracle-pass probability.
   - Observed behavioral-class distributions.
   - Shannon entropy and simpler diversity measures.
   - Test-failure-pattern frequencies.
8. Add a bounded refinement experiment only after the single-shot measurement system is shown to work.

### Core Pilot Simplification

For this experiment:

\[
A_C(X) \equiv I[T(X)=\mathrm{pass}]
\]

where:

- \(X\) is a generated implementation.
- \(T\) is the frozen test suite.
- \(A_C(X)\) is operational construct success.

The test suite therefore acts as the oracle by experimental stipulation.

This deliberately collapses the distinction between test success and independent construct satisfaction.

Consequently, the study measures success **within the bounded experimental test system**, not independent real-world software correctness.

---

## 2. Experimental Question

> Under one fixed model and one bounded chemical-ETL task, do controlled increases in prompt specification produce measurable changes in oracle-pass probability and the distribution of behavioral software realizations?

A secondary question is:

> Do entropy or simpler diversity statistics describe consequential differences among prompt conditions that are not already apparent from pass probability alone?

---

## 3. Relationship to the Broader Research Program

The broader theoretical framework treats AI-assisted software construction as an information-constrained realization process.

A prompt-model interaction induces a distribution over possible software realizations:

\[
X \sim P(X \mid P,M,C)
\]

where:

- \(P\) is the prompt.
- \(M\) is the model.
- \(C\) is the intended construct.
- \(X\) is the realized implementation.

Because raw source-code differences include many scientifically irrelevant variations, implementations are projected into a behavioral quotient:

\[
B:X\rightarrow\mathcal B
\]

and the empirical realization distribution becomes:

\[
P(B(X)\mid P,M,C).
\]

The pilot investigates whether this distribution can be measured economically and whether it responds systematically to controlled changes in specification.

The experiment does **not** attempt to measure conditional Kolmogorov complexity directly.

Rather, empirical realization entropy is treated as an ensemble-level quantity that may eventually help characterize how effectively a prompt-model interaction constrains consequential implementation degrees of freedom.

---

## 4. Hypotheses

### H1 — Measurable Realization Distribution

Repeated generations under a fixed prompt condition will produce recurring behavioral classes:

\[
B(X)\sim P(B\mid P=p,M=m,C=c).
\]

If nearly every realization is behaviorally unique, the proposed quotient or available sample size may be inadequate.

---

### H2 — Prompt-Specification Sensitivity

At least one component of the realization distribution will differ across the three prompt conditions.

That difference may appear in:

- Oracle-pass probability.
- Behavioral-class frequencies.
- Failure-pattern frequencies.
- Realization entropy.
- Dominant-class probability.
- Collision probability.

---

### H3 — Oracle-Success Sensitivity

Oracle-pass probability will differ across prompt conditions:

\[
q_p=P(T(X)=\mathrm{pass}\mid P=p,M=m).
\]

The expected, but not definitionally required, ordering is:

\[
q_{P3}\ge q_{P2}\ge q_{P1}.
\]

Failure to observe this ordering is scientifically informative.

---

### H4 — Entropy Is Not Sufficient for Success

Low realization entropy does not necessarily imply high oracle success.

A prompt may consistently induce the same failing implementation.

Therefore:

\[
H(B(X))\downarrow
\]

does not imply:

\[
P(T(X)=\mathrm{pass})\uparrow.
\]

---

### H5 — Incremental Descriptive Value

Realization diversity or behavioral-class composition may reveal distinctions not captured by oracle-pass probability alone.

The strongest pilot result would therefore not simply be:

\[
H(B(X))\downarrow
\]

and:

\[
q\uparrow.
\]

Rather, it would show that distributional measurements distinguish prompt conditions in ways that simple pass/fail frequency does not.

---

## 5. Model-Space Constraint

The pilot will use exactly **one model**.

The purpose is not to compare models.

The purpose is to determine whether realization distributions can be measured under one controlled model-task system.

Changing the model creates a new experiment version.

---

## 6. Model-Access Options

Several low-friction access strategies are suitable.

### Option A — Low-Cost Hosted Developer API

Use a mainstream hosted model with:

- Simple Python API access.
- Low or zero pilot-scale token cost.
- Stable model identifier.
- Returned model-version metadata where available.
- Sufficient coding capability for the bounded ETL task.

**Advantages**

- Minimal infrastructure.
- No local GPU requirement.
- Easy for collaborators to reproduce.
- Low setup cost.

**Disadvantages**

- Provider-side model changes may occur.
- Exact stochastic replay may not be possible.
- Rate limits and data-use terms depend on provider and account tier.

**Recommended primary strategy** for the initial feasibility experiment.

---

### Option B — Paid Hosted API with Stronger Sampling Controls

Use a hosted model/API that exposes controls such as:

- Seed where supported.
- Temperature.
- Top-p.
- Model-version or backend metadata.

**Advantages**

- Better experimental metadata.
- Potentially stronger reproducibility controls.
- Minimal local infrastructure.

**Disadvantages**

- Requires billing.
- Exact determinism may still not be guaranteed.
- Provider infrastructure remains outside investigator control.

**Recommended fallback** if the primary low-cost API proves unsuitable.

---

### Option C — Local Open-Weight Model

Run one fixed open-weight coding-capable model through a local runtime such as Ollama or an equivalent inference system.

Freeze:

- Model weights.
- Runtime version.
- Prompt template.
- Seed.
- Temperature.
- Context size.
- Sampling parameters.

**Advantages**

- Maximum control over the model environment.
- No marginal API token cost.
- Strongest ability to freeze the complete inference stack.
- No external transmission of experimental prompts or artifacts.

**Disadvantages**

- Requires suitable local hardware.
- More setup and maintenance.
- Local inference performance may become an experimental bottleneck.
- Model capability may differ substantially from hosted frontier systems.

This is attractive if suitable hardware already exists but should not become a prerequisite for the pilot.

---

## 7. Recommended Model Strategy

### Primary

Use one inexpensive hosted coding-capable model through a stable developer API.

Selection criteria:

1. Easy API access.
2. Low pilot-scale cost.
3. Adequate Python coding capability.
4. Stable model identifier.
5. Ability to record model/version metadata.
6. Acceptable data-use terms.
7. Sufficient rate limits for approximately 30–90 generations.

### Fallback

Use one paid hosted API with stronger sampling controls.

### Optional Reproducibility Route

Use one locally hosted open-weight model if suitable hardware and investigator time are already available.

### Protocol Rule

Once experimental collection begins:

> **The selected model, provider, API version, and generation configuration must remain fixed.**

Any model change creates a new experimental dataset.

---

## 8. Benchmark Construct

The benchmark is a bounded Python ETL task involving chemical data.

It is selected because it is:

- Small enough for repeated generation.
- Deterministically executable.
- Rich enough to permit multiple implementation strategies.
- Familiar enough to permit rigorous test construction.
- Capable of exposing specification-dependent implementation differences.

---

## 9. Candidate Entrypoint

Every generated candidate must consist of exactly one Python source file exposing:

```python
def run_etl(
    csv_path: str,
    db_path: str,
    quarantine_path: str,
) -> None:
    ...