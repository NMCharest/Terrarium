# Theoretical Background: Toward a Quantitative Theory of AI-Assisted Software Construction

**Status:** Working theoretical framework  
**Purpose:** Theoretical background for collaborators engaging with the pilot study and broader quantitative AI-orchestration research program  
**Scope:** Conceptual and mathematical foundations developed to date; not a claim of a completed theory

---

## 1. Motivation

AI-assisted software construction is usually discussed using qualitative concepts:

- A prompt is "good" or "bad."
- A model "understands" the task.
- A test suite is "strong" or "weak."
- An agent becomes "confused."
- A workflow is "robust."
- A specification is "clear."
- A coding agent "needs more context."
- An implementation "looks right."

These descriptions may be operationally useful, but they provide a weak basis for quantitative comparison among alternative AI-development workflows.

The motivating hypothesis of this research program is that AI-assisted software construction can instead be treated as a **stochastic information-constrained generation, measurement, and feedback process**.

A prompt does not uniquely determine an implementation. Rather, a prompt interacting with a particular model induces a distribution over possible implementations.

Some implementations satisfy the intended construct. Others do not.

Tests provide imperfect evidence about which case has occurred.

When test results are returned to the model, they additionally alter the trajectory of subsequent construction.

The long-term research objective is therefore:

> **Develop measurable quantities describing how prompts, models, specifications, evaluators, and feedback constrain software-realization distributions, and determine whether those quantities can support quantitative orchestration of AI-assisted development.**

The immediate pilot study addresses only a small part of this objective.

---

# 2. The Foundational Object Is a Distribution, Not a Prompt

The original intuition motivating this work was that a prompt possesses some quantity of "uncertainty" corresponding to the number of ways it can be interpreted into a working implementation.

That intuition requires refinement.

A prompt by itself does not generate software.

A model interprets the prompt and produces an implementation.

Consequently, the scientifically relevant empirical object is not an intrinsic entropy of the prompt:

\[
H(P)
\]

but the distribution of implementations induced by a particular prompt-model interaction.

Let:

- \(P\): prompt.
- \(M\): model and generation configuration.
- \(C\): intended software construct.
- \(X\): realized implementation.

Then, for a fixed experimental condition:

\[
X \sim K_M(\cdot\mid P,E,U)
\]

where:

- \(K_M\) is the generative mechanism associated with model \(M\),
- \(E\) represents the execution and contextual environment,
- \(U\) represents stochastic generation variability.

The intended construct \(C\) need not be directly available to the model. It instead defines the reference against which generated implementations are evaluated.

The central empirical object is therefore:

\[
P(X\mid P=p,M=m,C=c)
\]

or, more practically, a distribution over some scientifically meaningful representation of implementations:

\[
P(B(X)\mid p,m,c)
\]

where \(B\) maps raw implementations into behavioral or structural equivalence classes.

This distinction is fundamental.

> **The proposed empirical uncertainty is not an intrinsic property of prompt text. It is a property of the realization distribution induced by a prompt-model interaction relative to an intended construct.**

This empirical statement does not eliminate the possibility of deeper information-theoretic quantities associated with specification itself. It instead separates those theoretical quantities from what can presently be measured experimentally.

---

# 3. Information-Theoretic Foundations

The framework has close connections to several established information-theoretic primitives.

The most important are:

1. **Kolmogorov complexity**
2. **Conditional Kolmogorov complexity**
3. **Algorithmic mutual information**
4. **Shannon entropy and conditional entropy**
5. **Rate-distortion theory**
6. **Minimum description length**
7. **Information gain**
8. **Sequential information acquisition**

These concepts operate at different theoretical levels and should not be conflated.

The central theoretical problem can be stated broadly as:

> **How much task-relevant information must enter an AI-assisted construction process, through which channels, to constrain the realization process sufficiently that acceptable software is produced with a desired probability?**

---

# 4. Kolmogorov Complexity

For a finite object \(x\), its Kolmogorov complexity relative to a universal machine \(U\) is:

\[
K_U(x)
=
\min_{p:U(p)=x}|p|.
\]

It is the length of the shortest program capable of producing \(x\).

Kolmogorov complexity therefore concerns the irreducible descriptive information required to specify an object.

For software construction, however, the more relevant primitive is usually **conditional Kolmogorov complexity**.

---

# 5. Conditional Kolmogorov Complexity and Specification

Conditional Kolmogorov complexity is:

\[
K_U(x\mid y),
\]

the length of the shortest program required to produce \(x\) when \(y\) is already available.

Suppose:

- \(C\) represents the intended software construct,
- \(P\) is the prompt,
- \(M\) represents information already encoded in the model.

Then an idealized quantity such as:

\[
K(C\mid P,M)
\]

asks:

> How much additional algorithmic information is required to specify the intended construct once the prompt and model prior are already available?

This is closely related to the original intuition motivating \(\Phi_p\).

A detailed prompt may reduce:

\[
K(C\mid P,M)
\]

because it supplies information that would otherwise have to be inferred, guessed, or supplied through subsequent interaction.

But the model matters critically.

A short prompt may be sufficient when the required architecture is strongly represented in the model's prior knowledge, while the same prompt may be radically insufficient for another model.

Thus specification cannot generally be characterized by:

\[
K(C\mid P)
\]

alone.

The relevant theoretical object is closer to:

\[
\boxed{K(C\mid P,M)}
\]

or, more carefully, the algorithmic information required to identify an acceptable realization class given \(P\) and \(M\).

---

# 6. The Target Is Usually an Equivalence Class, Not One Program

Software construction differs from ordinary reconstruction problems because the objective is rarely to reproduce one exact bit string.

Let:

\[
\Omega_C
=
\{x:A_C(x)=1\}
\]

be the set of implementations satisfying construct \(C\).

There is generally no requirement that:

\[
|\Omega_C|=1.
\]

The specification problem is therefore not necessarily:

\[
K(x\mid P,M)
\]

for one privileged implementation \(x\).

A conceptual quantity closer to the actual problem is:

\[
K^*(C\mid P,M)
=
\min_{x\in\Omega_C}K(x\mid P,M).
\]

This asks for the minimum additional algorithmic information required to produce **some acceptable realization**.

A related but distinct question concerns the information required to characterize the acceptable set itself:

\[
K(\Omega_C\mid P,M).
\]

These quantities should not be assumed equivalent.

The distinction immediately explains why implementation diversity is not inherently undesirable.

The prompt need not determine every microscopic implementation choice.

It only needs to constrain consequential degrees of freedom sufficiently that the realization process lands in:

\[
\Omega_C.
\]

---

# 7. Algorithmic Mutual Information

Conditional Kolmogorov complexity suggests a natural interpretation of the information contributed by a prompt.

Algorithmic mutual information can be written approximately as:

\[
I_K(x:y)
\approx
K(x)-K(x\mid y).
\]

Conditioning additionally on the model suggests a conceptual quantity:

\[
I_K(C:P\mid M)
\approx
K(C\mid M)-K(C\mid P,M).
\]

This asks:

> How much algorithmic information about the intended construct does the prompt contribute beyond what the model already provides?

This formulation naturally captures prompt-model interaction.

The same prompt may contribute very different amounts of useful information depending on the model:

\[
I_K(C:P\mid M_1)
\neq
I_K(C:P\mid M_2).
\]

This provides a deeper theoretical interpretation of **prompt-model compatibility**.

A prompt is not simply informative or uninformative in isolation.

Its informational contribution depends on what the receiving model already encodes.

---

# 8. Model Priors as Stored Specification Information

Conditional algorithmic complexity clarifies why prompt length alone cannot measure specification quality.

Suppose a model already strongly encodes the conventional implementation of some task.

Then:

\[
K(C\mid M)
\]

may already be relatively small.

Only a small amount of additional information from \(P\) may be required.

For an unusual architecture:

\[
K(C\mid M)
\]

may be much larger.

The prompt must then supply substantially more information.

This gives a principled interpretation to the intuition that models possess **inductive priors**.

The model is not merely a stochastic decoder.

Its parameters contain information that can substitute for explicit specification.

Thus:

\[
\boxed{
\text{required prompt information}
\neq
\text{total construct information}
}
\]

because some construct information may already be supplied by \(M\).

This is one reason the fundamental object is the **prompt-model-construct relationship**, not the prompt alone.

---

# 9. Why Kolmogorov Complexity Does Not Directly Solve the Experimental Problem

Kolmogorov complexity is not computable in general.

There is no general procedure that can determine:

\[
K(x)
\]

for arbitrary \(x\).

Consequently, the pilot cannot simply measure:

\[
K(C\mid P,M).
\]

This is where the empirical realization-distribution framework enters.

Rather than attempting to calculate algorithmic complexity directly, we repeatedly sample the fixed generative mechanism:

\[
X\sim K_M(\cdot\mid P)
\]

and observe the induced distribution over a declared quotient:

\[
B(X).
\]

We can then estimate:

\[
H(B(X)\mid p,m,c).
\]

This Shannon entropy is **not equal to conditional Kolmogorov complexity**.

The distinction is essential.

Instead, the two quantities occupy related theoretical levels.

### Algorithmic level

\[
K(C\mid P,M)
\]

asks how much irreducible descriptive information remains necessary to specify the target.

### Ensemble level

\[
H(B(X)\mid P,M,C)
\]

asks how much uncertainty remains in the observable realization distribution produced by a particular stochastic generator.

The pilot measures the second because it is empirically accessible.

A long-term theoretical question is whether useful relationships exist between the two.

---

# 10. Shannon Entropy as an Ensemble Quantity

For a discrete random variable \(Z\) with probabilities \(p(z)\), Shannon entropy is:

\[
H(Z)
=
-\sum_z p(z)\log p(z).
\]

Applied to the realization distribution:

\[
\Phi_{pmc}
=
H(B(X)\mid p,m,c).
\]

This quantity measures uncertainty over the declared realization classes produced under a fixed prompt-model-construct condition.

It does **not** measure:

- Prompt quality directly.
- Correctness directly.
- Algorithmic complexity directly.
- Requirement completeness directly.

It measures the diversity of the induced realization distribution under the chosen quotient.

This is the current operational descendant of the original \(\Phi_p\) intuition.

---

# 11. Constitutive Entities and Generated Variables

The current framework distinguishes four constitutive entities:

| Symbol | Entity | Role |
|---|---|---|
| \(P\) | Prompt | Communicates requirements through a natural-language or structured specification interface |
| \(M\) | Model | Interprets the prompt and generates candidate software |
| \(C\) | Intended construct | Defines the functional and architectural requirements against which implementations are judged |
| \(T\) | Test suite | Operationally interrogates implementations and produces evidence about their behavior |

Two additional objects arise from the process:

| Symbol | Object | Role |
|---|---|---|
| \(X\) | Realized implementation | Generated software artifact |
| \(Y\) | Test outcome | Observation produced by evaluating \(X\) using \(T\) |

A further latent quantity is required:

\[
A_C(X)
\]

representing whether implementation \(X\) actually satisfies the intended construct \(C\).

For a binary formulation:

\[
A_C(X)\in\{0,1\}.
\]

In practice, correctness may be multidimensional rather than binary. The binary variable is therefore best understood as a convenient projection of a richer latent behavioral state.

---

# 12. Why \(P\), \(M\), \(C\), and \(T\) Should Not Simply Be Assigned Shannon Entropies

An early theoretical possibility was to define a composite quantity:

\[
\Phi(P,M,C,T)
\]

and decompose it into self-entropies and interaction terms.

Schematically:

\[
\Phi
=
\sum_i\Phi_i
+
\sum_{i<j}\Phi_{ij}
+
\sum_{i<j<k}\Phi_{ijk}
+
\Phi_{PMCT}.
\]

This remains conceptually suggestive but is not presently a defensible Shannon-information decomposition.

If \(P\), \(M\), \(C\), and \(T\) are fixed experimental conditions, then:

\[
H(P)=H(M)=H(C)=H(T)=0.
\]

If they vary across an experiment, their marginal entropies largely describe the investigator's sampling design.

For example, the entropy of \(M\) changes if an investigator samples two models equally versus sampling one model nine times more frequently than another.

That does not imply that the underlying software-construction process has become more or less uncertain.

Therefore:

> **Shannon entropy should initially be assigned to experimentally defined random outcomes, not to conceptual entities merely because they participate in the system.**

This does not eliminate deeper algorithmic-information interpretations of \(P\), \(M\), or \(C\).

It means that **algorithmic complexity and ensemble entropy must not be conflated**.

---

# 13. The Generative Channel

The first major component of the framework is the **generative channel**.

Conceptually:

\[
(P,M)\longrightarrow X.
\]

The prompt communicates requirements through an interface that requires semantic interpretation.

A more explicit conceptual sequence is:

\[
P
\rightarrow
\text{model interpretation}
\rightarrow
\text{implementation decisions}
\rightarrow
X.
\]

Potential sources of realization variability include:

- Natural-language ambiguity.
- Omitted requirements.
- Multiple legitimate interpretations.
- Model-specific priors.
- Model capability limitations.
- Stochastic decoding.
- Context-window effects.
- Tool availability.
- Implementation choices irrelevant to correctness.
- Implementation choices materially affecting correctness.

The resulting distribution may therefore contain both:

1. **Benign diversity**, and
2. **Consequential diversity**.

This distinction motivates quotienting raw implementations before calculating information-theoretic quantities.

---

# 14. Why Raw Code Entropy Is Usually the Wrong Quantity

Suppose a model generates thirty implementations of the same function.

They may differ in:

- Variable names.
- Comments.
- Formatting.
- Helper-function names.
- Loop syntax.
- Import ordering.

Raw token entropy would treat these differences as meaningful.

For software reliability, they often are not.

The relevant question is instead whether implementations differ in ways that affect:

- Functional behavior.
- Edge-case handling.
- State transitions.
- Data representation.
- Architectural invariants.
- Error handling.
- Security properties.
- Performance constraints.
- Other requirements of the intended construct.

We therefore introduce a projection:

\[
B:X\rightarrow\mathcal B
\]

where \(B(X)\) represents a declared behavioral or structural equivalence class.

The realization distribution becomes:

\[
P(B(X)\mid p,m,c).
\]

Its Shannon entropy is:

\[
\Phi_{pmc}
=
H(B(X)\mid p,m,c).
\]

---

# 15. Quotient Choice Is Part of the Scientific Model

The projection \(B\) is not merely a technical preprocessing step.

It determines what distinctions the experiment considers scientifically meaningful.

Possible quotient spaces include:

### Behavioral equivalence

Two implementations are equivalent if they produce the same outputs over a defined probe domain.

### Structural equivalence

Two implementations are equivalent if they share selected architectural or program-structure properties.

### Contract equivalence

Two implementations are equivalent if they satisfy the same vector of declared invariants.

### Composite equivalence

The pilot currently favors a structured representation such as:

\[
B(X)
=
(
h_{\mathrm{valid}},
\mathbf m_{\mathrm{quarantine}},
e_{\mathrm{fatal}},
\mathbf b_{\mathrm{struct}}
).
\]

This preserves distinctions among:

- Valid-record behavior.
- Invalid-record handling.
- Fatal execution behavior.
- Structural implementation properties.

The choice of \(B\) creates an important falsification criterion:

> If conclusions about realization entropy change radically under multiple reasonable quotient definitions, then "implementation entropy" is not yet a stable scientific construct.

---

# 16. Benign and Consequential Degrees of Freedom

The quotient framework suggests a deeper decomposition.

Let:

\[
B(X)
=
(
B_{\mathrm{benign}}(X),
B_{\mathrm{consequential}}(X)
).
\]

A good specification need not minimize:

\[
H(B_{\mathrm{benign}}).
\]

Indeed, preserving benign degrees of freedom may allow the model to use idiomatic implementations.

What matters is constraining uncertainty that affects construct satisfaction.

Conceptually, the target is therefore not:

\[
H(B(X))\rightarrow0.
\]

Instead, successful specification may preferentially reduce:

\[
H(B_{\mathrm{consequential}}(X))
\]

while leaving irrelevant implementation freedom unconstrained.

This is a more rigorous descendant of the earlier intuition about "ground-state entropy."

---

# 17. Diversity Is Not Correctness

One of the most important theoretical corrections developed during this discussion is:

\[
\boxed{
\text{implementation diversity}
\neq
\text{implementation correctness}
}
\]

Consider four possible regimes.

| Realization diversity | Correctness | Interpretation |
|---|---|---|
| Low | High | Model reliably produces a narrow set of acceptable implementations |
| High | High | Model produces many different but acceptable implementations |
| High | Low | Prompt permits broad consequential divergence |
| Low | Low | Model reliably produces the same wrong solution |

The final case is particularly important.

A deterministic model could satisfy:

\[
H(B(X)\mid p,m,c)=0
\]

while producing an incorrect implementation every time.

Therefore, entropy cannot independently represent software quality.

The framework must separately measure:

\[
q_{pmc}
=
P(A_C(X)=1\mid p,m,c).
\]

The scientific question becomes whether realization diversity and correctness jointly characterize useful aspects of the construction process.

---

# 18. Acceptable Implementation Multiplicity

Even a completely specified software construct may admit many acceptable implementations.

Let:

\[
\Omega_C
=
\{x:A_C(x)=1\}.
\]

There is no requirement that:

\[
|\Omega_C|=1.
\]

A useful conditional quantity is:

\[
H(B(X)\mid A_C(X)=1,p,m,c).
\]

This measures diversity among acceptable implementations generated under a particular condition.

This quantity should not presently be interpreted as a universal "ground-state entropy."

A construct-level quantity such as:

\[
H(B(X)\mid A_C(X)=1,C=c)
\]

requires a probability distribution over acceptable implementations.

There is no obvious canonical distribution.

Pooling acceptable implementations across prompts and models would make the result dependent on experimental sampling.

Therefore, the current framework retains **acceptable implementation multiplicity** while deferring claims about a universal \(\Phi_0\).

---

# 19. The Status of the Original \(\Phi_p-\Phi_0\) Intuition

The original conceptualization proposed:

\[
\Delta\Phi
=
\Phi_p-\Phi_0
\]

where:

- \(\Phi_p\) represented realization uncertainty under a prompt.
- \(\Phi_0\) represented residual implementation freedom under a fully specified target.

The intuition remains useful:

> Some realization diversity may reflect missing specification, while some diversity may be benign freedom among acceptable implementations.

However, the current theory no longer assumes that a universal \(\Phi_0\) exists.

Nor does it assume:

\[
\Delta\Phi\rightarrow0
\]

is necessary for reliable construction.

A prompt may produce one correct implementation consistently even if many other acceptable implementations exist.

Conversely, a prompt may produce many acceptable implementations.

The scientifically defensible descendant of the original idea is therefore a joint examination of:

\[
H(B(X)\mid p,m,c),
\]

\[
P(A=1\mid p,m,c),
\]

and, where estimable,

\[
H(B(X)\mid A=1,p,m,c).
\]

---

# 20. Minimum Description Length

The specification problem also connects naturally to the **Minimum Description Length** principle.

A simplified description-length accounting might be:

\[
L(P)
+
L(X\mid P,M)
+
L(\text{corrections}\mid X,C).
\]

A weak specification might have:

- Low initial prompt cost,
- But high residual correction cost.

An excessively prescriptive prompt might have:

- High specification cost,
- Without materially reducing downstream uncertainty.

This suggests a future optimization problem:

\[
\min_P
\left[
L(P)
+
E[L(\text{refinement}\mid P,M,C)]
\right].
\]

This formulation captures a practical orchestration question:

> How much specification should be supplied upfront versus discovered through generation, evaluation, and refinement?

Unlike the earlier thermodynamic free-energy analogy, this tradeoff arises directly from coding and information theory.

---

# 21. Rate-Distortion Theory

Rate-distortion theory may provide an even deeper connection.

Classical rate-distortion theory asks:

> What is the minimum information rate required to represent a source while tolerating some specified distortion?

Software specification has an analogous structure.

The prompt communicates information about an intended construct.

The generated implementation need not reproduce one exact reference program.

It only needs to remain within an acceptable distortion from the intended construct.

Let:

\[
d_C(X)
\]

measure deviation of implementation \(X\) from the intended construct.

Then the relevant question becomes conceptually similar to:

> How much specification information is required to make expected construct distortion acceptably small?

A schematic rate-distortion-like objective might be:

\[
R(D)
=
\min I(C;P)
\]

subject to:

\[
E[d_C(X)]\le D.
\]

This expression is presently conceptual rather than a complete rate-distortion formulation. In particular, the appropriate source distribution, channel, distortion function, and conditioning on \(M\) require formal definition.

Nevertheless, the connection is important.

It explains why **perfect specification of every implementation detail is neither necessary nor desirable**.

The objective is not zero realization entropy.

The objective is sufficient information to constrain consequential distortion.

---

# 22. Specification as Distributional Constraint

The central working hypothesis can now be stated more carefully.

A prompt does not simply contain "more" or "less" information in an abstract sense.

Changing the prompt may alter:

\[
P(B(X)\mid p,m,c).
\]

A specification may:

- Eliminate some realization classes.
- Increase probability assigned to others.
- Reduce defect-producing interpretations.
- Introduce new systematic errors.
- Suppress benign implementation diversity.
- Increase acceptable diversity by clarifying functional requirements while leaving implementation freedom.

Thus, prompt specification should be studied empirically as a **distribution-shaping intervention**.

The relevant question is not merely:

> Is prompt \(P_2\) more detailed than prompt \(P_1\)?

but:

> How does replacing \(P_1\) with \(P_2\) change the realization distribution and its relationship to construct satisfaction?

---

# 23. Prompt-Model Compatibility

The same prompt may induce different realization distributions under different models:

\[
P(B(X)\mid p,m_1,c)
\neq
P(B(X)\mid p,m_2,c).
\]

Likewise, the effect of changing prompts may depend on the model:

\[
\Delta_P(M_1)
\neq
\Delta_P(M_2).
\]

This motivates the concept of **prompt-model compatibility**.

At the empirical level, it should initially be treated as an interaction effect rather than an information-theoretic primitive.

For example:

\[
\operatorname{logit}P(A=1)
=
\alpha
+
\beta_P
+
\gamma_M
+
(\beta\gamma)_{PM}.
\]

A nonzero prompt-model interaction would indicate that the effect of specification depends on the model interpreting it.

At the algorithmic level, the same phenomenon has a natural interpretation through:

\[
K(C\mid P,M)
\]

and:

\[
I_K(C:P\mid M).
\]

The empirical and algorithmic formulations are related conceptually but should not be treated as mathematically identical.

---

# 24. Statistical Interaction Is Not Information-Theoretic Interaction

A factorial experiment may identify:

\[
P\times M
\]

interaction effects.

Multivariate information theory also contains quantities called:

- Interaction information.
- Co-information.
- Total correlation.
- Dual total correlation.
- Partial information decomposition.
- Synergistic information.

These are not interchangeable.

A statistical interaction asks whether the effect of one experimental factor depends on another on a specified outcome scale.

An information-theoretic interaction describes properties of a joint probability distribution.

The framework should therefore avoid translating factorial interaction coefficients directly into information-theoretic interaction terms.

Information decomposition may become useful later, but only after:

1. The target random variable is defined.
2. The relevant ensemble is defined.
3. The scientific interpretation of the decomposition is established.

---

# 25. The Evaluative Channel

The second major component is the **evaluative channel**.

Conceptually:

\[
X\xrightarrow{T}Y.
\]

The test suite interrogates the realized implementation and produces observations.

This channel differs fundamentally from the generative channel.

The prompt operates through semantic interpretation:

\[
\text{natural-language specification}
\rightarrow
\text{model interpretation}
\rightarrow
\text{code}.
\]

Executable tests operate through computational evaluation:

\[
\text{implementation}
\rightarrow
\text{execution}
\rightarrow
\text{observed result}.
\]

Tests may themselves have been written from natural-language requirements, but once instantiated as executable artifacts, their immediate relationship to \(X\) is operational rather than equivalent to prompt interpretation.

Thus:

> **Prompts and tests may both carry specification information, but they constrain software through different mechanisms.**

---

# 26. Tests as Imperfect Measurement Apparatus

A test suite does not necessarily establish whether:

\[
A_C(X)=1.
\]

Instead, it produces evidence:

\[
Y=T(X).
\]

In general:

\[
P(A_C(X)=1)
\neq
P(Y=\mathrm{pass}).
\]

A test suite may:

- Pass an incorrect implementation.
- Fail an acceptable implementation.
- Exercise only part of the relevant behavior.
- Encode an incorrect interpretation of a requirement.
- Omit important edge cases.
- Overweight irrelevant implementation details.

This motivates treating tests as an **imperfect measurement apparatus**.

A useful quantity is:

\[
P(A_C(X)=1\mid Y=\mathrm{pass}).
\]

Equivalently, false assurance can be defined as:

\[
FAP
=
P(A_C(X)=0\mid Y=\mathrm{pass}).
\]

This quantity directly measures how often apparent success under the visible evaluator fails to correspond to independent construct satisfaction.

---

# 27. Tests as Information Acquisition

The measurement interpretation has a direct Shannon-information formulation.

Before testing, there is uncertainty about:

\[
A_C(X).
\]

After observing test result \(Y\), that uncertainty may decrease.

The information supplied by the test can be represented as:

\[
I(A_C(X);Y\mid T).
\]

A weak test suite may provide little information.

A strong test suite may provide more.

But test information is not necessarily complete:

\[
H(A_C(X)\mid Y,T)>0.
\]

This residual uncertainty is precisely what permits false assurance and premature convergence.

Thus the framework contains at least two distinct information flows.

### Specification information

\[
P\rightarrow X
\]

constrains what gets generated.

### Evaluation information

\[
X\rightarrow Y
\]

reduces uncertainty about what was generated.

When \(Y\) is fed back into the model, evaluation information becomes part of the information available for the next generation step.

---

# 28. Teleological, Epistemic, and Etiological Roles of Tests

The discussion has identified three complementary roles for a test suite.

## 28.1 Teleological role

The intended purpose of the test suite is evaluation.

It exists to determine whether software satisfies specified requirements.

This is the test suite's **teleological role**.

## 28.2 Epistemic role

Test outcomes provide information about the latent state of the implementation.

Conceptually:

\[
I(A_C(X);Y\mid T)
\]

quantifies how informative test outcomes are about correctness under a defined probability model.

This is the test suite's **epistemic role**.

## 28.3 Etiological role

When test results are returned to a coding agent, they influence subsequent implementations.

Then:

\[
Y_t\rightarrow X_{t+1}.
\]

The test suite becomes part of the causal history of the final software artifact.

This is its **etiological role**.

The distinction matters because a test suite can be:

- A poor measurement apparatus,
- Yet a powerful refinement signal.

Or:

- A strong measurement apparatus,
- Yet provide little useful information for correcting a particular defect.

---

# 29. Single-Shot and Feedback Regimes Must Be Separated

The single-shot process can be represented approximately as:

\[
(P,M)\rightarrow X
\]

followed by:

\[
(C,X)\rightarrow A_C(X)
\]

and:

\[
(T,X)\rightarrow Y.
\]

The iterative process is different:

\[
(P_0,M)\rightarrow X_0
\]

\[
X_0\xrightarrow{T}Y_0
\]

\[
Y_0\rightarrow P_1\ \text{or agent policy}
\]

\[
(P_1,M)\rightarrow X_1
\]

and so forth.

Thus:

\[
X_0\rightarrow Y_0\rightarrow X_1\rightarrow Y_1\rightarrow\cdots
\]

The test suite is observational with respect to the already-generated \(X_t\), but becomes causally relevant to \(X_{t+1}\).

Conflating these regimes would make it difficult to determine whether success resulted from:

- Better initial specification.
- Better model behavior.
- Better evaluation.
- Successful feedback-driven repair.

The pilot therefore separates single-shot measurement from iterative refinement.

---

# 30. Independent Adjudication

If visible tests define both the stopping criterion and the definition of correctness, then:

\[
Y=\mathrm{pass}
\]

becomes tautologically equivalent to success.

That prevents investigation of test inadequacy.

The framework therefore introduces an independent adjudication variable:

\[
Z.
\]

Ideally:

\[
Z\approx A_C(X).
\]

Possible adjudication mechanisms include:

- Hidden property-based tests.
- Exhaustive evaluation over bounded domains.
- Formal verification.
- Independently implemented reference calculations.
- Blinded expert review.
- Combinations of these methods.

The hidden adjudicator is not assumed to be metaphysically perfect.

It is the experiment's best independently validated operationalization of construct satisfaction.

---

# 31. Premature Convergence

The interaction between imperfect evaluation and iterative refinement produces a particularly interesting failure mode.

Let:

\[
\tau
=
\min
\{
t:
Y_{\mathrm{vis}}(X^{(t)})=\mathrm{pass}
\}.
\]

If the agent stops at \(\tau\), but:

\[
Z(X^{(\tau)})=0,
\]

then the process has terminated on insufficient evidence.

This is termed **Premature Convergence**.

Two estimands are useful.

### Conditional premature convergence

\[
PCL_{\mathrm{cond}}
=
P(
Z(X^{(\tau)})=0
\mid
\tau\le K_{\max}
).
\]

This asks:

> Among runs that stop because visible tests pass, how often is the resulting implementation still unacceptable?

### Unconditional premature convergence

\[
PCL_{\mathrm{uncond}}
=
P(
\tau\le K_{\max},
Z(X^{(\tau)})=0
).
\]

This asks:

> Among all initiated runs, how often does false evidential closure terminate development?

The term "convergence" should not be interpreted as implying a mathematical local optimum.

The phenomenon is more precisely:

> **Epistemic termination caused by an operational stopping criterion that provides insufficient evidence of construct satisfaction.**

---

# 32. The Emerging Information Budget

The broader theory may eventually be expressible as an **information budget**.

Information relevant to successful construction can enter through several channels:

\[
\mathcal I_{\mathrm{total}}
=
\mathcal I_M
+
\mathcal I_P
+
\mathcal I_T
+
\mathcal I_H
+
\mathcal I_A
+\cdots
\]

where these terms conceptually represent information contributed by:

- Model prior \(M\),
- Prompt \(P\),
- Test feedback \(T\),
- Human intervention \(H\),
- Additional agents or tools \(A\).

These terms should **not yet be assumed additive**.

There may be:

- Redundancy.
- Synergy.
- Conditional dependence.
- Information inaccessible to a particular model.
- Information that is present but operationally irrelevant.

Nevertheless, this framing suggests an eventual scientific question:

> **How much task-relevant information must enter the construction process, through which channels, and at what cost, to achieve a desired probability of construct satisfaction?**

This question connects:

- Algorithmic information theory.
- Shannon information theory.
- Rate-distortion theory.
- Bayesian information gain.
- Sequential decision theory.
- AI orchestration.

---

# 33. Information Gain as a Future Orchestration Quantity

Tests, reviews, additional generations, and human interventions may eventually be treated as information-acquisition actions.

Suppose the system has uncertainty about:

\[
A_C(X).
\]

An evaluation action \(a\) produces observation \(Y_a\).

The expected information gain could be represented as:

\[
E[
H(A_C(X)\mid \mathcal D)
-
H(A_C(X)\mid \mathcal D,Y_a)
].
\]

This suggests a future orchestration principle:

> Select the next action according to the expected value of the information it provides relative to its cost.

This connects the framework naturally to:

- Bayesian experimental design.
- Active learning.
- Value-of-information analysis.
- Sequential decision theory.

These extensions are conceptually important but outside the current pilot.

---

# 34. Refinement as a Sequential Information Process

The iterative development process can be represented as a trajectory:

\[
X_0,Y_0,X_1,Y_1,\ldots,X_K.
\]

At each step, the agent possesses a history:

\[
H_t
=
(P,M,Y_0,\ldots,Y_{t-1},X_0,\ldots,X_{t-1}).
\]

A refinement policy selects the next action:

\[
a_t\sim\pi(a\mid H_t).
\]

The next implementation is then generated conditionally on that history.

From an information perspective, each iteration may:

1. Generate a candidate.
2. Acquire evidence about that candidate.
3. Update the information available to the construction process.
4. Select another action.

This formulation allows future questions such as:

- How rapidly does correctness probability increase with feedback?
- Which observations produce the largest changes in implementation behavior?
- When does additional refinement cease to provide useful information?
- When should the system switch models?
- When should a human intervene?
- When should additional tests be generated?
- When is another independent realization more valuable than another refinement turn?

The pilot measures only a simple bounded version of this process.

---

# 35. Refinement Cost Is Multidimensional

"Effort" should not initially be represented by a single number.

Possible costs include:

\[
W
=
(
N_{\mathrm{turns}},
N_{\mathrm{tokens}},
N_{\mathrm{tests}},
t_{\mathrm{wall}},
C_{\mathrm{compute}},
C_{\mathrm{human}}
).
\]

Different orchestration contexts may value these differently.

For example:

- Interactive coding may prioritize latency.
- Large-scale autonomous generation may prioritize token cost.
- Safety-critical software may prioritize correctness regardless of compute.
- Human-AI collaboration may prioritize reduction in expert attention.

The pilot therefore records a cost vector rather than assuming a universal refinement-work quantity.

---

# 36. Why a Universal Scalar \(\Phi\) Is Currently Disfavored

The original theory sought a scalar quantity representing specification uncertainty.

The discussion has revealed several distinct phenomena:

1. Realization diversity.
2. True correctness.
3. Test discrimination.
4. False assurance.
5. Prompt-model compatibility.
6. Refinement effort.
7. Premature convergence.
8. Acceptable implementation multiplicity.
9. Residual algorithmic specification burden.
10. Information gained through evaluation.

These cannot generally be collapsed into one scalar without imposing a value judgment.

For example:

- Is a diverse but always-correct generator better than a deterministic correct generator?
- How much additional token cost is acceptable for a 1% increase in correctness?
- How should false assurance be weighted relative to generation cost?
- Is human review more expensive than additional model sampling?

Those questions require a loss or utility function.

Therefore, the current empirical framework favors a measurement vector:

\[
\Psi
=
(
\Phi,
q,
v,
FAP,
PCL,
W
)
\]

where:

- \(\Phi\): realization diversity.
- \(q\): true acceptability probability.
- \(v\): visible-test pass probability.
- \(FAP\): false-assurance probability.
- \(PCL\): premature-convergence probability.
- \(W\): refinement-cost vector.

Scalarization should occur only when a specific decision problem supplies the necessary utility function.

---

# 37. Decision-Theoretic Extension

The eventual orchestration problem is naturally decision-theoretic.

Suppose an orchestration policy \(\pi\) can choose among actions such as:

- Add specification.
- Generate another candidate.
- Run stronger tests.
- Ask another model to review.
- Continue refinement.
- Escalate to a human.
- Stop.

Then a policy could eventually be evaluated using:

\[
R(\pi)
=
E[
L(A,X)
+
\lambda_1 C_{\mathrm{generation}}
+
\lambda_2 C_{\mathrm{evaluation}}
+
\lambda_3 C_{\mathrm{human}}
].
\]

Here:

- \(L(A,X)\) represents loss associated with unacceptable software.
- \(C_{\mathrm{generation}}\) represents model-generation cost.
- \(C_{\mathrm{evaluation}}\) represents testing or verification cost.
- \(C_{\mathrm{human}}\) represents human-review cost.

The \(\lambda\) values are not physical constants.

They encode the decision context.

This is why a universal scalar "prompt quality" measure is unlikely to be sufficient for orchestration.

---

# 38. Why KL Divergence Is Not Yet the Right Specification-Distance Measure

One proposed refinement was:

\[
D_{\mathrm{KL}}
(
P(B(X)\mid p,m,c)
\parallel
P(B(X)\mid A=1,c)
).
\]

This is problematic.

If the acceptable reference distribution assigns zero probability to unacceptable implementations while the generated distribution assigns them positive probability, then:

\[
D_{\mathrm{KL}}=\infty.
\]

This is a support-mismatch problem, not merely a finite-sample problem.

Alternative future measures include:

- Jensen-Shannon divergence.
- Total variation distance.
- Wasserstein distance.
- Probability mass outside the acceptable set.
- Task-specific loss functions.

For the pilot, the simplest and most interpretable quantity is:

\[
P(A_C(X)=0\mid p,m,c)
=
1-q_{pmc}.
\]

More elaborate distributional distances should earn their role empirically.

---

# 39. Thermodynamic and Path-Integral Analogies

Earlier discussion explored analogies involving:

- Path integrals.
- Free energy.
- Ground states.
- Dissipative refinement work.
- Entropy bottlenecks.

These analogies were useful for generating intuition but have been deliberately removed from the formal theory.

The reason is methodological.

Autoregressive generation can be represented as a sum over possible token trajectories, and negative log-probabilities can resemble action-like quantities mathematically.

That does not establish physical equivalence to quantum or thermodynamic systems.

Likewise, no justified second-law bound on debugging effort has been derived.

The current position is therefore:

> **Thermodynamic language may remain useful as heuristic intuition, but formal claims should be expressed using algorithmic information theory, Shannon information theory, probability theory, causal inference, measurement theory, and decision theory unless a genuine mathematical equivalence is established.**

This retreat from thermodynamic analogy should not be mistaken for a retreat from information theory.

The connections to Kolmogorov complexity, Shannon entropy, rate-distortion theory, MDL, and information gain are substantially more direct.

---

# 40. A Four-Level Theoretical Hierarchy

The emerging framework can be organized into four levels.

## Level I — Algorithmic specification

The idealized question is:

\[
K(C\mid P,M).
\]

How much irreducible information remains necessary to specify an acceptable realization?

Related quantities include:

\[
K^*(C\mid P,M)
\]

and:

\[
I_K(C:P\mid M).
\]

This provides the **theoretical specification layer**.

---

## Level II — Stochastic realization

The measurable distribution is:

\[
P(B(X)\mid P,M,C).
\]

Relevant quantities include:

\[
H(B(X)\mid P,M,C)
\]

and:

\[
P(A_C(X)=1\mid P,M,C).
\]

This provides the **empirical realization layer**.

---

## Level III — Epistemic evaluation

Tests provide observations:

\[
Y=T(X).
\]

Relevant quantities include:

\[
P(A_C(X)=1\mid Y,T)
\]

and:

\[
I(A_C(X);Y\mid T).
\]

This provides the **measurement layer**.

---

## Level IV — Sequential orchestration

Specification, generation, evaluation, and feedback form a sequential decision process.

The system chooses where to acquire or inject additional information according to expected benefit and cost.

This provides the **orchestration layer**.

---

# 41. The Pilot as a Microcosm

The chemical ETL pilot is intentionally small.

Its purpose is not to demonstrate generality.

It creates a laboratory microcosm in which:

- \(C\) can be tightly specified.
- \(P\) can be experimentally manipulated.
- \(M\) can be frozen.
- \(X\) can be repeatedly sampled.
- \(B(X)\) can be operationalized.
- \(T\) can be deliberately imperfect.
- \(Z\) can independently adjudicate outcomes.
- Refinement can be bounded and observed.

This allows the basic measurement framework to be tested before substantially larger resources are committed.

The pilot therefore asks:

> **Can we measure enough of this system to make quantitative reasoning about AI orchestration scientifically plausible?**

That is a much smaller claim than establishing a complete theory.

---

# 42. The Critical Test: Incremental Explanatory Value

Suppose increasing prompt specification produces:

\[
\Phi\downarrow
\]

and:

\[
q\uparrow.
\]

That result alone would be interesting but weak.

Both quantities might simply correlate with prompt detail.

The stronger question is whether realization-distribution measurements provide information beyond simpler success rates.

For example, suppose two conditions have:

\[
q_1\approx q_2
\]

but:

\[
\Phi_1\neq\Phi_2.
\]

If their subsequent refinement behavior also differs:

\[
W_1\neq W_2,
\]

then realization diversity may contain information relevant to orchestration that correctness probability alone does not capture.

This is one of the most important empirical opportunities in the pilot.

---

# 43. Falsifiability Is Central

The framework should be designed to fail cleanly.

Several outcomes would weaken the entropy hypothesis.

## Entropy instability

If reasonable quotient definitions produce contradictory conclusions, \(\Phi\) is not sufficiently well-defined.

## Sampling failure

If nearly every realization occupies a unique behavioral class, practical entropy estimation may require substantially more sampling than the pilot can support.

## Entropy irrelevance

If realization entropy provides no useful information about correctness, refinement, or evaluation behavior, it should not remain a privileged variable.

## Correctness sufficiency

If simple correctness probability predicts everything of practical interest, additional information-theoretic machinery may be unnecessary.

## Prompt insensitivity

If controlled specification changes do not alter realization distributions, the proposed mechanism may be weak or task-dependent.

## Algorithmic disconnect

If empirical realization entropy bears no stable relationship to specification burden across tasks or models, then the connection between the empirical \(\Phi\) and deeper algorithmic-information concepts may be weaker than hypothesized.

These are not failures of the broader quantitative-orchestration program.

They are mechanisms for determining which quantities deserve continued attention.

---

# 44. The Broader Quantitative-Orchestration Hypothesis

The research program contains at least two nested hypotheses.

## Broad hypothesis

> **AI-assisted software construction can be characterized using measurable probabilistic state variables that support quantitative comparison and eventually quantitative orchestration.**

## Narrow entropy hypothesis

> **Entropy or related diversity measures over appropriately quotiented realization distributions provide useful components of that state description.**

The narrow hypothesis may fail while the broad hypothesis survives.

This distinction is important because the scientific objective is not to defend entropy.

The objective is to discover useful quantitative structure.

---

# 45. From Measurement to Orchestration

The envisioned research progression is:

\[
\boxed{
\text{Measurement}
\rightarrow
\text{Characterization}
\rightarrow
\text{Prediction}
\rightarrow
\text{Decision}
\rightarrow
\text{Orchestration}
}
\]

## Stage 1 — Measurement

Can realization distributions, correctness, evaluator reliability, and refinement cost be measured reproducibly?

## Stage 2 — Characterization

How do prompts, models, constructs, and evaluators alter those quantities?

## Stage 3 — Prediction

Can measurements from early stages of construction predict later outcomes?

## Stage 4 — Decision

Can those predictions identify which intervention has the greatest expected value?

## Stage 5 — Orchestration

Can an AI-development system dynamically allocate specification, generation, testing, review, and human attention according to those quantitative estimates?

The pilot addresses primarily Stages 1 and 2.

---

# 46. A Possible Future Orchestration State

A mature system might maintain a state vector such as:

\[
S_t
=
(
\hat q_t,
\hat H_t,
\hat FAP_t,
\hat C_t,
\hat V_t,
\ldots
)
\]

where:

- \(\hat q_t\): estimated probability of construct satisfaction.
- \(\hat H_t\): estimated consequential realization uncertainty.
- \(\hat FAP_t\): estimated risk that current evaluation is falsely reassuring.
- \(\hat C_t\): expected cost of further refinement.
- \(\hat V_t\): expected value of additional information.

An orchestration policy could then choose among actions:

\[
a_t
\in
\{
\text{stop},
\text{refine},
\text{respecify},
\text{resample},
\text{test},
\text{review},
\text{switch model},
\text{escalate to human}
\}.
\]

This is the eventual quantitative alternative to rules such as:

> "The output looks pretty good; maybe ask the model to check it again."

The current work is several empirical steps away from supporting such a system.

---

# 47. Current Theoretical Commitments

At this stage, the framework commits to the following propositions.

1. **AI software generation is distributional at the level relevant to experimentation.**

2. **The empirical uncertainty of immediate interest belongs primarily to generated outcomes under defined conditions, not intrinsically to prompt text.**

3. **Conditional Kolmogorov complexity provides a legitimate theoretical primitive for reasoning about residual specification burden.**

4. **The information supplied by a prompt depends on what information is already available through the model.**

5. **The target of software construction is generally an acceptable equivalence class rather than one exact program.**

6. **Raw implementation diversity must be quotiented into scientifically meaningful behavioral or structural representations.**

7. **Implementation diversity and correctness are distinct quantities.**

8. **Shannon entropy over realization classes is an empirical ensemble quantity and should not be equated with Kolmogorov complexity.**

9. **Prompts and executable tests constrain software through different interfaces.**

10. **Tests are imperfect measurement apparatuses for construct satisfaction.**

11. **Tests become causal components of construction when their outputs influence subsequent generation.**

12. **Single-shot generation and feedback-driven refinement should therefore be modeled separately.**

13. **Independent adjudication is required to study evaluator inadequacy.**

14. **A universal scalar uncertainty measure is not currently justified.**

15. **Rate-distortion and MDL provide plausible theoretical frameworks for studying specification efficiency without requiring zero implementation diversity.**

16. **Information-theoretic quantities should be retained only where their probability spaces or algorithmic interpretations are explicit.**

17. **The ultimate scientific objective is quantitative orchestration, not preservation of any particular entropy formalism.**

---

# 48. Major Open Theoretical Questions

## 48.1 What is the best quotient space?

Behavioral equivalence may be too coarse.

Structural equivalence may be too implementation-specific.

Composite representations may become too sparse for entropy estimation.

The appropriate representation may depend on the orchestration decision being studied.

---

## 48.2 What is the correct algorithmic target?

Possible theoretical objects include:

\[
K(C\mid P,M),
\]

\[
K(\Omega_C\mid P,M),
\]

and:

\[
\min_{x\in\Omega_C}K(x\mid P,M).
\]

These answer different questions.

A mature theory must determine which corresponds most closely to specification burden.

---

## 48.3 How should acceptable implementation multiplicity be represented?

There may be no canonical probability distribution over all acceptable implementations.

A useful theory may therefore need local, model-conditioned measures rather than a universal construct entropy.

---

## 48.4 Which diversity measure is most useful?

Shannon entropy is only one candidate.

Alternatives include:

- Collision entropy.
- Effective number of classes.
- Simpson diversity.
- Rényi entropies.
- Total variation.
- Behavioral distance distributions.
- Graph-based diversity.
- Wasserstein-type distances.

The pilot should not privilege Shannon entropy merely because it motivated the original theory.

---

## 48.5 Can empirical realization entropy be related to algorithmic specification burden?

The pilot measures:

\[
H(B(X)\mid P,M,C).
\]

The deeper theoretical intuition concerns quantities such as:

\[
K(C\mid P,M).
\]

Whether these quantities possess a useful empirical relationship is unknown.

Establishing such a relationship would substantially strengthen the theoretical program.

Failure to establish one would imply that realization entropy should remain an empirical descriptor rather than a proxy for specification complexity.

---

## 48.6 How should semantic specification uncertainty be measured?

The pilot measures the consequences of specification through generated implementations.

A future theory may attempt to characterize specification uncertainty before generation.

That would require a substantially different methodology.

---

## 48.7 What is the appropriate distortion function?

A rate-distortion formulation requires:

\[
d_C(X).
\]

But software deviation is multidimensional.

Possible components include:

- Functional error.
- Architectural violation.
- Security risk.
- Performance deviation.
- Maintainability.
- Interface incompatibility.

A scientifically useful distortion function may therefore itself require a vector representation.

---

## 48.8 How should evaluator quality be represented?

Binary pass/fail outcomes discard substantial information.

Future work may model:

- Individual test outcomes.
- Defect classes.
- Coverage.
- Mutation sensitivity.
- Property-level evidence.
- Posterior correctness probabilities.

---

## 48.9 How should human knowledge enter the system?

Human developers contribute:

- Requirements.
- Domain knowledge.
- Test design.
- Review.
- Architectural judgment.
- Stopping decisions.

A mature theory of AI orchestration must eventually model human information and cost rather than treating the human as an external oracle.

---

## 48.10 How does the framework scale to multi-agent systems?

With multiple agents, additional variables appear:

- Agent specialization.
- Communication channels.
- Shared versus private context.
- Handoff artifacts.
- Independent versus correlated errors.
- Reviewer-generator dependence.

The same measurement principles may apply, but the causal and informational structure becomes substantially richer.

---

# 49. Stronger Research Proposition

The theory can now be stated more precisely:

> **AI-assisted software construction can be viewed as an information-constrained realization process. An intended construct contains requirements that must be supplied through some combination of model priors, prompts, evaluation feedback, tools, and human intervention. Conditional algorithmic complexity provides an idealized description of residual specification burden, while empirically observed realization distributions provide measurable ensemble-level descriptions of how effectively a prompt-model interaction constrains consequential implementation degrees of freedom. Evaluation supplies additional information about construct satisfaction, and iterative orchestration determines when and where further information should be introduced.**

This formulation preserves the original information-theoretic intuition without claiming that empirical Shannon entropy over generated programs is identical to Kolmogorov complexity.

---

# 50. Research Program Summary

The theory has evolved from an initial intuition:

> "A more complete prompt should have lower interpretation entropy."

into a more defensible hierarchy.

At the deepest theoretical level:

\[
K(C\mid P,M)
\]

asks how much specification information remains after accounting for the prompt and model.

At the empirical realization level:

\[
P(B(X)\mid P,M,C)
\]

describes what the model actually produces.

Its entropy:

\[
H(B(X)\mid P,M,C)
\]

characterizes realization diversity.

Correctness is separately represented by:

\[
P(A_C(X)=1\mid P,M,C).
\]

Evaluation produces additional information:

\[
I(A_C(X);Y\mid T).
\]

Feedback then changes the information available to subsequent construction steps.

The resulting research program is therefore not simply a theory of prompt entropy.

It is a theory of **information flow through AI-assisted construction**.

The immediate pilot asks whether a useful subset of these quantities can be measured in a controlled laboratory system.

If they can, subsequent research can ask whether they predict outcomes.

If they predict outcomes, decision theory can ask how they should influence interventions.

Only then does quantitative orchestration become justified.

---

# 51. Working Research Principle

> **Do not begin by assigning entropy to everything.**
>
> Identify the information required by the construct.
>
> Identify what information is already supplied by the model.
>
> Identify what information the prompt contributes.
>
> Define the realization process.
>
> Define the scientifically meaningful equivalence classes.
>
> Measure the resulting distributions.
>
> Independently adjudicate construct satisfaction.
>
> Measure what information evaluation contributes.
>
> Determine which quantities survive falsification.
>
> Then ask whether those quantities support better decisions.

Or, more compactly:

\[
\boxed{
\text{Specify}
\rightarrow
\text{Generate}
\rightarrow
\text{Measure}
\rightarrow
\text{Evaluate}
\rightarrow
\text{Learn}
\rightarrow
\text{Decide}
\rightarrow
\text{Orchestrate}
}
\]

The central ambition is not to prove that entropy governs AI-assisted software construction.

It is to determine whether **information itself can become an experimentally measurable currency for reasoning about how AI-assisted construction should be organized.**