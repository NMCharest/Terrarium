# Terrarium v4 discrete landscape extension

## Install
Copy these three files into `harness/`:

- `analyze_v4.py` -> `analyze.py` (replace only analysis)
- `visualization_v4.py` -> `visualization.py` (replace only visualization)
- `landscape.py` -> `landscape.py` (new)

Keep `common.py`, generation, evaluation, diagnostics, prompts, and probe code unchanged.

## Run (PowerShell)
```powershell
& "$exp/env/enve/Scripts/python.exe" "$exp/harness/analyze.py" --evaluations "$exp/results/evaluations/evaluation_v1.jsonl" --diagnostics "$exp/results/diagnostics/execution_details.jsonl" --design "$exp/prompts/design.json" --out "$exp/results/analyses_v4"
& "$exp/env/enve/Scripts/python.exe" "$exp/harness/visualization.py" --analysis "$exp/results/analyses_v4" --out "$exp/results/visualizations_v4"
```
Omit `--diagnostics` if unavailable. Omit `--design` only when the default P1..P9 layout is *actually* correct. For any rectangular two-factor layout, provide a complete design JSON with factors, cells, and declared ordering; `analyze.py` already supports `--ontology-levels` and `--objective-levels` for numeric row-major defaults. Factors need not be named ontology/objective.

## Added analysis CSVs
- `operational_landscape.csv`: four exclusive regions, Wilson intervals, -ln(p) (nats).
- `state_landscape.csv`: complete probe-signature/unsigned observational states.
- `entropy_decomposition.csv`: exact between/within-region Shannon decomposition.
- `landscape_perturbations.csv`: adjacent finite log-ratio and probability contrasts.
- `state_interactions.csv`: adjacent 2x2 mixed finite contrasts.
- `distributional_distances.csv`: pairwise Jensen-Shannon divergence (bits) and total variation at region and state resolutions.
- `region_redistribution.csv`: signed adjacent changes in exclusive region masses.
- `goal_response.csv`: changes in binary failure loss (all realizations) and probe failure fraction (signed subset).

## Added figures
11. Operational effective potentials
12. Discrete operational-region profiles
13. Adjacent log-probability perturbations
14. Adjacent-block state interactions
15. Pairwise Jensen-Shannon distance matrix
16. Probability-mass redistribution
17. Between/within entropy decomposition
18. Distributional displacement versus operational acceptance

## Important scientific limits
- The state quotient is a **measured observational state**, not unique raw source code. No microscopic source-code probability is claimed.
- Four mutually exclusive regions are A (all probes pass), D (evaluable deviation), E (execution obstruction), G (generation/extraction or unsigned unobservable failure). The precedence rule is in `landscape.classify`. Check actual status vocabulary against frozen evaluations before interpreting region G or E. Unknown unsigned failures are assigned to G with their status preserved, not invented as wrong outputs.
- The implementation rejects contradictions between recorded success and derived region. If your frozen schema uses a different success convention, adapt the **analysis-only** classifier after reviewing records; do not modify evaluator output.
- Zero observed counts produce blank log potentials/contrasts, not infinity or hidden pseudocounts. Raw probability differences remain available.
- Probe-fraction goal loss is conditional on signed observations. It is not an unconditional expected loss; missing probes are not imputed.
- Plug-in entropy and JSD are finite-sample estimates. Rare state-level interactions may be unstable; no bootstrap or confidence intervals for these contrasts are claimed. Wilson intervals are per-region marginal intervals, not simultaneous intervals.
- Adjacent contrasts use the declared order of factor levels, **not numeric spacing**. They are categorical finite differences, not derivatives.
- No Boltzmann fit, Fisher information, thermodynamic temperature, continuous surface, or physical kinetic model.
- v3 summary metrics and figure names 01-10 are retained. New outputs are additional; source evaluations remain read-only.

## Validation performed
`test_landscape.py` exercises synthetic 2x2, 3x3, and 2x4 designs and checks probability normalization, entropy identity, redistribution conservation, and block counts. All eight new figures were rendered on synthetic 3x3 data. **The actual frozen n=2000 evaluation JSONL was not provided, so end-to-end compatibility with its status values remains unverified.**
