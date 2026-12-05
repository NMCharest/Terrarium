# EXPERIMENTAL_ENVIRONMENT_DESIGN-8: Environment Design and First-Generation Build Guide

**Status:** Draft for final investigator review; build guide for the first generation (Gen-1) of the pilot apparatus
**Sequence:** Synthesizes the accepted architecture (ARCHITECTURE-2, RESOLUTIONS-3), the revised construct and requirements (NEXT_DRAFT-5, REQUIREMENTS-6), and the local-model provisioning decision (LOCAL_MODEL_PROVISIONING-7).
**Authority:** This document governs environment construction and the Gen-1 build sequence. Scientific definitions remain governed by the frozen protocol; provisional values from PROVISIONING-7 §2 remain provisional until the smoke-test review.
**Scope rule:** One machine, one local model, one pilot dataset. Not a model-serving platform, not a production system.

---

## 1. Design Summary

The provisioning decision (local open-weight generator) creates the one genuinely new environment problem of Gen-1: **the generation stack is heavy and hardware-dependent, while the evaluation stack must stay minimal and frozen.** The design therefore mandates two isolated Python environments with a strict dependency firewall between them, connected only by the immutable artifact boundary already required by Architecture B.

```text
ENV-G (generation)                      ENV-E (evaluation + analysis)
  inference runtime, GPU libs,            pinned minimal interpreter,
  model weights, tokenizer                pytest + stdlib only
        |                                        ^
        v                                        |
  harness/generate.py  ──writes──>  results/generations/  ──reads──  harness/evaluate.py
                                    (immutable artifacts)            harness/analyze.py
```

Rules:

1. **ENV-E SHALL NOT inherit any model-runtime dependency** (PROVISIONING-7 §3). No torch, no llama-cpp bindings, no HF libraries in the evaluation lockfile.
2. **Model inference SHALL NOT run inside, or be importable from, the evaluation path** (PROVISIONING-7 §9). `evaluate.py` and `analyze.py` run entirely in ENV-E against archived artifacts.
3. The two environments communicate only through files under `results/` — never through shared in-process state.

**Scope of the firewall:** environment separation prevents *accidental dependency inheritance* — nothing more. It does not confine generated code, which runs with its process account's permissions and can in principle read the filesystem, including ENV-G and its installed packages. That residual exposure is accepted under the lightweight-isolation decision (RESOLUTIONS-3 §6) **provided the execution account remains appropriately restricted**; the firewall is a reproducibility control, not a security boundary.

---

## 2. Host and Environment Specification

### 2.1 Host

- One workstation/laptop (Windows host acceptable; the runtime decision in §4 determines whether WSL2 is needed — record the choice either way).
- Collection SHOULD run under a low-privilege account with no credentials or sensitive data in reach. Generated code executes with the permissions of its process (RESOLUTIONS-3 §6); keep this machine boring.
- Record in the Gen-1 report: CPU, RAM, GPU/VRAM (if any), OS version, and free disk (model weights are 4-8 GB quantized).

### 2.2 ENV-G — generation environment

- Dedicated virtual environment (or conda env) containing only: the selected inference runtime (§4), its hard dependencies, and the thin generator module's needs.
- Lockfile: `env/generation.lock`. Its hash is a **`generation_config_id`** component.
- Model weights stored under a project-local `models/` directory (not a global cache), so file digests are stable and auditable:

```text
models/
  <repo-id>/<revision>/
    *.gguf | *.safetensors
    tokenizer files, config, chat template
    DIGESTS.sha256          # recorded file hashes
```

### 2.3 ENV-E — evaluation and analysis environment

- Dedicated virtual environment: pinned CPython (3.11+, exact version per UI-8 of REQUIREMENTS-6), pytest, and nothing else beyond what `evaluate.py`/`analyze.py` strictly need.
- Lockfile: `env/evaluation.lock`. Its hash is an **`apparatus_id`** component.
- Candidate code sees the standard library only; any other import is a `realization_execution_failure` (REQUIREMENTS-6 IR-7).

### 2.4 Project layout (extends REQUIREMENTS-6 §2)

```text
experiment/
  config/
    experiment.json            # includes generator block (§5.2)
    prompts/p1.txt p2.txt p3.txt
    chat_template.txt          # frozen model-facing template (§5.3)
  construct/
    SPECIFICATION.md  reference.py  defective/
  tests/
    test_construct.py
  harness/
    generator.py               # thin local generator (ENV-G only)
    generate.py                # Phase 1 driver (ENV-G)
    evaluate.py                # Phase 2 (ENV-E)
    analyze.py                 # Phase 3 (ENV-E)
    common.py                  # hashing, IDs, JSONL (no runtime deps)
  env/
    generation.lock
    evaluation.lock
  models/                      # frozen weights + DIGESTS.sha256 (git-ignored)
  results/
    generations/collection.json   # sample size, schedule, seeds (§3)
    generations/manifest.jsonl
    generations/artifacts/
    evaluations/evaluation_v1.jsonl
    analyses/
    smoke/                     # feasibility artifacts, excluded from dataset
```

---

## 3. Identity Model Update

Phase-scoped identities carry forward from REQUIREMENTS-6 IR-1, with the generator now expanding `generation_config_id`:

| Identity | Components (Gen-1) |
|---|---|
| `generation_config_id` | prompt files; **model repo ID + immutable revision; model-file/tokenizer digests; runtime name + version/build; quantization format + digest; chat template; sampling parameters (temperature, top-p/top-k, penalties, token budget); seed policy; `generation.lock` hash**; `SPECIFICATION.md` hash |
| `apparatus_id` | probe suite; normalization rules; extraction rule version; timeout; harness version; `evaluation.lock` hash; `SPECIFICATION.md` hash |
| `analysis_version` | analysis script revision + parameters |

**Checkpoint identity rule:** model identity is established by the immutable checkpoint revision **and the recorded file digests** (`DIGESTS.sha256`), never by the repository name alone. A repo name is a mutable pointer; the digests are the identity.

**Collection manifest (separate from identity).** Per-condition sample size `n`, the condition schedule, its master seed, and per-realization seed assignments live in a **collection manifest** (`results/generations/collection.json`), not in `generation_config_id`. These parameters describe *how much and in what order* the fixed stochastic generator was sampled, not the generator itself: extending `n` or drawing additional realizations does not change the generative mechanism and SHALL NOT mint a new `generation_config_id`. This supersedes REQUIREMENTS-6 IR-1 on this point. Every realization still records both its `generation_config_id` and its collection-manifest reference, so sampling provenance remains fully reconstructable.

Consequences unchanged: generator-stack changes (new checkpoint, runtime upgrade, re-quantization, sampling change) → new `generation_config_id` → new dataset. Apparatus corrections → reevaluate archived artifacts. Hardware is **recorded metadata, not identity** — a hardware change does not by itself create a new dataset, but it must be documented because bitwise replay is not guaranteed across devices (PROVISIONING-7 §5).

---

## 4. Runtime Selection (provisional, two candidates only)

Per PROVISIONING-7 §6, evaluate exactly two options during the smoke test and select one:

| | llama.cpp (GGUF) | HF Transformers |
|---|---|---|
| Fit | Quantized 4-bit on constrained VRAM/CPU; simple pinning of one binary/build | Appropriate if GPU + PyTorch stack comfortably hosts the checkpoint |
| Pinning | Runtime build + GGUF file digest | Library versions + safetensors digests + revision pin |
| Risk to check | Chat-template/stop-token fidelity for the chosen checkpoint | Heavier env; more moving dependency parts in `generation.lock` |

Selection criterion (stated in advance, per PROVISIONING-7 §8): the simplest option that loads the approved checkpoint on the actual hardware and completes a generation within the practical time/memory budget. **Not** the option producing a preferred experimental effect. No multi-runtime abstraction layer — wrap only the §5.1 contract.

---

## 5. Generator Subsystem

### 5.1 Contract

One module, `harness/generator.py`, exposing one function (PROVISIONING-7 §4):

```python
def generate(prompt: str, seed: int) -> dict:
    """One single-shot completion; returns text + provenance metadata."""
```

Returned/persisted fields: raw `text`; `model_id`; `model_revision`; `runtime` (+version/build); `quantization`; `seed`; full `sampling` dict; `input_tokens`/`output_tokens`/`duration_seconds` when the runtime exposes them (null otherwise — never fabricated); and the **exact model-facing input** (rendered chat template with roles and special tokens), stored alongside the raw response since the plain experiment prompt cannot reconstruct it.

### 5.2 Configuration

`experiment.json` gains a `generator` block mirroring the identity components in §3 (model, revision, runtime, quantization, sampling, token budget, seed policy). Provisional starting values per PROVISIONING-7 §2: temperature 0.7, 2048 max new tokens — frozen only after smoke-test review and investigator approval.

### 5.3 Chat template

The rendered template is frozen as `config/chat_template.txt` (or an equivalent recorded form), hashed into `generation_config_id`, and identical across P1/P2/P3 — only the user-prompt content varies between conditions.

### 5.4 Seed and schedule policy

1. Before collection: generate the full realization schedule — `(realization_id, condition, seed, order)` — from one recorded master seed; persist it in the collection manifest (§3) alongside the generation manifest.
2. One explicit per-realization seed, assigned before generation (PROVISIONING-7 §5). Recommended: unique seed per realization (simplest; avoids implying paired designs, since shared seeds do not guarantee correlated outputs).
3. Conditions randomized/interleaved in the schedule (AD-10).
4. During the smoke test, verify that **stochastic sampling is enabled in the runtime configuration and that distinct seeds are actually passed through to the runtime** (§7 S3). Output diversity across draws is observed and reported, not required: a stochastic generator can legitimately repeat an output. Only a configuration finding (sampling disabled, seed ignored, greedy decoding forced) blocks acceptance.

### 5.5 Generation-phase rules (unchanged)

Single-shot, independent; no tool access, no test feedback, no repair, no resampling to replace unfavorable outputs; failures and truncations recorded as explicit records (REQUIREMENTS-6 IR-2; PROVISIONING-7 §8). Truncated output (token-budget exhaustion) is a recorded generation outcome that flows to extraction/evaluation like any other — it is not silently regenerated.

---

## 6. Gen-1 Build Sequence

Two tracks run in parallel; they meet at integration.

```text
TRACK A — Construct & apparatus (ENV-E)          TRACK B — Generator (ENV-G)
A1 Scaffold project, common.py, env/ lockfiles    B1 Record hardware profile
A2 Draft SPECIFICATION.md; present UI-1           B2 Shortlist one 7B-8B coding
   choice set to investigator                        checkpoint (exact revision,
A3 [UI-1 approved] Freeze spec; write                license) for approval
   reference.py + defective variants              B3 [checkpoint approved] Download,
A4 Frozen probe suite + normalization                digest, pin; pick runtime (§4)
A5 evaluate.py; IR-6 validation                   B4 generator.py; SMOKE TEST (§7)
   (reference passes, variants fail)              B5 Smoke-test report; investigator
A6 analyze.py against reference/variant              approves frozen generator config
   evaluation records
                    \                   /
                     INTEGRATION
I1 Draft P1/P2/P3 from frozen spec (UI-2); investigator approves
I2 generate.py: schedule + generator + manifest persistence
I3 Dry run: >=1 throwaway realization per condition through the full
   pipeline (generate -> extract -> evaluate -> analyze); artifacts to results/smoke/
I4 Freeze gate review (§8); compute identities
I5 Collection run; then evaluation; then analysis
```

Track A requires no model or GPU and can finish before a single weight file is downloaded. Track B requires no construct decisions. This keeps the UI-1 adjudication and the hardware feasibility question — the two main schedule risks — off each other's critical path.

---

## 7. Smoke Test (Track B milestone, per PROVISIONING-7 §7)

Executed on the actual hardware, artifacts saved under `results/smoke/`, never mixed with the dataset:

- [ ] S1 Checkpoint loads; memory footprint recorded.
- [ ] S2 A fixed trial prompt yields a complete Python function in a fenced block.
- [ ] S3 **Sampling-configuration verification:** stochastic sampling confirmed enabled (not greedy/deterministic decoding) and distinct per-realization seeds confirmed to reach the runtime. Output diversity across ≥2 seeds is observed and reported as evidence, but identical outputs on a small number of draws do not fail this criterion.
- [ ] S4 Same seed repeated on the unchanged environment: actual repeatability observed and documented — identical or not, no assumption either way.
- [ ] S5 Raw text, exact model-facing prompt, settings, seed, timing, token counts persisted to files via the real artifact-writing code path.
- [ ] S6 A smoke artifact hand-fed through extraction + evaluation in ENV-E with no inference invoked and no ENV-G import.
- [ ] S7 Per-generation latency measured; projected total collection time for the planned `n` reported to the investigator.

The smoke test establishes operational feasibility only. Checkpoint or settings changes motivated by smoke-test *results on the experimental task's difficulty profile* are selection decisions and must be stated and justified in advance terms (executable-Python capability, time, memory — never a desired entropy or pass-rate trend).

---

## 8. Approvals and Freeze Gate

### 8.1 Investigator approvals required for Gen-1

Carried over from REQUIREMENTS-6 (unchanged): UI-1 construct adjudication; UI-2 prompt texts; UI-5 coarse-graining; UI-6 harness defaults; UI-7 sample size; UI-8 interpreter version.

New, replacing REQUIREMENTS-6 UI-3/UI-4 (hosted model + API sampling) and UI-9 (API credential — **no longer applicable; no credential exists in the local design**):

| ID | Approval | Timing |
|---|---|---|
| UI-3′ | Model checkpoint: repo ID, exact revision, license acceptability | Before Track B3 |
| UI-4′ | Runtime + quantization + frozen sampling configuration (temperature, top-p/k, penalties, token budget, seed policy) | After smoke-test report (B5) |
| UI-10 | Chat template / prompt formatting | With UI-4′ |

### 8.2 Freeze gate (supersedes REQUIREMENTS-6 §6 checklist where generator-related)

- [ ] All approvals in §8.1 granted or defaults explicitly accepted.
- [ ] Smoke test S1-S7 passed and reported.
- [ ] `reference.py` passes and all defective variants fail, through the evaluation harness.
- [ ] Full dry run completed per condition; artifacts in `results/smoke/`, marked excluded.
- [ ] Model files, tokenizer, template, and both lockfiles hashed; checkpoint identity recorded as revision + file digests (§3); `generation_config_id` and `apparatus_id` computed and recorded.
- [ ] Collection manifest written: sample size, condition schedule, and per-realization seeds generated from a recorded master seed.
- [ ] ENV-E verified free of model-runtime packages (inspect `evaluation.lock`).
- [ ] No hosted-API or obsolete ETL machinery in the active pilot path.

Post-gate change consequences follow §3. In addition: runtime or driver updates on the host SHALL be deferred until collection completes; if unavoidable, close the dataset at the update boundary and label it.

---

## 9. Out-of-Scope Confirmations (Gen-1)

- No fine-tuning, training, distillation, custom kernels, or inference-from-scratch.
- No model server, provider router, multi-runtime abstraction, or agent framework.
- No checkpoint tournament; one approved model, selected on pre-stated feasibility criteria.
- No hosted-API integration before the local pilot works end to end.
- No requirement of bitwise-deterministic replay; raw artifacts are the record.
- All REQUIREMENTS-6 §7 exclusions remain in force.

> **Governing constraint:** Build a controlled local stochastic generator feeding an immutable artifact boundary, measured by a frozen minimal apparatus. Two environments, one firewall, one dataset.
