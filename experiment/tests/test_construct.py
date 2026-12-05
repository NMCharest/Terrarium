"""Frozen oracle/probe suite for the process_records construct.

Binary success == every probe passes. The ordered per-probe outcome vector is
the primary behavioral signature (see tests/probes.py for the frozen order).
"""

import pytest

from conftest import record_outcome, run_probe
from probes import PROBES


@pytest.mark.parametrize("probe", PROBES, ids=[p["probe_id"] for p in PROBES])
def test_probe(probe):
    outcome = run_probe(probe)
    record_outcome(probe["probe_id"], outcome)
    assert outcome == "pass", f"{probe['probe_id']}: {outcome}"
