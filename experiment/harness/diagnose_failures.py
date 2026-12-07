"""Read-only diagnostic companion to harness/evaluate.py (ENV-E).

Reads archived raw generations, applies the frozen extraction rule, and runs
probe-equivalent calls in an isolated subprocess per realization. Writes only
new diagnostic outputs. Does NOT modify the frozen evaluator or its records.

Example (PowerShell, from experiment root):
  & "$exp/env/enve/Scripts/python.exe" "$exp/harness/diagnose_failures.py" --manifest "$exp/results/generations/manifest.jsonl"

This executes generated Python. A timeout is NOT a security sandbox.
"""
import argparse
import ast
from collections import Counter, defaultdict
import copy
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import traceback

FENCE_RE = re.compile(r"```python\s*\n(.*?)```", re.DOTALL)
VERSION = "diagnose-1.0"


def root_dir():
    return Path(__file__).resolve().parent.parent


def extract_code(raw):
    match = FENCE_RE.search(raw)
    return match.group(1) if match else raw


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=True, ensure_ascii=False)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def error_detail(exc, candidate):
    frames = traceback.extract_tb(exc.__traceback__)
    candidate_frames = [f for f in frames if Path(f.filename).resolve() == candidate.resolve()]
    frame = candidate_frames[-1] if candidate_frames else (frames[-1] if frames else None)
    return {
        "exception_type": type(exc).__name__,
        "exception_message": str(exc)[:1000],
        "line_number": frame.lineno if frame else None,
        "source_line": frame.line if frame else None,
        "origin": "candidate" if candidate_frames else "other",
    }


def fresh(x):
    # Matches the frozen conftest.py JSON round-trip semantics.
    return json.loads(json.dumps(x))


def child(candidate, probes_path, out):
    """One candidate, one fresh Python process, same module shared by probes."""
    probes = load_module("diagnostic_probes", probes_path).PROBES
    result = {"compile_error": None, "import_error": None, "probes": []}
    try:
        source = candidate.read_text(encoding="utf-8")
        compile(source, str(candidate), "exec")
    except (SyntaxError, UnicodeError, ValueError) as exc:
        result["compile_error"] = {
            "exception_type": type(exc).__name__,
            "exception_message": str(exc)[:1000],
            "line_number": getattr(exc, "lineno", None),
            "source_line": (getattr(exc, "text", None) or "").strip(),
            "origin": "candidate",
        }
        write_json(out, result)
        return
    try:
        module = load_module("candidate_under_test", candidate)
    except BaseException as exc:
        result["import_error"] = error_detail(exc, candidate)
        write_json(out, result)
        return
    fn = getattr(module, "process_records", None)
    if not callable(fn):
        result["import_error"] = {"exception_type": "MissingFunction", "exception_message": "process_records is not callable", "line_number": None, "source_line": None, "origin": "candidate"}
        write_json(out, result)
        return
    for probe in probes:
        item = {"probe_id": probe["probe_id"], "group": probe["group"], "kind": probe["kind"]}
        try:
            kind = probe["kind"]
            if kind == "io":
                actual = fn(fresh(probe["input"]))
                item["outcome"] = "pass" if actual == probe["expected"] else "wrong_output"
            elif kind == "nonmutation":
                payload = fresh(probe["input"])
                snapshot = copy.deepcopy(payload)
                fn(payload)
                item["outcome"] = "pass" if payload == snapshot else "mutated_input"
            elif kind == "deterministic":
                a = fn(fresh(probe["input"]))
                b = fn(fresh(probe["input"]))
                item["outcome"] = "pass" if a == b else "nondeterministic"
            else:
                raise ValueError("unknown probe kind: " + str(kind))
        except BaseException as exc:
            item["outcome"] = "exception:" + type(exc).__name__
            item["error"] = error_detail(exc, candidate)
        result["probes"].append(item)
    write_json(out, result)


def run_one(raw, probes_path, timeout):
    # Temporary files only; original archive is read, never rewritten.
    with tempfile.TemporaryDirectory(prefix="diag_") as tmp:
        tmp = Path(tmp)
        candidate = tmp / "candidate.py"
        candidate.write_text(extract_code(raw), encoding="utf-8")
        out = tmp / "diagnostic.json"
        cmd = [sys.executable, str(Path(__file__).resolve()), "--_child", str(candidate), str(probes_path), str(out)]
        try:
            completed = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"diagnostic_status": "timeout", "probes": []}
        if not out.exists():
            return {"diagnostic_status": "diagnostic_infrastructure_failure", "exit_code": completed.returncode,
                    "stderr_tail": completed.stderr[-2000:], "probes": []}
        data = json.loads(out.read_text(encoding="utf-8"))
        data["diagnostic_status"] = "completed" if completed.returncode == 0 else "diagnostic_infrastructure_failure"
        data["exit_code"] = completed.returncode
        return data


def summarize(records):
    by_condition = defaultdict(list)
    for r in records:
        by_condition[r["condition"]].append(r)
    summary = {"version": VERSION, "conditions": {}}
    for condition, rows in sorted(by_condition.items()):
        per_realization = Counter()
        per_probe = Counter()
        examples = {}
        for r in rows:
            keys = set()
            for stage in ("compile_error", "import_error"):
                if r.get(stage):
                    d = r[stage]
                    key = (stage, d["exception_type"], d["exception_message"], d.get("source_line"))
                    keys.add(key)
            for p in r.get("probes", []):
                if "error" in p:
                    d = p["error"]
                    key = ("runtime", d["exception_type"], d["exception_message"], d.get("source_line"))
                    keys.add(key)
                    per_probe[key] += 1
            for key in keys:
                per_realization[key] += 1
                examples.setdefault(key, r["realization_id"])
        patterns = [{"stage": k[0], "exception_type": k[1], "message": k[2], "source_line": k[3],
                     "realizations": count, "probe_occurrences": per_probe[k], "example_realization_id": examples[k]}
                    for k, count in per_realization.most_common()]
        summary["conditions"][condition] = {"n": len(rows), "patterns": patterns,
            "timeouts": sum(r.get("diagnostic_status") == "timeout" for r in rows),
            "diagnostic_failures": sum(r.get("diagnostic_status") == "diagnostic_infrastructure_failure" for r in rows)}
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--label", default="validation")
    parser.add_argument("--probes", type=Path, default=root_dir() / "tests" / "probes.py")
    parser.add_argument("--out", type=Path, default=root_dir() / "results" / "diagnostics" / "execution_details.jsonl")
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--_child", nargs=3, metavar=("CANDIDATE", "PROBES", "OUTPUT"), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args._child:
        child(*(Path(x) for x in args._child))
        return
    if bool(args.manifest) == bool(args.candidate):
        parser.error("provide exactly one of --manifest or --candidate")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if args.out.exists() or args.out.with_name(args.out.stem + "_summary.json").exists():
        parser.error("diagnostic output already exists (refusing overwrite)")
    probes = args.probes.resolve()
    records = []
    if args.candidate:
        source = args.candidate.read_text(encoding="utf-8")
        entries = [{"realization_id": "direct:" + args.candidate.stem, "condition": args.label, "raw": source}]
    else:
        entries = []
        for entry in read_jsonl(args.manifest):
            item = {"realization_id": entry["realization_id"], "condition": entry.get("condition") or "unknown"}
            if entry.get("status") == "ok":
                raw_path = Path(entry["raw_path"])
                if not raw_path.is_absolute():
                    raw_path = root_dir() / raw_path
                item["raw"] = raw_path.read_text(encoding="utf-8")
            else:
                item["generation_status"] = entry.get("status")
            entries.append(item)
    for entry in entries:
        result = {k: v for k, v in entry.items() if k != "raw"}
        if "raw" in entry:
            result.update(run_one(entry["raw"], probes, args.timeout))
        else:
            result.update({"diagnostic_status": "not_generated", "probes": []})
        records.append(result)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "x", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    summary_path = args.out.with_name(args.out.stem + "_summary.json")
    write_json(summary_path, summarize(records))
    print(f"Diagnosed {len(records)} realizations. Details: {args.out}; summary: {summary_path}")


if __name__ == "__main__":
    main()
