# EXPERIMENTAL_LOCAL_MODEL_PROVISIONING-7

**Status:** Agreed direction and proposed implementation specification for DevBot review  
**Scope:** Pilot generation subsystem only  
**Audience:** Developer AIs and investigator  
**Authority:** Supplements the accepted pilot architecture and construct protocol; does not replace them.

## 1. Decision and rationale

The pilot will provision its **initial generator locally**, using an open-weight, coding-capable instruct model distributed through Hugging Face or a compatible repository. The initial target is a **7B-8B parameter model** suitable for a powerful laptop or desktop. Use an established inference runtime; do not implement model inference from scratch.

Reasons:
- No dependency on institutional commercial-model API authorization.
- Greater control over model weights, tokenizer, inference implementation, quantization, and sampling.
- An affordable and independently executable pilot instrument.
- A credible baseline that can later be extended to other local or hosted models without changing the experimental construct, probes, or analysis.

This is a **single-model pilot**. Model replacement is a new experimental generator condition, not a transparent scientific substitution.

## 2. Accepted boundaries versus provisional settings

**Accepted:** local open-weight inference; midrange 7B-8B target; frozen checkpoint and tokenizer; established runtime; thin generator interface; stochastic single-shot generation; recorded seeds and metadata; separation of generation and evaluation; no fine-tuning, training, agent framework, or generalized provider router.

**Provisional until hardware and smoke-test review:** exact model/revision, runtime (llama.cpp versus Transformers), quantization (4-bit if needed), temperature (starting candidate 0.7), token budget (starting candidate 2048 generated tokens), sampling controls, and hardware configuration.

Do not silently freeze provisional values or choose a checkpoint merely because it produces a favorable experimental effect.

## 3. Minimum architecture

```text
Frozen prompt and generation configuration
                   |
                   v
        Thin local generator interface
                   |
                   v
   Established inference runtime + tokenizer
                   |
                   v
       Frozen local model checkpoint
                   |
                   v
       Raw output + generation metadata
                   |
                   v
        Immutable generation artifacts
                   |
                   v
      Existing evaluation phase (separate)
```

The inference environment may need GPU libraries and model dependencies. The generated-code evaluation environment must remain the previously agreed **fixed, minimal Python environment**; it must not inherit model runtime dependencies.

## 4. Minimal generator contract

A lightweight Python function or class is sufficient. Example shape (illustrative, not a required class hierarchy):

```python
def generate(prompt: str, seed: int) -> dict:
    """Return generated text and immutable-record-ready metadata."""
```

Required result fields or equivalents:

```json
{
  "text": "<raw generated text>",
  "model_id": "<repository/model name>",
  "model_revision": "<commit or immutable checkpoint identifier>",
  "runtime": "<name and version>",
  "quantization": "<format and settings, if any>",
  "seed": 12345,
  "sampling": {"temperature": 0.7, "max_new_tokens": 2048},
  "input_tokens": null,
  "output_tokens": null,
  "duration_seconds": null
}
```

The exact fields may be organized differently, but their provenance must be retained. Token counts and duration should be captured when the runtime exposes them. Do not invent unavailable metadata.

Also preserve the **exact model-facing input**: the formatted chat template, system/user roles if used, special tokens, and tokenizer settings. The plain experiment prompt alone may not reconstruct the actual inference input.

## 5. Freeze and identity requirements

Before experimental sampling, record:

1. Model repository ID and immutable revision or hash.
2. Model-file and tokenizer/config hashes where practical.
3. Quantization format, provenance, and file digest when applicable.
4. Inference runtime and version/build.
5. Hardware/device and relevant execution settings.
6. Chat template and decoding/stop-token rules.
7. Temperature, top-p/top-k or other active sampling controls, repetition penalties, token budget, and seed policy.
8. Prompt-condition ID and generation configuration ID.
9. Timestamp, generation order, and outcome/status for each request.

Use an explicit seed per realization. Seeds should be assigned and recorded before generation; condition order should be randomized/interleaved. The same seed can be reused across conditions for a controlled assignment scheme, but **shared seeds do not guarantee paired or correlated outputs**.

Fixed weights, runtime, parameters, and seed improve replayability but do **not** guarantee bitwise reproducibility across devices, versions, kernels, or parallel execution settings. Test repeatability empirically on the chosen machine; preserve raw outputs regardless.

## 6. Runtime selection

Evaluate only the simplest viable established options:

- **llama.cpp / GGUF:** reasonable default for quantized local inference and constrained VRAM; checkpoint/quantization and runtime build must be pinned.
- **Hugging Face Transformers:** reasonable if hardware and installed PyTorch stack support the selected checkpoint comfortably; may expose model-specific generation controls more directly.

Hugging Face distribution and metadata are useful for model management, but **do not assume all checkpoints are plug-and-play across runtimes**. Compatibility, chat templates, tokenization, stop behavior, and quantization must be checked.

Do not build an abstraction layer for multiple runtimes. Select one for the initial pilot and wrap only the minimal contract above.

## 7. Feasibility milestone before harness integration

DevBots SHALL demonstrate, independently of the full experiment:

1. A selected local checkpoint loads on the actual available hardware.
2. A frozen simple prompt produces a complete Python function/source response.
3. Two or more distinct recorded seeds produce generation attempts under the same fixed settings; stochasticity is enabled.
4. Repeating a seed on the unchanged environment is tested and its actual repeatability documented (do not assume identical output).
5. Raw text, exact model-facing prompt, settings, seed, timing, and available token counts are saved to files.
6. A generated source artifact can be handed to the existing deterministic extraction/evaluation path without inference being invoked during evaluation.
7. Approximate memory use and per-generation latency are measured so the investigator can estimate pilot collection time.

A smoke test should establish operational feasibility, **not** optimize the model to produce a desired prompt-condition relationship. Keep any feasibility runs clearly separate from the frozen experimental dataset.

## 8. Experimental safeguards

- Generate independent, single-shot realizations; do not provide tool access, test feedback, repair loops, or iterative refinement.
- Keep model/runtime settings fixed across P1/P2/P3, except the intended prompt intervention.
- Record failures, truncated outputs, and extraction failures; do not silently resample to replace unfavorable realizations.
- Freeze the model/task pairing before final data collection. Any feasibility-based selection criterion should be stated in advance, e.g., ability to generate executable Python within a practical time and memory budget, rather than a desired entropy trend.
- Keep archived raw outputs immutable and generation logically separated from evaluation.
- Do not infer that results from this model generalize to commercial models; those require later replication with a changed generator identity.

## 9. Non-goals

- Model training, fine-tuning, distillation, or custom inference kernels.
- A production model server, deployment platform, multi-provider router, or agent framework.
- A benchmark tournament to select whichever model yields the most attractive hypothesis result.
- Exact deterministic replay as a prerequisite for a stochastic experiment.
- Running model inference inside the generated-code evaluation subprocess.
- Adding commercial API support before the local pilot is working.

## 10. DevBot deliverables

Return a concise feasibility report with:

- Available hardware and resource constraints.
- One recommended 7B-8B coding-capable checkpoint, exact revision, and license/access constraints.
- One selected inference runtime and reason for selection.
- Quantization decision and expected memory footprint.
- Proposed frozen generation settings, clearly marked provisional until approved.
- Minimal working generation module and artifact example.
- Observed latency, memory, seed-repeatability behavior, and any failure modes.
- The smallest changes needed to connect this generator to the accepted generation-artifact boundary.
- Any unresolved decision that genuinely requires investigator input.

**Acceptance gate:** Do not begin full experimental sampling until the investigator approves the checkpoint, runtime, quantization, prompt formatting, and sampling configuration, and the smoke test passes.

> Build a controlled local stochastic generator, not a model-serving platform. Modularity is justified at the generator boundary; scientific invariance must be documented rather than assumed.
