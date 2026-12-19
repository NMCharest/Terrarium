# Terrarium: Theoretical Background

**Status:** Theoretical musing
**Revision:** 2026-12-10 (V3)  
**Scope:** Quantitative AI-assisted software construction; static realization ensembles, knowledge-bearing interventions, statistical learning connections, and operational measurement. This is a theoretical sandbox relating to the questions probed by the Terrarium systems.

## 1. Research proposition and conceptual commitments

AI-assisted software construction can be studied as a stochastic process of symbolic communication, interpretation, materialization, and evaluation. For a fixed model, decoding regime, and environment, a concrete prompt induces a distribution over **materialized implementations (artifact)**. The Terrarium research objective is to characterize how interventions in prompt-supplied, goal-relevant knowledge redistribute probability among constructive outcomes, and whether the resulting measurements can ultimately improve AI orchestration.

A **language** is treated as a relational representation system: symbolic statements convey relationships that acquire operational significance through interpretation by a receiving interpreter. We distinguish **information content** (encoded distinctions relative to a code or distribution), **meaning** (interpreted relationships), **epistemic warrant** (whether those relationships are justified), and **goal-relative constructive effect** (how an intervention changes the probability of outcomes relevant to a particular objective). 

We postulate coordinates that capture unique, disentangled axes of knowledge. These coordinates are **construct-relative**: the intended construct is teleological with respect to the knowledge space, so it is the construct that fixes the space's **cardinal dimensions**, each expressed in artifacts through a measurable observable (Section 4.1). Example cardinal dimensions are:

- **Ontological knowledge:** facts and relationships about types, operations, invariants, dependencies, and feasible transformations.
- **Objective knowledge:** desired behavior, acceptance conditions, and goal-relevant distinctions.

These coordinates suppose a **perfect language**: the theoretical language in which these coordinates are separable, so that knowledge can be supplied along any one cardinal dimension without moving the others. In practice, all natural languages are **imperfect languages**, with semantic redundancy and knowledge entanglements that project a single statement along multiple axes. Real prompts therefore realize mixtures of directions, and the coordinates of a real prompt are latent quantities to be identified rather than read off its text. An example of an entangled direction is:

- **Constructive knowledge:** relationships connecting feasible operations to acceptable implementations; projecting over ontological and objective content and model priors, not necessarily an independent stock of facts. Constructive knowledge is therefore treated as a **derived** quantity rather than a cardinal dimension: it is not assigned its own coordinate or conjugate observable in what follows.

Formulating a mathematical theory to help track these quantities and relations, and to provide falsifiable hypotheses for testing is the core motivation of this effort.

## 2. Conceptual primitives, static ensemble, and observables

Let $C$ denote the intended **construct** (the complete specification of a desired solution), $p \in \mathcal{P}$ a concrete **prompt**, $m$ a frozen **model** and decoding configuration, $e$ its **environment**, and $X$ a materialized code **artifact** or recorded generation outcome.

Define

$$
X\sim Q_{m,e}(\cdot\mid p)
$$

The microscopic state space $\mathcal X$ consists of materialized artifacts, including generation or extraction failures when these occur as recorded outcomes.

Let

$$
A_T:\mathcal X\rightarrow\mathcal Y_T
$$

denote a deterministic probe apparatus that maps artifacts to behavioral signatures. The probe signature space $\mathcal Y_T$ includes exceptional outcomes for artifacts that cannot be compiled, imported, or executed normally.

A subsequent behavioral coarse-graining

$$
B:\mathcal Y_T\rightarrow\mathcal B
$$

groups probe signatures into declared behavioral equivalence classes, inducing a partition of the microscopic artifact space into **behavioral macrostates**. Specifically, two artifacts are operationally equivalent under the probe apparatus $T$ when

$$
x_1\sim_T x_2
\iff
B(A_T(x_1))=B(A_T(x_2)).
$$

The intended construct defines an ideal acceptance predicate

$$
A_C:\mathcal X\rightarrow\{0,1\}
$$

and its corresponding ideal acceptance set

$$
\Omega_C=\{x\in\mathcal X:A_C(x)=1\}.
$$

The frozen finite-probe apparatus $T$ defines an operational acceptance rule

$$
a_T:\mathcal Y_T\rightarrow\{0,1\}
$$

and its corresponding operational acceptance set

$$
\Omega_T=
\{x\in\mathcal X:a_T(A_T(x))=1\}.
$$

The ideal and operational acceptance sets need not coincide:

$$
\Omega_C\neq\Omega_T
\quad\text{in general}.
$$

Their possible disagreement reflects the epistemic limitations of finite experimental observation. Ideal acceptance represents satisfaction of the complete construct specification, whereas operational acceptance represents satisfaction of the experimentally implemented criteria.

A **complete experimental observation variable**

$$
V:\mathcal X\rightarrow\mathcal V
$$

retains generation and extraction status, compilation and import status, execution exceptions, and probe outcomes, including artifacts without a normal behavioral signature. The probe signature is recoverable from this observation through a projection $\pi_T$ such that

$$
A_T=\pi_T\circ V.
$$

The measured distribution is the pushforward

$$
Q_p^V(v)
=
\Pr(V(X)=v\mid p,m,e),
$$

where $m$ and $e$ are held fixed throughout the experiment.

This formulation establishes a **static ensemble of artifacts**, its parameterized generating distribution, and associated experimentally observable **probe-signature** and **behavioral macrostate spaces**. It does not assert the existence of a kinetic trajectory through code states, define a time coordinate or propagator, or imply physical equilibration. The resulting distributions describe a **static effective landscape** induced by the generative model, prompt, and environment.

## 3. Static effective landscapes: information space

For any observed state $v$ with $Q_p^V(v)>0$, define its information-theoretic effective potential (surprisal)

$$
\mathcal E_p(v)=-\ln Q_p^V(v).
$$

This quantity has **units of information** (nats when using the natural logarithm, or bits when using base-2 logarithms, etc.)

Conditional Kolmogorov complexity $\mathcal K(x\mid p)$, the description burden of an artifact given the prompt, motivated this framework early on. The effective potential is its model-relative, computable counterpart: by the coding theorem, the negative logarithm of the universal distribution matches conditional Kolmogorov complexity up to an additive constant, and $\mathcal E_p$ replaces that universal distribution with the frozen generator $Q_{m,e}$. Correspondingly, Shannon entropy, the expected effective potential, carries the notion of artifact diversity.

For a region $\Gamma\subseteq\mathcal V$, define its probability

$$
Q_p^V(\Gamma)=\sum_{v\in\Gamma}Q_p^V(v),
$$

and, whenever $Q_p^V(\Gamma)>0$, its effective potential

$$
\mathcal E_p(\Gamma)=-\ln Q_p^V(\Gamma).
$$

Consequently, the effective potential of a region is the negative log-sum-exp over its constituent states:

$$
\mathcal E_p(\Gamma)
=
-\ln\left(
\sum_{v\in\Gamma}e^{-\mathcal E_p(v)}
\right),
$$

rather than the arithmetic mean of their potentials.

State multiplicity can increase aggregate accessibility even when no constituent state is especially probable. For example, if a region contains $N$ equiprobable states, each with probability $q$, then

$$
\mathcal E_p(\Gamma)
=
-\ln(Nq)
=
\mathcal E_p(v)-\ln N.
$$

This illustrates how multiplicity contributes to the accessibility of a coarse-grained region. In general, constituent states need not be equiprobable, and aggregate accessibility depends on their full probability distribution.

A landscape is *representation-dependent*. Raw code artifacts, probe signatures, behavioral macrostates, and coarse operational regions yield distinct but mathematically compatible views. The definitions above apply at any of these levels by replacing $Q_p^V$ with the corresponding pushforward distribution, and the potential of a coarse state is the negative log-sum-exp of the potentials of the finer states it contains. Coarse-graining discards distinctions, so finer-resolution probabilities cannot generally be reconstructed from coarse-grained probabilities alone.

For two prompt conditions $p$ and $p'$, and any state $v$ satisfying $Q_p^V(v)>0$ and $Q_{p'}^V(v)>0$, define

$$
\Delta\mathcal E_{p\to p'}(v)
=
-\ln\frac{Q_{p'}^V(v)}{Q_p^V(v)}.
$$

This **log probability ratio** quantifies the relative reweighting of a state between prompt conditions. Under controlled experimental conditions in which the prompt is varied while the model, decoding configuration, environment, and other relevant factors remain fixed, it characterizes the redistribution of probability mass associated with a concrete prompt intervention.

The sign has a direct interpretation:

- $\Delta\mathcal E_{p\to p'}(v)<0$: the state becomes more probable under $p'$.
- $\Delta\mathcal E_{p\to p'}(v)>0$: the state becomes less probable under $p'$.
- $\Delta\mathcal E_{p\to p'}(v)=0$: the state's probability is unchanged.

The underlying distributions may have different supports. Genuine zero-probability states can produce divergent log probability ratios, but these **structural zeros** must be distinguished from **sampling zeros** arising from finite experimental observations.

Experimentally, the generating distributions are unknown and must be estimated from sampled artifacts. Let $\widehat Q_p^V(v)$ denote an estimated state probability under prompt $p$. The corresponding empirical effective-potential difference is

$$
\widehat{\Delta\mathcal E}_{p\to p'}(v)
=
-\ln
\frac{\widehat Q_{p'}^V(v)}
{\widehat Q_p^V(v)},
$$

where the expression requires positive estimated probabilities or an explicitly declared treatment of zero counts.

Zero observed counts do not establish zero underlying probability. Empirical comparisons should therefore report sampling uncertainty and use a declared smoothing or partial-identification procedure where necessary, rather than automatically interpreting unobserved states as having infinite effective potential.

Together, these definitions establish an **information-theoretic landscape of state accessibility**. Prompt interventions can redistribute probability across observed states and coarse-grained regions without implying any kinetic trajectory, physical equilibration, or thermodynamic mechanism.

### 3.1 The operational-region decomposition model

Use a deterministic, exhaustive, mutually exclusive partition of $\mathcal V$ into operational regions, with region label $R=r(V(X))$ determined by the fixed probe apparatus. This defines operational macrostates, set in sans-serif to distinguish them from other symbols: $\mathsf A$ (all required probes pass, so that $\mathsf A=\{v:a_T(\pi_T(v))=1\}$ and $\pi_{\mathsf A}(p)=\Pr(X\in\Omega_T\mid p)$), $\mathsf D$ (evaluable with behavioral deviations but no hard obstruction), $\mathsf E$ (exception/compilation/hard obstruction), and $\mathsf N$ (no usable artifact: generation or extraction failure). An observation that qualifies for both $\mathsf E$ and $\mathsf N$ is assigned to $\mathsf E$.

Write $\pi_r(p)=\Pr(R=r\mid p)$, so $\sum_r\pi_r(p)=1$. The exact chain rule expansion, provided $R$ is determined by complete $V$, is

$$H(V\mid p)=H(R\mid p)+\sum_r\pi_r(p)H(V\mid R=r,p).$$

It separates between-region uncertainty from within-region diversity. 

Note the identity of probability-mass conservation $\sum_r\Delta\pi_r=0$.

This decomposition distinguishes changes in the probability of broad operational outcomes from changes in the diversity of outcomes within those regions, allowing prompt interventions to be characterized along both dimensions.

## 4. Knowledge interventions as external control fields

### 4.1 Construct-anchored knowledge coordinates

The intended construct $C$ is teleological with respect to the knowledge space: the dimensions along which knowledge matters are those along which artifacts can approach or depart from $C$. The construct therefore supplies the **cardinal dimensions** of the knowledge space. Each cardinal dimension $i$ is expressed in artifacts through a fixed, measurable artifact-level observable, collected as

$$
\mathbf K_C=(K_1,\ldots,K_d),
\qquad
K_i:\mathcal X\rightarrow\mathbb R.
$$

The orientation of each knowledge coordinate is anchored to the construct rather than to properties of prompt text. In the running example, the cardinal dimensions are ontological ($i=O$) and objective ($i=G$) knowledge, with observables $K_O$ and $K_G$ (Section 5.1).

To each concrete prompt $p$ we associate **knowledge coordinates**

$$
\boldsymbol\lambda(p;C)=\big(\lambda_1(p;C),\ldots,\lambda_d(p;C)\big)\in\Lambda_C,
$$

the construct-relative position of the knowledge that $p$ supplies, measured from a reference prompt $p_0$ with $\boldsymbol\lambda(p_0;C)=\mathbf 0$.

**Ideal and realized coordinates.** In a perfect language (Section 1), knowledge can be supplied along one cardinal dimension at a time: for any $\boldsymbol\lambda$ and any $i$, there are prompts whose coordinates differ from $\boldsymbol\lambda$ only in component $i$. The theoretical coordinates are defined at this ideal. In an imperfect language, a change of wording intended to move one coordinate generally moves several, so a realized change is the intended displacement plus off-axis leakage. Real prompts reach points of $\Lambda_C$ only along such entangled directions.

**Coordinate sufficiency (idealization).** For a frozen model and environment, the theory assumes that the generative distribution depends on the prompt only through its knowledge coordinates:

$$
Q_{\boldsymbol\lambda}(x)
=
Q_{m,e}(x\mid p)
\qquad
\text{for any } p \text{ with } \boldsymbol\lambda(p;C)=\boldsymbol\lambda .
$$

This idealization belongs with the perfect language. Real prompts also differ in content that does not project onto $\mathbf K_C$, such as wording, length, and ordering. For them, $Q_{\boldsymbol\lambda}$ is the ideal distribution that prompts with coordinates $\boldsymbol\lambda$ approximate.

**Identification.** Knowledge coordinates are latent: they are neither read off the prompt text nor directly observed, while the cardinal observables $K_i$ are measurable. How the coordinates are identified, and how a designer's beliefs about them relate to their true values, is the subject of Section 7.

### 4.2 The external control field

We adopt the interpretation that **prompt-supplied knowledge acts as an external control field** on the generative system, with field strengths given by the knowledge coordinates $\boldsymbol\lambda$. The model and its parameters are intrinsic to the system under investigation, while the prompt supplies externally manipulated conditions that redistribute probability across the artifact state space. We call $Q_{\boldsymbol\lambda}$ the **field-distorted distribution**: the generative distribution as redistributed by the field $\boldsymbol\lambda$, relative to the reference $Q_0=Q_{\mathbf 0}$.

This interpretation distinguishes three related but non-equivalent concepts:

1. **Intervention geometry:** The semantic, lexical, example-based, and implementation-guidance differences separating concrete prompts. Knowledge coordinates summarize the construct-relevant part of these differences but do not necessarily constitute fundamental or uniformly spaced measures of knowledge.

2. **Response geometry:** The changes in artifact probabilities, effective potentials, and coarse-grained state accessibility induced by prompt interventions.

3. **Internal mechanism:** The model's latent computational processes through which supplied representations influence generation. These mechanisms are not directly identified by observing output distributions alone.

A conceptual continuous extension may be considered if a meaningful differentiable parameterization of prompt knowledge exists. However, finite experimental prompt grids do not require such an extension, and their coordinates need not possess a natural metric.

The external-field interpretation does not presume linear, additive, or separable coupling between knowledge coordinates and effective potentials. Interventions may produce nonlinear and interacting changes in the generative distribution.

Thus, the external field is **anchored theoretically to the construct's cardinal dimensions and realized operationally through controlled prompt variation**, while the functional relationship between knowledge coordinates and the resulting probability landscape remains an empirical question.

## 5. Generalized response, conjugate quantities, and statistical response theory
Suppose a future family of knowledge interventions admits a differentiable parameterization, has suitable common support, and permits differentiation under the sum.

Define the **score**, or state-specific statistical response field,

$$
s_i(x;\boldsymbol\lambda)
=
\frac{\partial}{\partial\lambda_i}
\ln Q_{\boldsymbol\lambda}(x)
=
-\frac{\partial\mathcal E_{\boldsymbol\lambda}(x)}
{\partial\lambda_i}.
$$

Under these assumptions, normalization implies

$$
\mathbb E_{Q_{\boldsymbol\lambda}}[s_i]=0.
$$

The score describes the local sensitivity of an artifact's log probability to an external knowledge-control coordinate. It has the mathematical form of a **generalized force conjugate to that coordinate**. No physical force, thermodynamic potential, or equilibrium mechanism is implied; this is meant as a convenient metaphor.

For a fixed goal-relevant observable $a(x)$, such as operational acceptance $a_T(A_T(x))$ or partial-probe fidelity,

$$
\frac{\partial}{\partial\lambda_i}
\mathbb E_{Q_{\boldsymbol\lambda}}[a(X)]
=
\mathbb E_{Q_{\boldsymbol\lambda}}
[a(X)s_i(X;\boldsymbol\lambda)]
=
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(a,s_i).
$$

This **score-function (likelihood-ratio) identity** connects externally supplied knowledge interventions to changes in the expected value of goal-relevant observables. The score describes state-specific probability redistribution, while its covariance with an observable determines the corresponding aggregate response.

If the observable itself depends explicitly on $\boldsymbol\lambda$, the response includes an additional term:

$$
\frac{\partial}{\partial\lambda_i}
\mathbb E_{Q_{\boldsymbol\lambda}}[a(X;\boldsymbol\lambda)]
=
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(a,s_i)
+
\mathbb E_{Q_{\boldsymbol\lambda}}
\left[
\frac{\partial a}{\partial\lambda_i}
\right].
$$

A model's training loss, an evaluator's acceptance function, and a researcher's utility function are distinct quantities and must not be conflated. The response identity characterizes changes in expected observables under controlled interventions, not necessarily learning or parameter adaptation within the frozen model.


### 5.1 Exponential-family hypothesis and conjugate knowledge observables

Consider whether external knowledge interventions redistribute artifact probabilities through exponential tilting of a reference distribution:

$$
Q_{\boldsymbol\lambda}(x)
=
\frac{
Q_0(x)\exp\left[
\lambda_OK_O(x)+\lambda_GK_G(x)
\right]
}{
Z(\boldsymbol\lambda)
},
$$

where

$$
Z(\boldsymbol\lambda)
=
\sum_x Q_0(x)
\exp\left[
\lambda_OK_O(x)+\lambda_GK_G(x)
\right].
$$

Here $Q_0=Q_{\mathbf 0}$ is the reference distribution of Section 4, and $\boldsymbol\lambda=(\lambda_O,\lambda_G)$ are the construct-anchored knowledge coordinates for the two cardinal dimensions of the running example.

The functions

$$
K_i:\mathcal X\rightarrow\mathbb R
$$

are **artifact-level knowledge observables**. Each measures a recognizable property of an artifact associated with a particular dimension of the intended construct's knowledge space.

The index $i$ identifies the **orientation or character of knowledge** represented by the observable: the dimension of the broader knowledge space onto which the artifact property projects. In the running example, these are the construct's cardinal observables $\mathbf K_C=(K_O,K_G)$ of Section 4.1: $K_O(x)$ measures the extent to which an artifact expresses the ontological structure of the construct, while $K_G(x)$ measures its fidelity to the construct's objective requirements.

These observables describe properties of artifacts, not quantities of knowledge stored internally by the model or amounts of knowledge supplied in a particular prompt. Their definitions are fixed across intervention conditions and must be independently operationalized.

For a sampled artifact $X\sim Q_{\boldsymbol\lambda}$, the corresponding ensemble expectation is

$$
\boxed{
\langle K_i\rangle_{\boldsymbol\lambda}
=
\mathbb E_{Q_{\boldsymbol\lambda}}[K_i(X)]
=
\sum_x Q_{\boldsymbol\lambda}(x)K_i(x).
}
$$

The distinction is fundamental: $K_i(x)$ characterizes an individual artifact, while $\langle K_i\rangle_{\boldsymbol\lambda}$ characterizes the expected expression of that knowledge dimension across the generated ensemble.

#### Conjugate response and generating function

Define the log-partition function

$$
\psi(\boldsymbol\lambda)=\ln Z(\boldsymbol\lambda).
$$

Assuming the partition function is finite and the required derivatives exist, its derivatives generate the ensemble expectations and covariance structure:

$$
\boxed{
\frac{\partial\psi}{\partial\lambda_i}
=
\langle K_i\rangle_{\boldsymbol\lambda}
}
$$

and

$$
\boxed{
\frac{\partial^2\psi}
{\partial\lambda_i\partial\lambda_j}
=
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(K_i,K_j).
}
$$

Equivalently,

$$
\frac{\partial\langle K_i\rangle_{\boldsymbol\lambda}}
{\partial\lambda_j}
=
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(K_i,K_j).
$$

The external knowledge coordinate $\lambda_i$ and the ensemble expectation $\langle K_i\rangle_{\boldsymbol\lambda}$ therefore form a **conjugate control-response pair** under the exponential-family hypothesis.

In particular,

$$
\frac{\partial\langle K_i\rangle_{\boldsymbol\lambda}}
{\partial\lambda_i}
=
\operatorname{Var}_{Q_{\boldsymbol\lambda}}(K_i)
\geq 0.
$$

Increasing a natural parameter cannot decrease the expected value of its own conjugate observable. This is a testable restriction of the proposed model, provided the experimental knowledge coordinate genuinely corresponds to the specified natural parameter.

Cross-responses, however, may have either sign:

$$
\frac{\partial\langle K_i\rangle_{\boldsymbol\lambda}}
{\partial\lambda_j}
=
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(K_i,K_j),
\qquad i\neq j.
$$

Thus, increasing one form of supplied knowledge may increase or decrease the expected expression of another knowledge dimension, depending on the covariance structure of the generated ensemble.

#### Relative accessibility and the variational interpretation

The exponential-family hypothesis imposes a specific structure on the redistribution of artifact probabilities.

For any two artifacts $x_1,x_2$ with positive reference probability,

$$
\ln\frac{Q_{\boldsymbol\lambda}(x_1)}
{Q_{\boldsymbol\lambda}(x_2)}
=
\ln\frac{Q_0(x_1)}{Q_0(x_2)}
+
\sum_i\lambda_i
\left[K_i(x_1)-K_i(x_2)\right].
$$

The partition function cancels from this relative-probability expression. Consequently, the hypothesis predicts that log-relative artifact accessibility varies affinely with the natural knowledge coordinates, according to fixed differences in artifact-level observables.

The same distribution admits an equivalent variational characterization:

$$
\boxed{
Q_{\boldsymbol\lambda}
=
\underset{P}{\operatorname{argmax}}
\left[
\sum_i\lambda_i\mathbb E_P[K_i]
-
D_{\mathrm{KL}}(P\|Q_0)
\right],
}
$$

where the optimization is over probability distributions $P$ absolutely continuous with respect to $Q_0$.

The corresponding optimal value is

$$
\boxed{
\psi(\boldsymbol\lambda)
=
\sup_P
\left[
\sum_i\lambda_i\mathbb E_P[K_i]
-
D_{\mathrm{KL}}(P\|Q_0)
\right].
}
$$

This expresses the exponential-family hypothesis as a **relative-information redistribution principle**: the external knowledge field favors distributions exhibiting greater expected values of selected artifact properties, while departure from the reference distribution incurs a relative-information cost.

This variational principle is mathematically equivalent to exponential tilting. It does not establish that the generative model internally performs such an optimization.

Defining a free-energy-like potential

$$
\mathcal F(\boldsymbol\lambda)
=
-\ln Z(\boldsymbol\lambda)
$$

gives

$$
\frac{\partial\mathcal F}{\partial\lambda_i}
=
-\langle K_i\rangle_{\boldsymbol\lambda}.
$$

This potential is meaningful only relative to the specified reference distribution $Q_0$ and the assumed tilting model. By contrast, defining $\mathcal E_{\boldsymbol\lambda}(x)=-\ln Q_{\boldsymbol\lambda}(x)$ directly produces a normalized distribution whose partition sum is one. It cannot independently generate a nontrivial partition function or free-energy derivative.

#### Interactions between knowledge dimensions

The additive exponential-family model permits interactions in aggregate observables through their covariance structure, even without explicit coupling between external knowledge coordinates.

For example,

$$
\frac{\partial\langle K_G\rangle_{\boldsymbol\lambda}}
{\partial\lambda_O}
=
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(K_O,K_G).
$$

This represents a **distribution-mediated interaction**: changes along one knowledge coordinate alter the expected expression of another through statistical associations among artifact properties.

An explicit coupling hypothesis may instead introduce an additional term:

$$
Q_{\boldsymbol\lambda}(x)
\propto
Q_0(x)
\exp\left[
\lambda_OK_O(x)
+
\lambda_GK_G(x)
+
\lambda_O\lambda_GK_{OG}(x)
\right].
$$

Here $K_{OG}(x)$ is a separately defined artifact-level observable associated with the joint expression of ontological and objective knowledge dimensions.

Unlike the additive model, this formulation permits nonadditive dependence of artifact log-relative probabilities on the intervention coordinates.

However, observed nonadditivity in aggregate experimental outcomes does not uniquely identify an explicit coupling feature. Such effects may also arise from covariance-mediated responses, nonlinear mappings between experimental prompt levels and natural parameters, or other departures from the assumed model.

#### Identifiability and experimental interpretation

The knowledge observables $K_i$ must be defined independently of the prompt conditions and retain consistent meanings across interventions. Their indices identify declared projections of artifact properties onto the broader knowledge space, rather than quantities inferred solely from the fitted probability distribution.

The natural parameters $\lambda_i$ likewise require an explicit operational interpretation. A discrete factorial prompt design does not, by itself, establish that its experimental levels are uniformly spaced natural parameters.

Furthermore, the feature representation is not intrinsically unique. Changes in feature scale or offset can be compensated by corresponding parameter transformations without changing the resulting distribution. Independent definitions, normalization conventions, or other identifying restrictions are therefore necessary.

The hypothesis also depends on the level of representation. An exponential-family model defined over microscopic artifacts does not generally retain the same fixed-feature form after coarse-graining into probe signatures or behavioral macrostates. Such preservation requires additional structure, for example, that the relevant observables remain constant within the coarse-grained classes.

Accordingly, the exponential-family hypothesis should be treated as a **candidate effective model of knowledge-induced probability redistribution**, not as an established property of language-model generation.

Its scientific content lies in the testable relationships it proposes among:

1. **External knowledge coordinates** $\lambda_i$, representing controlled interventions.
2. **Artifact-level knowledge observables** $K_i(x)$, representing recognizable projections of construct-relevant properties.
3. **Ensemble expectations** $\langle K_i\rangle_{\boldsymbol\lambda}$, representing the expected expression of those properties under the field-distorted distribution $Q_{\boldsymbol\lambda}$.
4. **Response and covariance structure**, describing how those expectations change under knowledge interventions.

Whether these relationships adequately describe the generative ensemble remains an empirical question.
### 5.2 Static differential relations and integrability of knowledge response

For the specified exponential-family hypothesis, the free-energy-like statistical potential obeys

$$
d\mathcal F
=
-\langle K_O\rangle_{\boldsymbol\lambda}\,d\lambda_O
-\langle K_G\rangle_{\boldsymbol\lambda}\,d\lambda_G.
$$

This is a differential identity for a chosen statistical potential, analogous in mathematical form to generalized conjugate force–displacement relations.

The ensemble expectations define the negative gradient of the potential:

$$
\nabla_{\boldsymbol\lambda}\mathcal F
=
-\langle\mathbf K\rangle_{\boldsymbol\lambda}.
$$

Consequently, the conjugate response field is conservative wherever the assumed potential is well-defined and sufficiently smooth. For any closed path $\gamma$ within such a domain,

$$
\oint_\gamma
\sum_i\langle K_i\rangle_{\boldsymbol\lambda}
\,d\lambda_i
=
0.
$$

Equivalently, the mixed derivatives satisfy an integrability condition:

$$
\boxed{
\frac{\partial\langle K_O\rangle_{\boldsymbol\lambda}}
{\partial\lambda_G}
=
\frac{\partial\langle K_G\rangle_{\boldsymbol\lambda}}
{\partial\lambda_O}
=
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(K_O,K_G).
}
$$

This symmetry is a **testable restriction of the proposed exponential-family model**, provided the intervention coordinates correspond to its natural parameters and the artifact observables are independently and consistently defined.

The same response structure suggests a possible application to experimental prompt construction. For a goal-relevant observable such as objective fidelity,

$$
d\langle K_G\rangle_{\boldsymbol\lambda}
=
\operatorname{Cov}(K_G,K_O)\,d\lambda_O
+
\operatorname{Var}(K_G)\,d\lambda_G.
$$

Thus, the local effect of increasing one knowledge coordinate depends not only on its direct conjugate response but also on statistical associations with other artifact properties.

In principle, measured response gradients could inform the selection of subsequent knowledge interventions, favoring directions that increase expected goal-relevant properties. Such navigation would require an empirically justified coordinate system and sufficiently resolved response estimates.

For finite prompt grids, these relationships motivate exploratory finite-difference analyses rather than assuming the existence of a continuous or differentiable knowledge manifold.

The differential relations therefore provide **integrability conditions and candidate principles for navigating knowledge-intervention space**, while remaining conditional on the exponential-family hypothesis.

### 5.3 Faithful and perfect languages, construct-directed monotonicity, and ideal generative response

Consider an idealized **faithful language**, capable of representing the intended construct $C$ with complete semantic fidelity. Such a language preserves the relevant ontological and objective knowledge without ambiguity, omission, or distortion.

Faithfulness is distinct from the **perfect language** of Section 1, whose defining property is separability: knowledge can be supplied along one cardinal dimension at a time. The two idealizations are independent. Faithfulness concerns what can be expressed, and separability concerns whether it can be supplied one dimension at a time. The ideal knowledge coordinates of Section 4 presuppose both.

Representational faithfulness, however, does not imply perfect generative response. A frozen model may fail to interpret, integrate, or operationalize correctly supplied knowledge, even when that knowledge is expressed without representational loss.

We therefore distinguish three properties:

1. **Representational completeness:** The language can express the full specification of the intended construct.
2. **Semantic fidelity:** Additional correctly supplied knowledge preserves the meaning of previously established constraints without introducing contradictions or ambiguity.
3. **Generative monotonicity:** Increasing correctly supplied knowledge does not worsen the generated ensemble with respect to the intended construct, in one of the two senses defined below.

The first two characterize a faithful language. The third characterizes an idealized language-model coupling (**comprehension coupling**) and constitutes an additional assumption about generative response.

#### Construct-directed monotonicity

Let

$$
D_C:\mathcal X\rightarrow\mathbb R_{\geq0}
$$

denote a fixed measure of artifact distance from the intended construct, satisfying

$$
D_C(x)=0
\iff
x\in\Omega_C.
$$

The distance function represents deviation from the complete construct specification, rather than merely failure of the finite experimental probe suite. Its existence is assumed for the theoretical formulation; it need not be completely observable in practice.

Let $\boldsymbol\lambda$ parameterize correctly supplied knowledge along the construct's cardinal dimensions, through an idealized language-model interface: a faithful, perfect language under coordinate sufficiency (Section 4.1). We state construct-directed monotonicity in two forms.

**Weak (dimension-wise) form.** We adopt the following axiom:

$$
\boxed{
\frac{\partial}{\partial\lambda_i}
\mathbb E_{Q_{\boldsymbol\lambda}}[K_i(X)]
\geq0
\qquad\forall i.
}
$$

Increasing correctly supplied knowledge along a cardinal dimension does not decrease the expected expression of that dimension in generated artifacts. The weak form is stated for any response model satisfying the regularity assumptions of Section 5.

**Strong (complete-construct) form.** We pose the following conjecture:

$$
\boxed{
\frac{\partial}{\partial\lambda_i}
\mathbb E_{Q_{\boldsymbol\lambda}}[D_C(X)]
\leq0
\qquad\forall i.
}
$$

Increasing correctly supplied knowledge along any cardinal dimension does not increase the expected distance of the generated ensemble from the complete construct. Whether the strong form follows from the weak form together with faithfulness and comprehension coupling, or requires further assumptions, is left open.

In general, neither form implies the other. The weak form constrains each cardinal observable separately. An increase in $\langle K_i\rangle_{\boldsymbol\lambda}$ can be accompanied by losses along other dimensions that increase expected construct distance.

In both forms, strict inequality indicates an improving response, while equality permits saturation, redundancy, or an intervention that produces no measurable improvement.

Neither form requires every individual artifact to improve. Rather, each constrains the aggregate response of the generative probability distribution.

Both forms are defined with respect to a fixed construct $C$ and a consistent parameterization of knowledge interventions. They do not assert that arbitrary prompt modifications, contradictory information, or increases in textual complexity must improve generative outcomes.

#### Relationship to the exponential-family hypothesis

Under the exponential-family hypothesis of Section 5.1, the weak form holds by construction:

$$
\frac{\partial\langle K_i\rangle_{\boldsymbol\lambda}}
{\partial\lambda_i}
=
\operatorname{Var}_{Q_{\boldsymbol\lambda}}(K_i)
\geq0.
$$

This is a tautology of the model, recorded for clarity. Once the knowledge coordinates are natural parameters conjugate to construct-anchored observables, dimension-wise monotonicity is built into the response.

The strong form is not guaranteed by exponential tilting. The score-function identity gives

$$
\frac{\partial}{\partial\lambda_i}
\mathbb E_{Q_{\boldsymbol\lambda}}[D_C(X)]
=
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(D_C,K_i),
$$

so, under the stated assumptions, the strong form is equivalent to

$$
\boxed{
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(D_C,K_i)
\leq0
\qquad\forall i.
}
$$

A knowledge intervention may increase the expression of one dimension while adversely affecting other dimensions, producing a net increase in construct distance. The covariance condition therefore distinguishes **conjugate response**, which the weak form describes, from **construct-directed response**, which the strong form describes.

**A sufficient condition.** Suppose construct fidelity is a nonnegative combination of the cardinal observables,

$$
-D_C(x)=c+\sum_j w_jK_j(x),
\qquad
w_j\geq0.
$$

Then

$$
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(-D_C,K_i)
=
\sum_j w_j\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(K_j,K_i),
$$

which is nonnegative whenever the cardinal observables are pairwise nonnegatively covarying under $Q_{\boldsymbol\lambda}$, since the $j=i$ term is a variance. In that case the strong form follows from the model. Without such structure, the strong form remains a conjecture to be proven or refuted.

#### Construct fidelity and goal-directed response

Define a construct-fidelity observable

$$
U_C(x)=-D_C(x).
$$

The strong form can equivalently be expressed as

$$
\boxed{
\frac{\partial}{\partial\lambda_i}
\mathbb E_{Q_{\boldsymbol\lambda}}[U_C(X)]
\geq0,
}
$$

and, under the exponential-family hypothesis, as

$$
\boxed{
\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(U_C,K_i)
\geq0.
}
$$

This formulation emphasizes that the desired response is not merely increased expression of a particular knowledge dimension, but increased expected fidelity to the complete intended construct.

The distinction is especially important when knowledge dimensions interact. Ontological fidelity, objective fidelity, and derived quantities such as constructive fidelity may each respond differently to external interventions. Improvement along one dimension need not guarantee improvement of the complete artifact.

#### Theoretical status and empirical implications

The weak form is proposed as an **idealized axiom** of comprehension coupling; under the exponential-family hypothesis it holds by construction. The strong form is a **conjecture**. Neither is proposed as an established property of language models.

Together they define reference conditions against which real language-model systems may be evaluated.

Empirical violations may arise from imperfect representation, incomplete model interpretation, interactions among knowledge dimensions, limitations of the generative process, or inadequacies in the chosen intervention coordinates and artifact observables.

Furthermore, the ideal distance function $D_C$ may not be directly measurable. Finite experimental probes provide operational approximations of construct fidelity, but their agreement with the ideal distance cannot be assumed.

Consequently, observed monotonicity in operational acceptance or partial-probe fidelity provides evidence about the measured response, not proof of monotonic convergence toward the complete construct.

The proposed forms establish a conceptual boundary:

**A faithful language preserves and communicates construct-relevant knowledge without representational loss, and a perfect language additionally allows that knowledge to be supplied one cardinal dimension at a time. A perfect language-model coupling ensures, at minimum, that supplying more correct knowledge along a dimension does not reduce that dimension's expected expression (weak form). Whether it also ensures that expected construct fidelity cannot worsen (strong form) is open.**

This distinction separates the theoretical properties of knowledge representation from the empirical response of a generative system to externally supplied knowledge.


## 6. Learning objectives, units, and the information connection

An objective or loss function is not automatically a quantity of knowledge. Its units and interpretation depend on its definition.

- A negative log-likelihood $\ell(x)=-\ln q(x)$ is measured in nats per observation (or bits for base-2 logarithms). Its expectation under a declared data distribution is cross-entropy. This establishes a **shared logarithmic unit of information** with the effective potential $\mathcal E=-\ln Q$.
- A KL divergence $D_{\mathrm{KL}}(P\|Q)$ is likewise measured in nats or bits, provided the distributions and their supports are appropriately specified.
- A generic task loss, such as squared error, latency, monetary cost, or 0–1 error, retains the units implied by its definition. It does not automatically possess information units.
- A binary acceptance observable is dimensionless, and its ensemble expectation is a probability. Its derivative with respect to a dimensionless intervention parameter describes a probability response, not an amount of knowledge.

### Units of knowledge coordinates

Taken separately, neither the knowledge coordinates $\lambda_i$ nor the cardinal observables $K_i(x)$ need possess information units: each $K_i$ carries the units of its operational definition, and $\lambda_i$ is a latent coordinate (Section 4.1).

Under the exponential-family hypothesis of Section 5.1, however, their product acquires information units exactly. Since

$$
\ln\frac{Q_{\boldsymbol\lambda}(x)}{Q_0(x)}
=
\sum_i\lambda_iK_i(x)-\psi(\boldsymbol\lambda),
$$

each term $\lambda_iK_i(x)$ is a contribution to a log probability ratio and is measured in nats. Each coordinate $\lambda_i$ is therefore measured in **nats per unit of $K_i$**, and $\psi$ and $\mathcal F$ are measured in nats. In the construct-distance Gibbs model below, $\beta$ is measured in nats per unit of construct distance.

The connection between knowledge, learning objectives, and information theory is therefore **structural and conditional**, rather than a universal dimensional identity. The condition can be named: information units appear when the exponential-family hypothesis holds, and only in the conjugate product $\lambda_iK_i$.

### Construct distance as a goal-relevant loss

The ideal construct distance $D_C$ of Section 5.3 defines an ideal expected loss

$$
\boxed{
\mathcal L_C(\boldsymbol\lambda)
=
\mathbb E_{Q_{\boldsymbol\lambda}}[D_C(X)],
}
$$

the expected distance of generated artifacts from the intended construct under a specified knowledge intervention. As noted in Section 5, it is distinct from the model's training loss, the evaluator's finite-probe loss, and any separately defined researcher utility.

In this notation, the strong form of construct-directed monotonicity (Section 5.3) is

$$
\boxed{
\frac{\partial\mathcal L_C}
{\partial\lambda_i}
\leq0
\qquad\forall i,
}
$$

and, under the exponential-family hypothesis, $\partial\mathcal L_C/\partial\lambda_i=\operatorname{Cov}_{Q_{\boldsymbol\lambda}}(D_C,K_i)$. The strong form is thus an **alignment condition** between the expression of each cardinal dimension and fidelity to the complete construct.

This is a monotonicity condition, not an optimality condition. It does not require the generative distribution to minimize $\mathcal L_C$, concentrate exclusively on ideal solutions, or follow a particular statistical family.

### KL-regularized loss minimization and the Gibbs model

For a reference distribution $Q_0$, a fixed loss $L(x)$, and a regularization parameter $\beta>0$, consider

$$
\boxed{
\min_Q
\left\{
\mathbb E_Q[L(X)]
+
\beta^{-1}D_{\mathrm{KL}}(Q\|Q_0)
\right\}.
}
$$

Assuming the required expectations and normalization are well-defined, the optimizer is

$$
\boxed{
Q_\beta^*(x)
=
\frac{
Q_0(x)e^{-\beta L(x)}
}{
Z_L(\beta)
},
\qquad
Z_L(\beta)
=
\sum_x Q_0(x)e^{-\beta L(x)}.
}
$$

This is the Gibbs variational principle, or KL-regularized risk minimization. It is a special case of the exponential tilting of Section 5.1, with $K(x)=-L(x)$ and $\lambda=\beta$, and balances lower expected loss against departure from the reference ensemble, measured by relative information.

When $L(x)=D_C(x)$,

$$
Q_\beta^*(x)
\propto
Q_0(x)e^{-\beta D_C(x)},
\qquad
\frac{d}{d\beta}
\mathbb E_{Q_\beta^*}[D_C(X)]
=
-\operatorname{Var}_{Q_\beta^*}(D_C)
\leq0.
$$

In the language of Section 5.3, this is the case in which **the construct supplies a single cardinal dimension whose observable is fidelity itself**, $K=-D_C$. The weak and strong forms of construct-directed monotonicity then coincide, which is why monotonic improvement follows as a mathematical consequence. It is also the simplest instance of the sufficient condition of Section 5.3, with a single weight $w=1$.

In the multidimensional model, by contrast, each $K_i$ is a distinct projection of construct-relevant knowledge, and the weak form does not by itself deliver the strong form.

The Gibbs formulation provides a principled hypothesis for goal-dependent reweighting of a reference ensemble. It does not establish that Terrarium's prompt-conditioned model solves the corresponding optimization, that its decoding temperature equals $1/\beta$, or that the ideal construct-distance function is available to the generator.

### Hierarchy of commitments

These relationships form a ladder of increasingly restrictive theoretical commitments:

1. **General statistical response:** Knowledge interventions alter the generative distribution, and changes in expected observables are characterized by score-function identities under appropriate regularity assumptions.
2. **Exponential-family response:** Knowledge coordinates redistribute probability through fixed cardinal observables, generating conjugate expectations and covariance-based response relations. The weak form of construct-directed monotonicity holds by construction.
3. **Strong construct-directed monotonicity:** Increasing correctly supplied knowledge along any cardinal dimension does not worsen expected construct fidelity. This is conjectured, and holds under the sufficient condition of Section 5.3.
4. **Construct-distance Gibbs model:** The one-dimensional case $K=-D_C$, in which the weak and strong forms coincide and the strong form holds by construction.

Each level is a hypothesis about the generative ensemble. Levels 2 and 4 are statistical models, while level 3 is a property of response. In particular, the strong form neither requires the exponential-family model nor implies that the distribution is Gibbs, and an arbitrary exponential-family response guarantees the weak form but not the strong form.

The ideal construct distance $D_C$ may not be directly measurable. Finite experimental probes provide operational approximations of construct fidelity, but these need not preserve the ordering or geometry of the ideal distance.

### Distinct quantities

The theory keeps the following quantities distinct:

- **Effective potential** concerns the information-theoretic accessibility of a state or region.
- **Shannon entropy** concerns uncertainty or diversity within an ensemble.
- **Construct distance** concerns deviation from the complete intended solution.
- **Operational acceptance** concerns the probability of satisfying declared finite experimental criteria.
- **Knowledge observables** are measurable projections of artifact properties onto the construct's cardinal dimensions.
- **Knowledge coordinates** are latent, construct-anchored field strengths, identified from prompt variation rather than observed.

These quantities may be related through explicit statistical models, but none is interchangeable with the others by definition.

The central theoretical proposition is therefore not that knowledge and loss share universal units, but that **externally supplied knowledge may induce structured changes in artifact probabilities whose alignment with construct fidelity can be characterized, constrained, and experimentally investigated**.

## 7. Epistemics and measurement

The preceding sections define ideal quantities: knowledge coordinates $\boldsymbol\lambda^*$, the construct distance $D_C$, the ideal acceptance set $\Omega_C$, and the generating distributions $Q_{\boldsymbol\lambda}$. None of these is directly given to the investigator. This section makes explicit how they are reached, and where the gaps lie. It is the bridge between the theory and its empirical interpretation.

### 7.1 Two veils

Two distinct epistemic gaps separate the investigator from the latent structure of the construct–model system.

1. **The design veil** separates what the prompt designer can access (the wording of a prompt, its intended knowledge content, and prior experience) from the true knowledge coordinates $\boldsymbol\lambda^*(p;C)$ that the prompt realizes for a given construct and frozen model. In an imperfect language the designer cannot set coordinates directly; the designer writes text and holds beliefs about where that text lands in $\Lambda_C$.

2. **The measurement veil** separates ideal quantities from their operational counterparts:

| Ideal | Operational |
|---|---|
| ideal acceptance set $\Omega_C$ | operational acceptance set $\Omega_T$ |
| construct distance $D_C$ | finite-probe fidelity scores $f_T$ |
| generating distribution $Q_p^V$ | empirical estimate $\widehat Q_p^V$ |
| artifact-level observables $K_i$ on $\mathcal X$ | observables computed from the observation $V$ |

The design veil concerns the *intervention*; the measurement veil concerns the *response*. They are independent: a perfectly measured response does not remove uncertainty about which coordinates produced it, beyond what identification (Section 7.3) recovers.

### 7.2 The belief operator

Let $\mathcal G$ be a set of design labels, such as the cells of a factorial grid, each realized by one concrete prompt $p_u$, $u\in\mathcal G$. Let $\mathcal I$ denote the designer's information state.

The **belief operator** assigns to the design a joint probability measure over the true coordinates of its cells:

$$
\boxed{
\mathfrak B:\mathcal I\mapsto\beta,
\qquad
\beta(\cdot)
=
\Pr\!\big((\boldsymbol\lambda^*_u)_{u\in\mathcal G}\in\cdot\;\big|\;\mathcal I\big),
}
$$

with $\boldsymbol\lambda^*_u=\boldsymbol\lambda^*(p_u;C)$. Its marginal $\beta_u$ is the designer's belief about a single cell, summarized when convenient by a believed center $\widehat{\boldsymbol\lambda}_u$ and an uncertainty $\Sigma_u$. Beliefs about steps between cells, $\boldsymbol\delta^*_{u\to u'}=\boldsymbol\lambda^*_{u'}-\boldsymbol\lambda^*_u$, are pushforwards of the joint measure. Off-axis leakage appears as nonzero off-axis components of the believed step and as correlations in its uncertainty.

The reading is **epistemic**: each fixed prompt has a single true coordinate vector, and $\beta$ expresses uncertainty about it. The operator is therefore a prior, not a description of variation across phrasings. A design in which each label is realized by a random draw of phrasings would require a separate, aleatoric object (a mixture $\int Q_{\boldsymbol\lambda}\,d\mu(\boldsymbol\lambda)$), which is not developed here.

The belief operator is *imperfect* by construction: it specifies a set of imperfect coordinates that can reasonably be expected to align with the true coordinates more than they misalign. We distinguish two strengths of this expectation for an intended step along cardinal dimension $i$, from $u$ to $u'$.

**Sign alignment.** The step moves the true coordinate in the intended direction more probably than not:

$$
\boxed{
\Pr_\beta\!\big(\delta^*_{i,\,u\to u'}>0\big)>\tfrac12 .
}
$$

**Fisher alignment.** The true step and the intended axis form an acute angle in the Fisher metric of the response,

$$
\boxed{
\big\langle \mathbf e_i,\boldsymbol\delta^*_{u\to u'}\big\rangle_{\bar F}
=
\mathbf e_i^{\top}\bar F\,\boldsymbol\delta^*_{u\to u'}
>0,
}
$$

where $\bar F$ is the path-averaged Fisher matrix of Section 8.3, and the belief version requires this with $\beta$-probability greater than $\tfrac12$. Section 8.3 shows that Fisher alignment, not sign alignment, governs whether the step is visible as an increase in $\langle K_i\rangle$.

Writing a step as $\boldsymbol\delta=s\,\mathbf e_i+\boldsymbol\ell$, with intended magnitude $s$ and leakage $\boldsymbol\ell$ orthogonal to $\mathbf e_i$, Fisher alignment reads

$$
s\,\bar F_{ii}+\mathbf e_i^{\top}\bar F\boldsymbol\ell>0 .
$$

Leakage can therefore defeat a correctly signed step when it loads on dimensions that covary negatively with $K_i$.

These conditions are stated as properties of the designer's beliefs. They become properties of the design itself under **calibration**: across designs, events to which $\beta$ assigns probability $q$ occur with frequency $q$. Calibration is an assumption about the designer, and can be checked once coordinates are identified (Section 7.3).

### 7.3 Identification: from prior to posterior

The cardinal observables are measurable; the knowledge coordinates are not. Under the exponential-family hypothesis of Section 5.1 and coordinate sufficiency (Section 4.1), with reference prompt $p_0$ and $Q_0=Q_{m,e}(\cdot\mid p_0)$,

$$
\boxed{
\ln\frac{Q_{m,e}(x\mid p)}{Q_{m,e}(x\mid p_0)}
=
\boldsymbol\lambda^*(p;C)\cdot\mathbf K_C(x)
-
\psi\big(\boldsymbol\lambda^*(p;C)\big).
}
$$

The coordinates are the coefficients of $\mathbf K_C$ in the log probability ratio, and $\psi$ is its intercept. They are identified provided the cardinal observables are nondegenerate ($\operatorname{Cov}_{Q_0}(\mathbf K_C)$ positive definite) and their scales are fixed by the conventions of Section 5.1. Without the exponential-family hypothesis, the coordinates are identified only relative to whatever response model is assumed.

Identification makes the design veil crossable in principle. Observed artifacts update the belief operator to a posterior, $\beta(\cdot\mid\text{data})\propto\beta(\cdot)\,\prod_k Q_{\boldsymbol\lambda}(x^{(k)})$, which concentrates on $\boldsymbol\lambda^*$ as samples accumulate. The distance the veil concealed can then be measured per cell, for example as

$$
d_u
=
\big(\boldsymbol\lambda^*_u-\widehat{\boldsymbol\lambda}_u\big)^{\top}
\Sigma_u^{-1}
\big(\boldsymbol\lambda^*_u-\widehat{\boldsymbol\lambda}_u\big).
$$

Under a calibrated Gaussian belief, $d_u$ follows a $\chi^2_d$ distribution, which gives a direct test of the designer's calibration.

### 7.4 Measurement levels and their conditions

**Measurability of observables.** An artifact-level observable can be measured only through the observation variable. Operationally, $K_i$ must factor through it, $K_i=k_i\circ V$ for some $k_i:\mathcal V\rightarrow\mathbb R$. Properties of artifacts that the observation does not retain are outside the measurement veil.

**Ideal versus operational acceptance.** $\Omega_T$ approximates $\Omega_C$, and fidelity scores $f_T$ approximate $-D_C$. Their agreement, including agreement in ordering, cannot be assumed (Sections 2 and 5.3). Results stated for $\langle K_i\rangle$ or $f_T$ do not transfer to $D_C$ without such agreement.

**Coarse-graining.** The exponential-family form holds at the artifact level. A coarse level (probe signatures, behavioral macrostates, operational regions) retains the fixed-feature form only when the observables are constant within each coarse class (Section 5.1). Region-level probabilities nonetheless remain exactly computable from the artifact-level model through each region's own log-partition function (Section 8.4), so coarse-level predictions do not require the stronger condition.

**Sampling.** Estimated probabilities carry sampling uncertainty. For a state or region with probability $q$ estimated from $n$ independent samples, the delta method gives

$$
\operatorname{SE}\big(\widehat{\mathcal E}\big)
\approx
\sqrt{\frac{1-q}{nq}},
$$

so that, for example, a state observed ten times in $n=2000$ samples has an effective-potential uncertainty of about $0.3$ nats. Sampling zeros must be distinguished from structural zeros (Section 3) and treated with a declared smoothing or partial-identification procedure.

## 8. The grid model: analytic results

This section derives the response of a factorial grid of knowledge interventions under the exponential-family hypothesis (Section 5.1), coordinate sufficiency (Section 4.1), and the epistemic belief operator (Section 7.2). Results labeled *exact* hold at the artifact level without approximation; the others are expansions to the stated order.

### 8.1 Setup

Let the grid be $\mathcal G=\{0,\ldots,L\}^d$, one cell per combination of ordered design levels along the $d$ cardinal dimensions, with true coordinates $\boldsymbol\lambda^*_u$ and reference cell $\boldsymbol\lambda^*_{\mathbf 0}=\mathbf 0$. Write

$$
\mathbf m(\boldsymbol\lambda)=\langle\mathbf K_C\rangle_{\boldsymbol\lambda}=\nabla\psi,
\qquad
F(\boldsymbol\lambda)=\operatorname{Cov}_{\boldsymbol\lambda}(\mathbf K_C)=\nabla^2\psi,
\qquad
\kappa_{kij}(\boldsymbol\lambda)=\partial_k\partial_i\partial_j\psi,
$$

the mean, Fisher matrix, and third joint cumulant of the cardinal observables. For a general observable $h:\mathcal X\rightarrow\mathbb R$, write $\mathbf c_h(\boldsymbol\lambda)=\operatorname{Cov}_{\boldsymbol\lambda}(h,\mathbf K_C)$.

For the **3×3 grid** ($d=2$, $L=2$, dimensions $O$ and $G$): there are nine cells, eight unknown coordinate vectors (sixteen unknown numbers), twelve adjacent steps (six along each axis), and four $2\times2$ blocks.

For a block with lower corner $u$, define its edge steps and its **coordinate non-additivity**

$$
\mathbf a_u=\boldsymbol\lambda^*_{u+\mathbf e_O}-\boldsymbol\lambda^*_u,
\qquad
\mathbf b_u=\boldsymbol\lambda^*_{u+\mathbf e_G}-\boldsymbol\lambda^*_u,
$$

$$
\mathbf c_u=
\boldsymbol\lambda^*_{u+\mathbf e_O+\mathbf e_G}
-\boldsymbol\lambda^*_{u+\mathbf e_O}
-\boldsymbol\lambda^*_{u+\mathbf e_G}
+\boldsymbol\lambda^*_u .
$$

$\mathbf c_u=\mathbf 0$ when supplying both knowledge increments together lands where the two separate increments would sum. In an imperfect language $\mathbf c_u$ need not vanish: combined wording can interact.

### 8.2 Identification of the grid (exact)

By Section 7.3, each cell's coordinates are the $\mathbf K_C$-coefficients of its log probability ratio against the reference cell. All eight non-reference coordinate vectors of the 3×3 grid, and therefore every step $\mathbf a_u$, $\mathbf b_u$ and non-additivity $\mathbf c_u$, are identified, given nondegenerate and measurable cardinal observables.

### 8.3 Step response and grid ordering

**Step response (exact).** For any step $\boldsymbol\delta$ from $\boldsymbol\lambda$ and any observable $h$,

$$
\boxed{
\mathbb E_{\boldsymbol\lambda+\boldsymbol\delta}[h]-\mathbb E_{\boldsymbol\lambda}[h]
=
\bar{\mathbf c}_h\cdot\boldsymbol\delta,
\qquad
\bar{\mathbf c}_h=\int_0^1\mathbf c_h(\boldsymbol\lambda+t\boldsymbol\delta)\,dt .
}
$$

This follows from the score-function identity of Section 5 integrated along the segment. For the cardinal observables themselves, $\bar{\mathbf c}_{K}=\bar F=\int_0^1F(\boldsymbol\lambda+t\boldsymbol\delta)\,dt$, which is symmetric and positive semidefinite, so

$$
\mathbf m(\boldsymbol\lambda+\boldsymbol\delta)-\mathbf m(\boldsymbol\lambda)=\bar F\boldsymbol\delta .
$$

**Grid ordering.** A step is visible as an increase in $\langle K_i\rangle$ if and only if

$$
\boxed{
\mathbf e_i^{\top}\bar F\boldsymbol\delta>0,
}
$$

that is, if and only if the step is Fisher-aligned with axis $i$ (Section 7.2). A pure-axis step $\boldsymbol\delta=s\,\mathbf e_i$ with $s>0$ gives $s\bar F_{ii}\geq0$, recovering the weak form of construct-directed monotonicity. With leakage, the weak form can hold along every axis and still be invisible in the grid.

**Construct distance.** Taking $h=D_C$, the grid shows a decrease in expected construct distance along a step if and only if $\bar{\mathbf c}_{D_C}\cdot\boldsymbol\delta<0$. This is the finite-step counterpart of the strong form.

**Belief prediction.** Treating $\bar F$ as known and the believed step as Gaussian, $\boldsymbol\delta^*\sim\mathcal N(\widehat{\boldsymbol\delta},S)$ under $\beta$, the predicted probability that the grid displays the intended ordering is

$$
\boxed{
\Pr_\beta\big(\mathbf e_i^{\top}\bar F\boldsymbol\delta^*>0\big)
=
\Phi\!\left(
\frac{\mathbf e_i^{\top}\bar F\widehat{\boldsymbol\delta}}
{\sqrt{\mathbf e_i^{\top}\bar F S\bar F\mathbf e_i}}
\right),
}
$$

with $\Phi$ the standard normal distribution function. For the 3×3 grid this yields twelve predicted ordering probabilities, one per adjacent step.

### 8.4 Interactions

**State level (exact).** For a block with corners $\boldsymbol\lambda$, $\boldsymbol\lambda+\mathbf a$, $\boldsymbol\lambda+\mathbf b$, $\boldsymbol\lambda+\mathbf a+\mathbf b+\mathbf c$, the interaction contrast of Section 9.6 applied to the artifact-level effective potential is

$$
\boxed{
\Delta_{OG}\mathcal E(x)
=
-\mathbf c\cdot\mathbf K_C(x)
+\Delta_{OG}\psi ,
}
$$

because the reference terms $-\ln Q_0(x)$ cancel and the linear terms cancel except for $\mathbf c$. Two consequences follow.

- If coordinates combine additively ($\mathbf c=\mathbf 0$), the interaction is the **same constant for every state**, equal to $\Delta_{OG}\psi\approx\mathbf a^{\top}F\mathbf b$ to second order. It reflects only renormalization.
- All state-dependence of the interaction is due to non-additivity, and measures it directly:

$$
\Delta_{OG}\mathcal E(x)-\Delta_{OG}\mathcal E(x')
=
-\mathbf c\cdot\big[\mathbf K_C(x)-\mathbf K_C(x')\big].
$$

**Region level (exact).** For a region $\Gamma$, define its log-partition function $\psi_\Gamma(\boldsymbol\lambda)=\ln\sum_{x\in\Gamma}Q_0(x)e^{\boldsymbol\lambda\cdot\mathbf K_C(x)}$, so that $\mathcal E_{\boldsymbol\lambda}(\Gamma)=\psi(\boldsymbol\lambda)-\psi_\Gamma(\boldsymbol\lambda)$. Then

$$
\boxed{
\Delta_{OG}\mathcal E(\Gamma)
=
\Delta_{OG}\psi-\Delta_{OG}\psi_\Gamma ,
}
$$

and to second order, with $\mathbf m_\Gamma=\mathbb E_{\boldsymbol\lambda}[\mathbf K_C\mid\Gamma]$ and $F_\Gamma=\operatorname{Cov}_{\boldsymbol\lambda}(\mathbf K_C\mid\Gamma)$,

$$
\Delta_{OG}\mathcal E(\Gamma)
\approx
-\mathbf c\cdot(\mathbf m_\Gamma-\mathbf m)
+\mathbf a^{\top}(F-F_\Gamma)\mathbf b .
$$

A region's interaction thus reflects how its conditional mean and conditional covariance of the cardinal observables differ from those of the whole ensemble. A single state has $\mathbf m_\Gamma=\mathbf K_C(x)$ and $F_\Gamma=0$, recovering the state-level result. This applies to the operational regions $\mathsf A$, $\mathsf D$, $\mathsf E$, $\mathsf N$ without requiring the observables to be constant within them.

**Observable level (second order).** For any observable $h$,

$$
\boxed{
\Delta_{OG}\,\mathbb E[h]
\approx
\mathbf c_h\cdot\mathbf c
+\kappa_h[\mathbf a,\mathbf b],
}
$$

where $\kappa_h[\mathbf a,\mathbf b]=\sum_{ij}\kappa(h,K_i,K_j)\,a_ib_j$ uses the joint third cumulant of $h$ with two cardinal observables. For $h=K_k$ this reads $\Delta_{OG}\langle K_k\rangle\approx(F\mathbf c)_k+\sum_{ij}\kappa_{kij}a_ib_j$. An interaction in mean fidelity therefore has two sources: **non-additive realization of coordinates** ($\mathbf c$), from the design side of the veil, and **intrinsic curvature** of the ensemble ($\kappa$), from the model side.

**Explicit coupling.** The coupling hypothesis of Section 5.1 adds a term proportional to $K_{OG}(x)$ to the state-level interaction. It is distinguishable from coordinate non-additivity exactly when $K_{OG}$ lies outside the span of the cardinal observables: state-dependence of $\Delta_{OG}\mathcal E$ within the span of $\mathbf K_C$ is attributed to $\mathbf c$, and dependence outside it to coupling.

**Belief prediction.** Under a Gaussian belief $\mathbf c\sim\mathcal N(\widehat{\mathbf c},S_c)$, the predicted state-dependence of the interaction between any two states is distributed as $\mathcal N\big(-\widehat{\mathbf c}\cdot\Delta\mathbf K,\;\Delta\mathbf K^{\top}S_c\,\Delta\mathbf K\big)$, with $\Delta\mathbf K=\mathbf K_C(x)-\mathbf K_C(x')$.

### 8.5 Summary for the 3×3 grid

Under the stated hypotheses, the 3×3 grid is analytically determined by:

1. eight identified coordinate vectors, from which all steps and four non-additivities follow (Section 8.2);
2. twelve step responses, each the product of a path-averaged covariance with a step, whose signs are fixed by Fisher alignment (Section 8.3);
3. four block interactions, each decomposing exactly into a non-additivity term and a renormalization term at the state and region levels, and approximately into non-additivity and curvature at the observable level (Section 8.4).

The belief operator supplies prior predictions for each of these quantities; identification supplies their true values; and the comparison measures the design veil. What the grid cannot determine without further assumptions is the reference distribution $Q_0$ beyond what is projected onto $\mathbf K_C$, and any structure of the model's response outside the exponential-family hypothesis.

## 9. Discrete knowledge interventions and measurable responses in the 3×3 system

### 9.1 Experimental system

The Terrarium pilot attempts to implement a discrete approximation to the knowledge-intervention framework developed in Sections 4–6. Its epistemic status and the analytic grid results it can be compared against are given in Sections 7–8.

Two externally controlled knowledge dimensions are varied:

- **Ontological knowledge ($O$):** Information specifying the entities, types, relationships, and conceptual structure of the intended construct.
- **Objective knowledge ($G$):** Information specifying the desired behavior, constraints, and conditions of successful implementation.

We note the prompts are varied by qualitative assessment; there is not a strong, quantitative means by which to parameterize natural language prompts in terms of the idealized knowledge dimensions.

Each dimension has three ordered intervention levels, indexed by

$$
o,g\in\{0,1,2\}.
$$

The experimental design therefore consists of nine concrete prompts:

$$
\mathcal P=\{p_{og}:o,g\in\{0,1,2\}\}.
$$

These levels represent ordered experimental conditions, not calibrated or uniformly spaced quantities of knowledge. In particular, they are not assumed to be the natural parameters of the exponential-family hypothesis.

For each prompt condition, generate $n=2000$ independent artifacts under a fixed model, decoding configuration, environment, and intended construct:

$$
X_{og}^{(k)}
\overset{\mathrm{iid}}{\sim}
Q_{og}(x)
=
Q_{m,e}(x\mid p_{og}),
\qquad
k=1,\ldots,n.
$$

Here independence and distributional stability are experimental assumptions requiring controlled generation conditions.

The experiment therefore produces nine sampled artifact ensembles, each corresponding to a specific externally supplied knowledge condition.

### 9.2 Observation and operational-region probabilities

Each generated artifact is evaluated using the frozen probe apparatus and complete observation variable defined in Section 2:

$$
V_{og}^{(k)}=V(X_{og}^{(k)}).
$$

A deterministic classifier assigns each observation to one of four mutually exclusive and exhaustive operational regions:

$$
R=r(V)\in\{\mathsf A,\mathsf D,\mathsf E,\mathsf N\},
$$

where:

- $\mathsf A$: All required probes pass.
- $\mathsf D$: The artifact is evaluable but exhibits behavioral deviations.
- $\mathsf E$: Compilation, import, execution, or other hard obstruction prevents normal evaluation.
- $\mathsf N$: Generation or extraction failure not assigned to $\mathsf E$.

The operational-region probability under condition $(o,g)$ is

$$
\pi_r(o,g)
=
\Pr(R=r\mid p_{og}).
$$

Its empirical estimator is

$$
\boxed{
\widehat{\pi}_r(o,g)
=
\frac{n_{r,og}}{n},
}
$$

where $n_{r,og}$ is the number of observations assigned to region $r$.

By construction,

$$
\sum_r\widehat{\pi}_r(o,g)=1.
$$

Operational acceptance probability is

$$
P_{\mathsf A}(o,g)=\pi_{\mathsf A}(o,g).
$$

For two conditions, probability-mass conservation requires

$$
\sum_r
\left[
\pi_r(o',g')-\pi_r(o,g)
\right]
=0.
$$

These quantities measure how knowledge interventions redistribute probability among broad operational outcomes.

### 9.3 Behavioral diversity and information-theoretic observables

The complete observation distribution under condition $(o,g)$ is

$$
Q_{og}^V(v)
=
\Pr(V(X)=v\mid p_{og}).
$$

Its Shannon entropy is

$$
H_{og}(V)
=
-\sum_v Q_{og}^V(v)\ln Q_{og}^V(v).
$$

Because the operational region $R$ is a deterministic function of $V$, the exact decomposition is

$$
\boxed{
H_{og}(V)
=
H_{og}(R)
+
\sum_r\pi_r(o,g)H_{og}(V\mid R=r).
}
$$

The between-region entropy is

$$
H_{og}(R)
=
-\sum_r\pi_r(o,g)\ln\pi_r(o,g).
$$

This separates two forms of uncertainty:

1. **Operational uncertainty:** How probability is distributed among acceptance, deviation, obstruction, and generation failure.
2. **Within-region diversity:** How heterogeneous the observed outcomes are within each operational category.

Behavioral diversity may also be measured after applying the declared coarse-graining

$$
\mathcal X
\xrightarrow{A_T}
\mathcal Y_T
\xrightarrow{B}
\mathcal B.
$$

The resulting macrostate probabilities are

$$
Q_{og}^{B}(b)
=
\Pr(B(A_T(X))=b\mid p_{og}).
$$

Their entropy,

$$
H_{og}(B)
=
-\sum_b Q_{og}^{B}(b)\ln Q_{og}^{B}(b),
$$

measures diversity under the selected behavioral equivalence relation.

Entropy estimates depend on the observation resolution and may exhibit substantial finite-sample bias when many rare signatures occur. Operational-region entropy is therefore the primary low-dimensional estimator; finer behavioral entropy estimates require adequate support and explicit bias treatment.

### 9.4 Operational proxies for construct fidelity

The ideal construct distance $D_C(x)$ introduced in Section 5.3 is not assumed to be directly observable.

Instead, the pilot measures fixed operational proxies for construct fidelity.

For a declared fidelity score

$$
f_T:\mathcal V\rightarrow\mathbb R,
$$

define its ensemble expectation

$$
\mu_f(o,g)
=
\mathbb E_{Q_{og}^V}[f_T(V)].
$$

The empirical estimator is

$$
\boxed{
\widehat{\mu}_f(o,g)
=
\frac{1}{n}
\sum_{k=1}^{n}f_T(V_{og}^{(k)}).
}
$$

Possible observables include:

- Binary operational acceptance.
- Fraction of applicable probes passed.
- Boundary-condition fidelity.
- Type and interface conformance.
- Other predefined artifact-level knowledge observables.

Scores must have fixed definitions across prompt conditions. Their treatment of compilation failures, execution exceptions, and unevaluable artifacts must be declared explicitly.

The corresponding finite differences are

$$
\Delta_O\mu_f(o,g)
=
\mu_f(o+1,g)-\mu_f(o,g),
$$

$$
\Delta_G\mu_f(o,g)
=
\mu_f(o,g+1)-\mu_f(o,g).
$$

These measure changes in expected operational fidelity associated with increasing one knowledge coordinate while holding the other experimental coordinate fixed.

They are discrete responses, not derivatives with respect to calibrated knowledge quantities.

In particular, positive operational-fidelity responses may be consistent with construct-directed monotonicity, but do not establish monotonic improvement in the unobserved ideal construct distance.

### 9.5 Effective-potential differences

For any observed state $v$ with positive probability under a prompt condition, define

$$
\mathcal E_{og}(v)
=
-\ln Q_{og}^V(v).
$$

For an operational region $r$, the corresponding effective potential is

$$
\boxed{
\mathcal E_{og}(r)
=
-\ln\pi_r(o,g).
}
$$

The relative effective-potential difference between two prompt conditions is

$$
\Delta\mathcal E_{(o,g)\rightarrow(o',g')}(r)
=
-\ln
\frac{\pi_r(o',g')}{\pi_r(o,g)}.
$$

A negative value indicates that the region becomes more probable under the second prompt condition.

These quantities describe the redistribution of probability mass across the operational landscape.

Region-level potentials are generally more stable to estimate than fine-grained state potentials because they aggregate probability across multiple microscopic outcomes.

Finite-sample estimates require declared uncertainty treatment. Zero observed counts must not automatically be interpreted as structural zeros or infinite underlying effective potentials.

### 9.6 Discrete knowledge-intervention interactions

The 3×3 design contains four neighboring $2\times2$ factorial blocks.

For any scalar response $h(o,g)$, define the discrete interaction contrast

$$
\boxed{
\Delta_{OG}h(o,g)
=
h(o+1,g+1)
-h(o+1,g)
-h(o,g+1)
+h(o,g),
}
$$

for $o,g\in\{0,1\}$.

This measures departure from additivity on the scale of the selected observable.

For operational acceptance,

$$
\Delta_{OG}P_{\mathsf A}(o,g)
$$

measures whether the combined change in ontological and objective guidance differs from the sum of their separate effects on success probability.

For expected fidelity,

$$
\Delta_{OG}\mu_f(o,g)
$$

measures nonadditivity in the response of the selected artifact property.

For effective potential,

$$
\boxed{
\Delta_{OG}\mathcal E(v)
=
\mathcal E_{o+1,g+1}(v)
-\mathcal E_{o+1,g}(v)
-\mathcal E_{o,g+1}(v)
+\mathcal E_{o,g}(v).
}
$$

This is a finite difference of negative log probabilities, not a thermodynamic interaction energy or continuous mixed derivative.

For a common state with positive probabilities in all four cells, it can equivalently be written

$$
\Delta_{OG}\mathcal E(v)
=
-\ln
\frac{
Q_{o+1,g+1}^V(v)Q_{o,g}^V(v)
}{
Q_{o+1,g}^V(v)Q_{o,g+1}^V(v)
}.
$$

A nonzero value indicates nonadditivity in the state's log-probability response across the selected factorial block.

Interaction contrasts depend on the chosen response scale. Nonadditivity in success probability, mean fidelity, and effective potential are distinct observations and need not agree.

Moreover, observed factorial interactions do not uniquely identify an explicit coupling feature $K_{OG}$ in the exponential-family hypothesis. They may arise from nonlinear response, covariance-mediated effects, or the relationship between discrete prompt levels and hypothetical natural parameters.

### 9.7 Relationship to the continuous response theory

The continuous framework developed in Sections 5–6 defines conjugate responses through derivatives with respect to knowledge coordinates.

The pilot instead measures finite differences between concrete prompt conditions.

For example,

$$
\Delta_O\mu_f(o,g)
$$

is an experimentally estimable response contrast, whereas

$$
\frac{\partial}{\partial\lambda_O}
\mathbb E_{Q_{\boldsymbol\lambda}}[f_T(V)]
$$

belongs to a hypothetical continuous parameterization.

The former does not estimate the latter without additional assumptions about the mapping between discrete prompt conditions and continuous knowledge coordinates.

Likewise, the 3×3 experiment does not directly identify the conjugate observables, natural parameters, or integrability relations of the exponential-family model.

It can nevertheless examine whether the observed response patterns are compatible with candidate structural hypotheses.

### 9.8 Experimental scope and inference

The pilot consists of nine concrete prompt conditions with $n=2000$ realizations per condition, for a nominal total of

$$
N=9(2000)=18{,}000
$$

generated outcomes.

These realizations support estimation of the conditional distributions associated with the nine specified prompt texts.

They do not constitute independent replications of the underlying semantic intervention categories. Differences in lexical wording, prompt length, examples, and implementation guidance may contribute to the measured response.

The primary analysis therefore proceeds from coarse to fine resolution:

1. Estimate operational-region probabilities and their sampling uncertainty.
2. Quantify between-region entropy and probability redistribution.
3. Estimate predefined operational-fidelity observables and their finite responses.
4. Calculate effective-potential differences and factorial interaction contrasts.
5. Examine within-region behavioral diversity where sample support is sufficient.
6. Assess robustness to observation resolution, behavioral quotient choice, and zero-count treatment.

Subsequent experiments using prompt paraphrases, alternative constructs, and additional models would be required to investigate generalization beyond the nine specified conditions.

The pilot can identify **structured probability redistribution, operational-fidelity responses, and discrete interactions associated with controlled knowledge interventions**.

It cannot establish a unique microscopic probability landscape, recover latent model knowledge coordinates, or demonstrate construct-directed monotonicity in the ideal sense.

Its purpose is to determine whether the proposed information-theoretic description yields measurable structure beyond conventional success and failure summaries.


