"""Phase 3: analysis over persisted evaluation records. Runs in ENV-E.

Reads evaluation JSONL only; never touches generation or model code.
Outputs per-condition descriptive statistics to results/analyses/.

& "$exp\env\enve\Scripts\python.exe" "$exp\harness\analyze.py"

"""

import argparse
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

ANALYSIS_VERSION = "analyze-1.0.0"
ENTROPY_LOG_BASE = 2

ROOT = common.EXPERIMENT_ROOT


def wilson_interval(successes: int, n: int, z: float = 1.959964):
    """95% Wilson score interval for a binomial proportion."""
    if n == 0:
        return None, None
    p = successes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z / denom) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, center - half), min(1.0, center + half)


def entropy_bits(counts: Counter) -> float:
    total = sum(counts.values())
    if total == 0:
        return 0.0
    result = 0.0
    for count in counts.values():
        p = count / total
        result -= p * math.log(p, ENTROPY_LOG_BASE)
    return result


def collision_probability(counts: Counter) -> float:
    total = sum(counts.values())
    if total == 0:
        return 0.0
    return sum((c / total) ** 2 for c in counts.values())


def analyze(evaluations_path, out_dir):
    records = common.read_jsonl(evaluations_path)
    by_condition = defaultdict(list)
    for record in records:
        by_condition[record.get("condition") or "unknown"].append(record)

    summary = {
        "analysis_version": ANALYSIS_VERSION,
        "entropy_log_base": ENTROPY_LOG_BASE,
        "source": str(evaluations_path),
        "generated_at": common.now_iso(),
        "apparatus_ids": sorted({r.get("apparatus_id") for r in records if r.get("apparatus_id")}),
        "conditions": {},
    }
    if len(summary["apparatus_ids"]) > 1:
        summary["warning"] = (
            "multiple apparatus_ids present; per-condition statistics pool them only "
            "if you explicitly intend a labeled cross-apparatus comparison"
        )

    signature_rows = []
    for condition, recs in sorted(by_condition.items()):
        n = len(recs)
        statuses = Counter(r["status"] for r in recs)
        successes = sum(1 for r in recs if r.get("success"))
        evaluable = [r for r in recs if r.get("signature")]
        primary = Counter(r["signature_digest"] for r in evaluable)
        coarse = Counter(
            "|".join(f"{g}={o}" for g, o in sorted(r["coarse_signature"].items()))
            for r in evaluable
            if r.get("coarse_signature")
        )
        low, high = wilson_interval(successes, n)
        dominant = primary.most_common(1)[0] if primary else (None, 0)
        summary["conditions"][condition] = {
            "n": n,
            "status_counts": dict(statuses),
            "success_count": successes,
            "success_fraction": successes / n if n else None,
            "success_wilson95": [low, high],
            "n_with_signature": len(evaluable),
            "primary_classes": len(primary),
            "primary_entropy_bits": entropy_bits(primary),
            "primary_dominant_digest": dominant[0],
            "primary_dominant_probability": (dominant[1] / len(evaluable)) if evaluable else None,
            "primary_collision_probability": collision_probability(primary),
            "coarse_classes": len(coarse),
            "coarse_entropy_bits": entropy_bits(coarse),
            "coarse_distribution": dict(coarse.most_common()),
        }
        for digest, count in primary.most_common():
            signature_rows.append((condition, digest, count, count / len(evaluable)))

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    common.write_json(out_dir / "summary.json", summary)
    with open(out_dir / "signatures.csv", "w", encoding="utf-8", newline="\n") as handle:
        handle.write("condition,signature_digest,count,proportion\n")
        for condition, digest, count, proportion in signature_rows:
            handle.write(f"{condition},{digest},{count},{proportion:.6f}\n")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--evaluations",
        default=str(ROOT / "results" / "evaluations" / "evaluation_v1.jsonl"),
    )
    parser.add_argument("--out", default=str(ROOT / "results" / "analyses"))
    args = parser.parse_args()
    summary = analyze(args.evaluations, args.out)
    for condition, stats in summary["conditions"].items():
        print(
            f"{condition}: n={stats['n']} success={stats['success_fraction']} "
            f"classes={stats['primary_classes']} H={stats['primary_entropy_bits']:.3f} bits"
        )


if __name__ == "__main__":
    main()
