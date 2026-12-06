"""Archive a completed experimental run and create a fresh results workspace.

Renames experiment/results/ to experiment/results_archived/<stamp>[_<label>]/
(with an archive_info.json provenance note) and recreates the empty results
tree expected by generate.py, evaluate.py, and analyze.py.

Archived runs are never modified or deleted by this script. Works in either
environment (stdlib only).

Usage:
    python archive_run.py --label pilot-gen1
    python archive_run.py            # timestamp-only name
    python archive_run.py --dry-run  # show what would happen
"""

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

ROOT = common.EXPERIMENT_ROOT
RESULTS = ROOT / "results"
ARCHIVE_ROOT = ROOT / "results_archived"

# Subdirectories generate.py / evaluate.py / analyze.py expect to exist.
FRESH_TREE = [
    "generations/artifacts",
    "evaluations",
    "analyses",
    "smoke",
]


def archive_name(label: str | None) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}_{label}" if label else stamp


def summarize_run() -> dict:
    """Light provenance snapshot of the run being archived."""
    manifest = common.read_jsonl(RESULTS / "generations" / "manifest.jsonl")
    evaluations = []
    eval_dir = RESULTS / "evaluations"
    if eval_dir.is_dir():
        for path in sorted(eval_dir.glob("*.jsonl")):
            evaluations.append({"file": path.name, "records": len(common.read_jsonl(path))})
    return {
        "archived_at": common.now_iso(),
        "generation_records": len(manifest),
        "generation_config_ids": sorted(
            {r.get("generation_config_id") for r in manifest if r.get("generation_config_id")}
        ),
        "conditions": sorted({r.get("condition") for r in manifest if r.get("condition")}),
        "evaluation_files": evaluations,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", help="short name appended to the archive directory")
    parser.add_argument("--dry-run", action="store_true", help="report without moving anything")
    args = parser.parse_args()

    if not RESULTS.is_dir():
        print("nothing to archive: results/ does not exist; creating fresh tree only")
        for sub in FRESH_TREE:
            (RESULTS / sub).mkdir(parents=True, exist_ok=True)
        return

    destination = ARCHIVE_ROOT / archive_name(args.label)
    if destination.exists():
        raise SystemExit(f"refusing to overwrite existing archive: {destination}")

    info = summarize_run()
    print(f"archiving results/ -> {destination.relative_to(ROOT)}")
    print(
        f"  generations: {info['generation_records']}, "
        f"conditions: {info['conditions']}, "
        f"evaluation files: {[e['file'] for e in info['evaluation_files']]}"
    )
    if args.dry_run:
        print("dry run: no changes made")
        return

    ARCHIVE_ROOT.mkdir(parents=True, exist_ok=True)
    RESULTS.rename(destination)
    common.write_json(destination / "archive_info.json", info)

    for sub in FRESH_TREE:
        (RESULTS / sub).mkdir(parents=True, exist_ok=True)
    print("fresh results/ tree created; archived run is read-only by convention")


if __name__ == "__main__":
    main()
