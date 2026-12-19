"""Phase 2: evaluate archived realizations (or direct candidate files) against the
frozen probe apparatus. Runs in ENV-E; requires no network or model runtime.

Modes:
  --manifest            evaluate all archived realizations in the generation manifest
  --candidate FILE      evaluate one local .py file directly (apparatus validation,
                        IR-6); records carry condition = --label

Each evaluation: fresh temporary directory, fresh subprocess running the frozen
pytest suite, explicit timeout, per-probe normalized outcomes, append-only JSONL.

& "$exp\env\enve\Scripts\python.exe" "$exp\harness\evaluate.py" --manifest "$exp\results\generations\manifest.jsonl"

"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

EXTRACTION_RULE_VERSION = "first-python-fence-else-full-text/v1"
_FENCE_RE = re.compile(r"```python\s*\n(.*?)```", re.DOTALL)

ROOT = common.EXPERIMENT_ROOT
TESTS_DIR = ROOT / "tests"

# Severity order for coarse-graining (higher = worse).
_SEVERITY = {
    "pass": 0,
    "wrong_output": 1,
    "mutated_input": 1,
    "nondeterministic": 1,
    # exception:* -> 2 (handled in _severity)
    "missing_function": 3,
    "import_error": 3,
}


def _severity(outcome: str) -> int:
    if outcome.startswith("exception:"):
        return 2
    return _SEVERITY.get(outcome, 3)


def extract_code(raw_text: str) -> str:
    """Frozen deterministic extraction rule (EXTRACTION_RULE_VERSION)."""
    match = _FENCE_RE.search(raw_text)
    if match:
        return match.group(1)
    return raw_text


def compute_apparatus_id(timeout_seconds: float) -> str:
    components = {
        "probes.py": common.sha256_file(TESTS_DIR / "probes.py"),
        "conftest.py": common.sha256_file(TESTS_DIR / "conftest.py"),
        "test_construct.py": common.sha256_file(TESTS_DIR / "test_construct.py"),
        "evaluate.py": common.sha256_file(Path(__file__)),
        "SPECIFICATION.md": common.sha256_file(ROOT / "construct" / "SPECIFICATION.md"),
        "extraction_rule": common.sha256_text(EXTRACTION_RULE_VERSION),
        "timeout_seconds": common.sha256_text(str(timeout_seconds)),
    }
    lock = ROOT / "env" / "evaluation.lock"
    if lock.is_file():
        components["evaluation.lock"] = common.sha256_file(lock)
    return common.identity_from_components(components)


def _probe_order():
    sys.path.insert(0, str(TESTS_DIR))
    try:
        import probes  # noqa: PLC0415

        return list(probes.PROBE_IDS), {p["probe_id"]: p["group"] for p in probes.PROBES}
    finally:
        sys.path.pop(0)


def run_suite(candidate_path: Path, timeout_seconds: float):
    """Run the frozen pytest suite against one candidate file in a fresh subprocess."""
    workdir = Path(tempfile.mkdtemp(prefix="eval_"))
    outcomes_path = workdir / "probe_outcomes.json"
    local_candidate = workdir / "candidate.py"
    shutil.copyfile(candidate_path, local_candidate)
    env = os.environ.copy()
    env["CANDIDATE_PATH"] = str(local_candidate)
    env["PROBE_OUTCOMES_PATH"] = str(outcomes_path)
    command = [
        sys.executable,
        "-m",
        "pytest",
        str(TESTS_DIR),
        "-q",
        "--no-header",
        "-p",
        "no:cacheprovider",
        "--tb=no",
    ]
    timed_out = False
    stdout = stderr = ""
    exit_code = None
    try:
        completed = subprocess.run(
            command,
            cwd=workdir,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
        stdout, stderr, exit_code = completed.stdout, completed.stderr, completed.returncode
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        stdout = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = (exc.stderr or b"").decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
    outcomes = None
    if outcomes_path.is_file():
        try:
            outcomes = common.read_json(outcomes_path)
        except ValueError:
            outcomes = None
    shutil.rmtree(workdir, ignore_errors=True)
    return {
        "timed_out": timed_out,
        "exit_code": exit_code,
        "stdout_tail": stdout[-4000:],
        "stderr_tail": stderr[-4000:],
        "outcomes": outcomes,
    }


def classify_and_sign(run, probe_ids, probe_groups):
    """Derive status, primary signature, and coarse signature from a suite run."""
    if run["timed_out"]:
        return "realization_execution_failure", None, None, "timeout"
    outcomes = run["outcomes"]
    if outcomes is None:
        return "infrastructure_failure", None, None, "no_outcomes_file"
    vector = [outcomes.get(pid, "missing_outcome") for pid in probe_ids]
    if "missing_outcome" in vector:
        return "infrastructure_failure", None, None, "incomplete_outcomes"
    if all(o in ("import_error", "missing_function") for o in vector):
        return "realization_execution_failure", vector, _coarse(vector, probe_ids, probe_groups), vector[0]
    status = "success" if all(o == "pass" for o in vector) else "construct_failure"
    return status, vector, _coarse(vector, probe_ids, probe_groups), None


def _coarse(vector, probe_ids, probe_groups):
    """Secondary signature: worst outcome category per probe group (frozen default)."""
    worst = {}
    for pid, outcome in zip(probe_ids, vector):
        group = probe_groups[pid]
        current = worst.get(group)
        if current is None or _severity(outcome) > _severity(current):
            worst[group] = outcome
    # Collapse exception:<Name> to 'exception' at the coarse level.
    return {
        g: ("exception" if o.startswith("exception:") else o) for g, o in sorted(worst.items())
    }


def evaluate_one(candidate_path, meta, timeout_seconds, apparatus_id, probe_ids, probe_groups, out_path):
    run = run_suite(Path(candidate_path), timeout_seconds)
    status, vector, coarse, detail = classify_and_sign(run, probe_ids, probe_groups)
    record = {
        "evaluation_id": str(uuid.uuid4()),
        "realization_id": meta.get("realization_id"),
        "condition": meta.get("condition"),
        "generation_config_id": meta.get("generation_config_id"),
        "apparatus_id": apparatus_id,
        "extraction_rule": EXTRACTION_RULE_VERSION,
        "status": status,
        "status_detail": detail,
        "success": status == "success",
        "signature": vector,
        "signature_digest": common.sha256_text("|".join(vector)) if vector else None,
        "coarse_signature": coarse,
        "exit_code": run["exit_code"],
        "stdout_tail": run["stdout_tail"],
        "stderr_tail": run["stderr_tail"],
        "timestamp": common.now_iso(),
    }
    common.append_jsonl(out_path, record)
    return record


def evaluate_manifest(manifest_path, artifacts_dir, out_path, timeout_seconds):
    apparatus_id = compute_apparatus_id(timeout_seconds)
    probe_ids, probe_groups = _probe_order()
    results = []
    extracted_dir = Path(artifacts_dir) / "extracted"
    extracted_dir.mkdir(parents=True, exist_ok=True)
    for entry in common.read_jsonl(manifest_path):
        rid = entry["realization_id"]
        if entry.get("status") != "ok":
            common.append_jsonl(
                out_path,
                {
                    "evaluation_id": str(uuid.uuid4()),
                    "realization_id": rid,
                    "condition": entry.get("condition"),
                    "generation_config_id": entry.get("generation_config_id"),
                    "apparatus_id": apparatus_id,
                    "status": "generation_failure",
                    "success": False,
                    "signature": None,
                    "timestamp": common.now_iso(),
                },
            )
            continue
        raw_path = Path(entry["raw_path"])
        if not raw_path.is_absolute():
            raw_path = common.EXPERIMENT_ROOT / raw_path
        raw_text = raw_path.read_text(encoding="utf-8")
        code = extract_code(raw_text)
        candidate_file = extracted_dir / f"{rid}.py"
        candidate_file.write_text(code, encoding="utf-8")
        results.append(
            evaluate_one(candidate_file, entry, timeout_seconds, apparatus_id, probe_ids, probe_groups, out_path)
        )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", help="generation manifest JSONL")
    parser.add_argument("--artifacts", default=str(ROOT / "results" / "generations" / "artifacts"))
    parser.add_argument("--candidate", help="direct candidate .py file (apparatus validation)")
    parser.add_argument("--label", default="validation", help="condition label for --candidate mode")
    parser.add_argument("--out", default=str(ROOT / "results" / "evaluations" / "evaluation_v1.jsonl"))
    parser.add_argument("--timeout", type=float, default=30.0)
    args = parser.parse_args()

    if bool(args.manifest) == bool(args.candidate):
        parser.error("exactly one of --manifest or --candidate is required")

    if args.candidate:
        apparatus_id = compute_apparatus_id(args.timeout)
        probe_ids, probe_groups = _probe_order()
        meta = {"realization_id": f"direct:{Path(args.candidate).stem}", "condition": args.label}
        record = evaluate_one(
            args.candidate, meta, args.timeout, apparatus_id, probe_ids, probe_groups, args.out
        )
        print(record["realization_id"], record["status"], record.get("status_detail") or "")
    else:
        results = evaluate_manifest(args.manifest, args.artifacts, args.out, args.timeout)
        statuses = [r["status"] for r in results]
        print(f"evaluated {len(results)}: " + ", ".join(f"{s}={statuses.count(s)}" for s in sorted(set(statuses))))


if __name__ == "__main__":
    main()
