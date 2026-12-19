# Terrarium Pilot Study: Quantifying Prompt-Conditioned Software Realization

**Research output 01 | Discussion draft v0.1 | 7 December 2026**  
**Status:** For scientific review and refinement, not a peer-reviewed publication or validated general theory.  
**Study boundary:** Fixed-model, single-pass generation of a bounded Python filtering construct under nine concrete prompt conditions.

## Executive summary

AI-assisted software construction is commonly assessed through isolated examples and qualitative judgments of prompt quality. Terrarium asks whether the outputs of a fixed generative model can instead be studied as an empirical ensemble, and whether changing knowledge-bearing prompt content measurably reshapes that ensemble. The pilot built a modular, read-only analysis workflow and sampled **2,000 materialized implementations per condition** across a **3 × 3 design** crossing declared ontological and objective guidance levels (18,000 realizations in the reported run).

The results reveal large, structured differences among prompt-conditioned outcome distributions. Complete finite-probe acceptance ranges from **0% to 2.70%**, while exception-obstructed outcomes and behavioral diversity vary considerably. The largest observed redistribution does not necessarily improve acceptance. In the highest declared ontological row, P8 has **89.65%** exception-obstructed outcomes and no observed complete successes, whereas P9 has **35.70%** exception obstruction and **2.70%** complete successes. These results show why a single success rate or scalar entropy is inadequate to characterize the observed system.

**Conservative conclusion:** Nothing observed in this pilot decisively rules out the proposed distributional and knowledge-mediated descriptions. Several central empirical premises are directly supported: prompt-conditioned realization distributions can be measured, they differ systematically among concrete interventions, and their goal-relative consequences are not captured by diversity alone. The experiment does **not** establish a unique theory of learning, identify internal knowledge representations, or demonstrate generality across models, tasks, or prompt paraphrases.

## 1. Motivation and research question

The original intuition was that the information, semantic relationships, and goal relevance communicated through a prompt could affect the space of implementations a model is likely to produce. Refinement against established information theory and statistical learning led to a more defensible empirical object: **the probability distribution of materialized code and its observable behavioral classes, conditional on a prompt and fixed model**.

The pilot's primary question was:

> Can a bounded, reproducible prompt-perturbation experiment measure meaningful changes in the distribution of generated software outcomes, beyond qualitative impressions of prompt quality?

A second, more provisional question was whether declared ontological guidance (facts about types, operations, and feasible transformations) and objective guidance (requirements and acceptance conditions) interact in their observed consequences. Constructive knowledge, understood as usable relationships connecting feasible operations to acceptable solutions, is a theoretical interpretation, **not** an internal variable measured by the pilot.

## 2. Experimental design and apparatus

- **Construct:** A bounded Python numeric-record filtering function, with the exact operational contract defined by the frozen prompt/probe artifacts rather than reconstructed from this report.
- **Interventions:** Nine prompt texts, P1–P9, arranged row-major in a 3 × 3 factorial grid. Rows denote three declared ontological levels; columns denote three declared objective levels. These are categorical design labels, not calibrated semantic quantities.
- **Sampling:** 2,000 realizations per prompt condition in the reported run, under the fixed local model and generation regime. The model checkpoint, decoder settings, seeds, and dependency versions should be copied from the frozen run manifest into the final methods appendix; they are not independently verified here.
- **Measurement:** A frozen finite probe suite evaluated generated implementations; execution diagnostics recorded error mechanisms. The pilot observes **probe-defined operational acceptance**, not exhaustive program correctness.
- **Analysis:** Original descriptive and factorial analyses, followed by a discrete landscape extension. The workflow separates generation, evaluation, diagnostics, probability analysis, and visualization. The analysis does not rerun or modify upstream stages.

Each materialized artifact is a conceptual microstate. For tractable estimation, the analysis groups artifacts into behavioral signatures and into four mutually exclusive operational regions: **A** (all probes pass), **D** (evaluable deviation), **E** (execution obstruction), and **G** (generation/extraction or unsigned unobservable failure). Overlapping diagnostic mechanisms remain auxiliary labels, not a probability partition. Region assignment follows the analysis classifier and should be audited against the frozen status vocabulary before final publication.

## 3. Analytical framework

Let $X$ be a materialized implementation, $p$ a prompt, $m$ the fixed model and decoding configuration, and $V(X)$ a declared complete observation variable. The generator induces

$$X\sim Q_{m}(\cdot\mid p),\qquad Q_p^V(v)=\Pr(V(X)=v\mid p,m).$$

Operational accessibility is $q_T(p)=\Pr(A_T(X)=1\mid p,m)$, where $A_T$ is the finite-probe all-pass criterion. Shannon entropy $H(V\mid p)$ measures outcome diversity, **not** correctness. For an exhaustive region variable $R=r(V)$,

$$H(V\mid p)=H(R\mid p)+\sum_r\Pr(R=r\mid p)H(V\mid R=r,p).$$

A static, dimensionless effective-potential representation is

$$\mathcal E_p(v)=-\ln Q_p^V(v),$$

with relative perturbations on common positive support

$$\Delta\mathcal E_{p\to p'}(v)=-\ln\frac{Q_{p'}^V(v)}{Q_p^V(v)}.$$

These are **log-probability transformations**, not physical energies. No kinetics isomorphism or equivalent is claimed as there is no identified equivalent to the propagator or its parameter (time) ruling out theory involving temporality. Jensen–Shannon divergence compares discrete outcome distributions without requiring common positive support. Finite adjacent-block factorial contrasts describe **nonadditivity on a chosen outcome scale**, not identified semantic coupling or model cognition.

## 4. Results

### 4.1 Operational acceptance and region allocation

| Prompt | Complete successes / 2,000 | Acceptance | Deviating D | Obstructed E |
|:--|--:|--:|--:|--:|
| P1 | 0 | 0.00% | 100.00% | 0.00% |
| P2 | 0 | 0.00% | 58.70% | 41.30% |
| P3 | 3 | 0.15% | 68.95% | 30.90% |
| P4 | 0 | 0.00% | 7.60% | 92.40% |
| P5 | 0 | 0.00% | 52.45% | 47.55% |
| P6 | 9 | 0.45% | 73.70% | 25.85% |
| P7 | 9 | 0.45% | 28.50% | 71.05% |
| P8 | 0 | 0.00% | 10.35% | 89.65% |
| P9 | 54 | 2.70% | 61.60% | 35.70% |

No G-region realizations were recorded in the supplied analysis output. The table uses the v4 region classifier and should not be interpreted as an independently verified causal taxonomy of defects. A zero observed acceptance count is **not** evidence of a zero underlying probability.

The results do not support a simple monotonic narrative in which more declared guidance always improves acceptance. P5 had the highest mean probe-pass fraction in the earlier summary, while P9 had the highest all-pass probability. The distinction between average partial fidelity and the acceptable tail is empirically consequential.

### 4.2 Redistribution is not equivalent to improvement

The contrast between P7, P8, and P9 is especially informative because these conditions share the highest declared ontological level. P7 to P8 shifts probability toward obstruction, whereas P8 to P9 shifts substantial probability back toward evaluable outcomes and a small accepted region. The observed probability distribution changes greatly, but the **direction of constructive benefit depends on the objective**.

At the coarse operational-region resolution, the Jensen–Shannon divergence between P1 and P4 is approximately **0.802 bits**, despite neither prompt yielding a complete success. Thus large distributional displacement is not sufficient for operational improvement. This is a descriptive result for the concrete prompt pair, not a general causal law.

### 4.3 Between- and within-region diversity

| Prompt | Total entropy (bits) | Between-region (bits) | Within-region (bits) |
|:--|--:|--:|--:|
| P1 | 0.000 | 0.000 | 0.000 |
| P2 | 2.820 | 0.978 | 1.842 |
| P3 | 2.007 | 0.907 | 1.100 |
| P4 | 0.716 | 0.388 | 0.328 |
| P5 | 2.502 | 0.998 | 1.504 |
| P6 | 1.132 | 0.864 | 0.268 |
| P7 | 3.389 | 0.902 | 2.488 |
| P8 | 1.622 | 0.480 | 1.142 |
| P9 | 1.360 | 1.102 | 0.259 |

P7's observed diversity is predominantly within operational regions; P9's is much less so. This shows that an entropy statistic can obscure whether variation arises from moving between accepted/deviating/obstructed regimes or from differing outcomes within a regime. These are plug-in estimates over the chosen observational quotient, not intrinsic source-code entropies.

### 4.4 Structured failures and factorial effects

The diagnostics identify recurring error mechanisms, including the invalid float-finiteness-method pattern concentrated in P8. The factorial analyses also produce nonzero finite contrasts in success and other response metrics. Together these observations motivate investigation of how combinations of supplied guidance change the relative accessibility of implementation families. They do **not** isolate the semantic knowledge categories from lexical wording, prompt length, examples, or navigational instructions.

## 5. What the pilot supports, and what it does not

**Supported within this experimental boundary**

1. The apparatus can generate, evaluate, preserve, and analyze repeated implementations under frozen conditions.
2. The nine concrete prompts produce distinguishable empirical outcome distributions under the tested model and construct.
3. Acceptance, partial fidelity, exception incidence, and behavioral entropy measure different properties of those distributions.
4. Probability redistribution can be large without improving operational acceptance.
5. Coarse-grained static effective potentials, entropy decomposition, and finite log-probability contrasts are mathematically legitimate descriptions of the observed distributions, subject to sampling and classification limitations.

**Not established**

1. That ontological and objective knowledge are independently calibrated quantities or intrinsic state variables.
2. That observed interactions uniquely identify constructive knowledge integration inside the model.
3. That the effective landscape has physical thermodynamic dynamics or an energy-conservation law.
4. That the finite probe suite establishes general software correctness.
5. That these results transfer to other models, constructs, prompt paraphrases, or recursive agent workflows.
6. That landscape descriptors predict held-out interventions or improve orchestration decisions beyond simpler baseline measures.

The appropriate epistemic statement is therefore **empirical compatibility and useful characterization**, not verification of a uniquely correct theory. Failure to falsify a flexible description is weaker than a discriminating test against competing models; this pilot nevertheless provides concrete, measurable phenomena that future theories must account for.

## 6. Apparatus contribution and reproducibility

The pilot produced a modular experimental workflow: versioned prompts and probes; fixed-model realization sampling; frozen evaluation; optional execution diagnostics; descriptive and factorial summaries; discrete state/region landscape analysis; and downstream visualization. Its primary engineering virtue is **separation of concerns**. The analysis can be revised without altering the archived generative process or its observations.

For final archival release, preserve and identify:

- The exact construct, P1–P9 prompt texts, factorial design, and frozen probe suite.
- Model checkpoint and revision, sampling settings, inference engine, dependencies, and execution environment.
- Run manifests, realization identifiers, generated artifacts, evaluation JSONL, and diagnostics JSONL.
- Analysis scripts and versions, region-classification rules, all derived tables, and figure sources.
- An immutable run identifier or checksums for the primary inputs and analysis outputs.

**Pre-release analytical corrections:** Fix the floating-point zero-count Wilson lower-bound artifact before reporting transformed effective-potential confidence limits. Audit the A/D/E/G classifier against the frozen status vocabulary. These are downstream reporting/validation tasks, not grounds to rerun generation or change the evaluator.

## 7. Interpretation and next research questions

The pilot offers a modest but meaningful advance over anecdotal prompt comparisons: it demonstrates that prompt-conditioned software generation admits a structured, reproducible **ensemble-level measurement program**. The thermodynamic analogy is useful because it suggests coarse-graining, probability-mass accounting, and state-dependent perturbations. Its formal value lies in the probability mathematics, not in importing molecular kinetics or physical conservation laws.

The natural follow-on work is *not* to enlarge this pilot indefinitely. A new study could pre-register discriminating hypotheses and ask:

1. Do effects persist across independently worded prompt variants that aim to convey the same semantic content?
2. Do ontological/objective contrasts persist across different constructs and models?
3. Are region/entropy/landscape descriptors stable under defensible alternative quotients?
4. Can these measurements predict outcomes under held-out interventions better than success rates and simple failure counts?
5. Which measurable response patterns, if any, justify a goal-relative orchestration policy?

The unresolved external-field-versus-intrinsic-property question belongs to that next theoretical adjudication, not to this pilot's empirical conclusion.

## 8. Proposed pilot closure statement

> Terrarium's initial pilot established a reproducible experimental apparatus for sampling and evaluating prompt-conditioned software realizations. In a fixed-model, nine-condition study, we observed structured, nonmonotonic redistribution of probability among behavioral and operational outcomes. The observations were compatible with the proposed distributional framework and demonstrated the value of separating constructive accessibility, partial fidelity, and outcome diversity. They did not identify a unique internal learning mechanism or establish generalization. We therefore close the pilot's experimental boundary and retain its theoretical questions as a defined program for subsequent, independently designed studies.

## 9. Stakeholder discussion: proposed decision

**Request:** Review the empirical pilot as a completed feasibility demonstration and decide whether a second, separately scoped study merits institutional support. No claim of production-ready AI orchestration is made.

**What is already available:** A bounded apparatus, archived realizations and diagnostics, a factorial workup, and discrete landscape visualizations.

**What additional support would enable:** Independent prompt replications, more than one model and construct, stronger uncertainty analysis, and held-out predictive tests. These would target **generalizability and discrimination among explanations**, not merely larger sample counts in the same nine cells.

## Sources and verification notes

- Terrarium working theoretical background and revised integrated language/probability framework: `theoretical_background.md`; `Terrarium Theoretical Background Integrated Language and Probability Framework`.
- Empirical outputs supplied for the n=2000-per-condition analysis: `summary.json`, `operational_landscape.csv`, `entropy_decomposition.csv`, `distributional_distances.csv`, `failure_mechanisms.csv`, `factorial_contrasts.csv`, and associated v4 tables.
- Numeric tables above are descriptive point estimates transcribed from supplied analysis outputs. They are not independently re-estimated from raw evaluation JSONL in this draft.
- The exact prompt texts, model checkpoint, probe contract, and full run manifest were not attached to this drafting request. Their absence is documented rather than filled with assumptions.

---

**Review priorities:** (1) verify run metadata and the exact filtering contract; (2) audit region classification and the Wilson-bound issue; (3) select representative figures; (4) decide whether to publish as an internal technical report, methods note, or research prospectus; (5) freeze an archival release with an explicit version identifier.
