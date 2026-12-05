"""Pytest apparatus plumbing: candidate loading and per-probe outcome recording.

Environment contract (set by harness/evaluate.py):
  CANDIDATE_PATH        -- absolute path to the candidate .py file (required)
  PROBE_OUTCOMES_PATH   -- where to write the per-probe outcome JSON (optional)
"""

import copy
import importlib.util
import json
import os
import sys

_OUTCOMES = {}
_CANDIDATE_CACHE = {"loaded": False, "module": None, "error": None}


def record_outcome(probe_id, outcome):
    _OUTCOMES[probe_id] = outcome


def load_candidate():
    """Load the candidate module once per session. Returns (module, error_category)."""
    if _CANDIDATE_CACHE["loaded"]:
        return _CANDIDATE_CACHE["module"], _CANDIDATE_CACHE["error"]
    _CANDIDATE_CACHE["loaded"] = True
    path = os.environ.get("CANDIDATE_PATH")
    if not path or not os.path.isfile(path):
        _CANDIDATE_CACHE["error"] = "import_error"
        return None, "import_error"
    try:
        spec = importlib.util.spec_from_file_location("candidate_under_test", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules["candidate_under_test"] = module
        spec.loader.exec_module(module)
        _CANDIDATE_CACHE["module"] = module
        return module, None
    except BaseException:  # any import-time failure, incl. SystemExit
        _CANDIDATE_CACHE["error"] = "import_error"
        return None, "import_error"


def _fresh(value):
    # JSON round-trip gives an independent deep copy of JSON-compatible input.
    return json.loads(json.dumps(value))


def run_probe(probe):
    """Execute one probe against the candidate; return a normalized outcome string."""
    module, error = load_candidate()
    if error is not None:
        return error
    fn = getattr(module, "process_records", None)
    if not callable(fn):
        return "missing_function"

    kind = probe["kind"]
    if kind == "io":
        try:
            result = fn(_fresh(probe["input"]))
        except BaseException as exc:
            return "exception:" + type(exc).__name__
        return "pass" if result == probe["expected"] else "wrong_output"

    if kind == "nonmutation":
        payload = _fresh(probe["input"])
        snapshot = copy.deepcopy(payload)
        try:
            fn(payload)
        except BaseException as exc:
            return "exception:" + type(exc).__name__
        return "pass" if payload == snapshot else "mutated_input"

    if kind == "deterministic":
        try:
            first = fn(_fresh(probe["input"]))
            second = fn(_fresh(probe["input"]))
        except BaseException as exc:
            return "exception:" + type(exc).__name__
        return "pass" if first == second else "nondeterministic"

    raise ValueError("unknown probe kind: " + kind)


def pytest_sessionfinish(session, exitstatus):
    out_path = os.environ.get("PROBE_OUTCOMES_PATH")
    if out_path:
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(_OUTCOMES, handle, indent=0, sort_keys=True)
