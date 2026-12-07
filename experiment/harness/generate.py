r"""Phase 1: generation driver. ENV-G only.

Builds (or resumes) the collection schedule, runs the local generator, and
persists immutable artifacts + manifest records. Never imports evaluation code.

$exp = "C:\Users\CharestNate\OneDrive - ULRI-ULSE\Documents\Projects\proj-15-ai-code\code\experiment"
& "$exp\env\envg\Scripts\python.exe" "$exp\harness\generate.py"

"""

import argparse
import json
import random
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import generator as generator_mod  # noqa: E402

ROOT = common.EXPERIMENT_ROOT
GEN_DIR = ROOT / "results" / "generations"


def compute_generation_config_id(config: dict) -> str:
    components = {
        "chat_template.txt": common.sha256_file(ROOT / "config" / "chat_template.txt"),
        "SPECIFICATION.md": common.sha256_file(ROOT / "construct" / "SPECIFICATION.md"),
        "generator_config": common.sha256_text(
            json.dumps(config["generator"], sort_keys=True)
        ),
        "conditions": common.sha256_text(
            json.dumps(config["collection"]["conditions"])
        ),
    }
    # Hash the prompt file of every configured condition, so adding or
    # changing any condition's prompt changes the identity.
    for condition in config["collection"]["conditions"]:
        name = f"{condition.lower()}.txt"
        components[f"prompt:{name}"] = common.sha256_file(
            ROOT / "config" / "prompts" / name
        )
    digests = ROOT / Path(config["generator"]["model_path"]).parent / "DIGESTS.sha256"
    if digests.is_file():
        components["model_digests"] = common.sha256_file(digests)
    runtime_binary = ROOT / config["generator"]["runtime_binary"]
    if runtime_binary.is_file():
        components["runtime_binary"] = common.sha256_file(runtime_binary)
    lock = ROOT / "env" / "generation.lock"
    if lock.is_file():
        components["generation.lock"] = common.sha256_file(lock)
    return common.identity_from_components(components)


def build_schedule(config: dict, master_seed: int, n_per_condition: int):
    """Randomized interleaved schedule with unique per-realization seeds."""
    rng = random.Random(master_seed)
    conditions = list(config["collection"]["conditions"])
    slots = [c for c in conditions for _ in range(n_per_condition)]
    rng.shuffle(slots)
    seeds = rng.sample(range(1, 2**31 - 1), len(slots))
    return [
        {
            "order": i,
            "realization_id": str(uuid.uuid4()),
            "condition": condition,
            "seed": seeds[i],
        }
        for i, condition in enumerate(slots)
    ]


def load_or_create_collection(config, master_seed, n_per_condition, collection_path):
    if collection_path.is_file():
        return common.read_json(collection_path)
    collection = {
        "master_seed": master_seed,
        "n_per_condition": n_per_condition,
        "conditions": config["collection"]["conditions"],
        "created_at": common.now_iso(),
        "schedule": build_schedule(config, master_seed, n_per_condition),
    }
    common.write_json(collection_path, collection)
    return collection


def run(args):
    config = generator_mod.load_config()
    out_dir = ROOT / "results" / ("smoke" if args.smoke else "generations")
    artifacts_dir = out_dir / "artifacts"
    manifest_path = out_dir / "manifest.jsonl"
    collection_path = out_dir / "collection.json"

    n = args.n or config["collection"]["n_per_condition"]
    collection = load_or_create_collection(config, args.master_seed, n, collection_path)
    generation_config_id = compute_generation_config_id(config)

    done = {r["realization_id"] for r in common.read_jsonl(manifest_path)}
    pending = [e for e in collection["schedule"] if e["realization_id"] not in done]
    if args.limit:
        pending = pending[: args.limit]
    if not pending:
        print("nothing to generate")
        return

    prompts = {
        c: (ROOT / "config" / "prompts" / f"{c.lower()}.txt").read_text(encoding="utf-8")
        for c in collection["conditions"]
    }

    gen = generator_mod.LocalGenerator(config)
    for entry in pending:
        rid = entry["realization_id"]
        adir = artifacts_dir / rid
        adir.mkdir(parents=True, exist_ok=True)
        record = {
            "realization_id": rid,
            "condition": entry["condition"],
            "order": entry["order"],
            "seed": entry["seed"],
            "generation_config_id": generation_config_id,
            "smoke": bool(args.smoke),
            "timestamp": common.now_iso(),
        }
        try:
            result = gen.generate(prompts[entry["condition"]], entry["seed"])
            raw_path = adir / "raw.txt"
            raw_path.write_text(result["text"], encoding="utf-8")
            (adir / "model_input.txt").write_text(result["model_input"], encoding="utf-8")
            meta = {k: v for k, v in result.items() if k not in ("text", "model_input")}
            common.write_json(adir / "meta.json", meta)
            record.update(
                {
                    "status": "ok",
                    "raw_path": str(raw_path.relative_to(ROOT)),
                    "raw_sha256": common.sha256_file(raw_path),
                    "finish_reason": result["finish_reason"],
                    "output_tokens": result["output_tokens"],
                    "duration_seconds": result["duration_seconds"],
                }
            )
        except Exception as exc:  # recorded, never silently retried
            record.update({"status": "generation_failure", "error": type(exc).__name__})
        common.append_jsonl(manifest_path, record)
        print(
            f"[{entry['order']:>3}] {entry['condition']} seed={entry['seed']} "
            f"{record['status']} ({record.get('duration_seconds', '-')}s)"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, help="per-condition sample size (default: config)")
    parser.add_argument("--master-seed", type=int, default=20261205)
    parser.add_argument("--limit", type=int, help="generate at most this many this run")
    parser.add_argument("--smoke", action="store_true", help="write to results/smoke (excluded)")
    args = parser.parse_args()
    run(args)


if __name__ == "__main__":
    main()
