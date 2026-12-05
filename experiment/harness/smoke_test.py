"""Smoke test S1-S7 (ENVIRONMENT_DESIGN-8 section 7). ENV-G only.

Operational feasibility only; artifacts go to results/smoke/ and are excluded
from the experimental dataset. S3 verifies sampling configuration (stochastic
decoding enabled, distinct seeds passed through); output diversity is reported
as evidence, not required.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import generator as generator_mod  # noqa: E402

ROOT = common.EXPERIMENT_ROOT
SMOKE = ROOT / "results" / "smoke"

TRIAL_PROMPT = (
    "Write a Python function inside a single fenced ```python code block.\n\n"
    "Define:\n\n"
    "def count_vowels(text: str) -> int:\n    ...\n\n"
    "It returns the number of vowels (a, e, i, o, u, case-insensitive) in text."
)


def gpu_memory_mib():
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return int(out.stdout.strip().splitlines()[0])
    except Exception:
        return None


def main():
    SMOKE.mkdir(parents=True, exist_ok=True)
    report = {"started_at": common.now_iso(), "checks": {}}
    config = generator_mod.load_config()

    # S1: load
    gpu_before = gpu_memory_mib()
    t0 = time.perf_counter()
    gen = generator_mod.LocalGenerator(config)
    load_seconds = time.perf_counter() - t0
    gpu_after = gpu_memory_mib()
    report["checks"]["S1_load"] = {
        "ok": True,
        "load_seconds": round(load_seconds, 2),
        "gpu_mib_before": gpu_before,
        "gpu_mib_after_load": gpu_after,
    }

    # S2 + S3 + S4: three generations (seeds A, B, A)
    seeds = [11111, 22222, 11111]
    results = []
    for i, seed in enumerate(seeds):
        result = gen.generate(TRIAL_PROMPT, seed)
        results.append(result)
        tag = f"trial_{i}_seed{seed}"
        (SMOKE / f"{tag}_raw.txt").write_text(result["text"], encoding="utf-8")
        (SMOKE / f"{tag}_input.txt").write_text(result["model_input"], encoding="utf-8")
        common.write_json(
            SMOKE / f"{tag}_meta.json",
            {k: v for k, v in result.items() if k not in ("text", "model_input")},
        )

    report["checks"]["S2_complete_function"] = {
        "ok": "```python" in results[0]["text"] and "def count_vowels" in results[0]["text"],
        "finish_reason": results[0]["finish_reason"],
        "output_tokens": results[0]["output_tokens"],
    }
    report["checks"]["S3_sampling_config"] = {
        "ok": config["generator"]["temperature"] > 0,
        "temperature": config["generator"]["temperature"],
        "distinct_seeds_passed": seeds[0] != seeds[1],
        "distinct_seed_outputs_differ": results[0]["text"] != results[1]["text"],
        "note": "diversity reported as evidence, not an acceptance criterion",
    }
    report["checks"]["S4_seed_repeatability"] = {
        "same_seed_outputs_identical": results[0]["text"] == results[2]["text"],
        "note": "observed behavior documented; identity not assumed either way",
    }
    report["checks"]["S5_artifacts_persisted"] = {
        "ok": all((SMOKE / f"trial_{i}_seed{s}_raw.txt").is_file() for i, s in enumerate(seeds))
    }

    # S6 is executed separately in ENV-E (handoff check); recorded as pending here.
    report["checks"]["S6_env_e_handoff"] = {"ok": None, "note": "run evaluate.py --candidate on an extracted smoke artifact in ENV-E"}

    durations = [r["duration_seconds"] for r in results]
    report["checks"]["S7_latency"] = {
        "per_generation_seconds": durations,
        "mean_seconds": round(sum(durations) / len(durations), 2),
    }
    report["finished_at"] = common.now_iso()
    common.write_json(SMOKE / "smoke_report.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
