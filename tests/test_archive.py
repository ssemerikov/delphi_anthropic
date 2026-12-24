"""The archived record must be reproducible from this package, whatever the folder is called."""
import filecmp
import json
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IGNORE = shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache")


@pytest.fixture
def clone(tmp_path):
    """A copy under the name GitHub gives a downloaded archive (not a valid Python identifier)."""
    dst = tmp_path / "delphi_anthropic-main"
    shutil.copytree(ROOT, dst, ignore=IGNORE)
    return dst


def run(clone, *args):
    return subprocess.run([sys.executable, *args], cwd=clone, capture_output=True, text=True, timeout=60)


def snapshot(clone):
    return {str(p.relative_to(clone)): (p.stat().st_mtime_ns, p.read_bytes())
            for p in clone.rglob("*") if p.is_file() and "__pycache__" not in p.parts}


def test_analysis_reproduces_archived_outputs(clone):
    r = run(clone, "analyze.py", "--round", "3", "--family-breakdown")
    assert r.returncode == 0, r.stderr
    for name in ("ratings_long.csv", "cvi_by_item.csv", "convergence.csv", "convergence.dat",
                 "final_by_item.dat", "family_breakdown.csv"):
        assert filecmp.cmp(clone / "out" / name, os.path.join(ROOT, "out", name), shallow=False), name


@pytest.mark.parametrize("rnd", [1, 2, 3])
def test_archived_prompts_regenerate_exactly(rnd):
    import run_round
    panel = run_round.load_panel()
    inst = run_round.load_instrument(rnd)
    claude = [p for p in panel["panel"] if p["channel"] == "anthropic_agent"]
    assert len(claude) == 4
    for p in claude:
        body = run_round.task_body(p, rnd, run_round.build_messages(rnd, panel["personas"][p["persona"]], inst))
        with open(os.path.join(ROOT, "anthropic_tasks", f"{p['id']}__r{rnd}.txt"), encoding="utf-8") as f:
            assert body == f.read(), p["id"]


def test_dry_run_changes_nothing(clone):
    before = snapshot(clone)
    r = run(clone, "run_round.py", "--round", "2", "--dry-run")
    assert r.returncode == 0, r.stderr
    assert snapshot(clone) == before


def test_real_run_refuses_to_overwrite_the_archive(clone):
    before = snapshot(clone)
    r = run(clone, "run_round.py", "--round", "1")
    assert r.returncode != 0 and "--overwrite" in r.stderr
    assert snapshot(clone) == before


def test_ingest_refuses_to_overwrite_the_archive(clone, tmp_path):
    reply = tmp_path / "reply.txt"
    reply.write_text('{"dimensions": []}')
    before = snapshot(clone)
    r = run(clone, "ingest.py", "--id", "claude-opus-4.8", "--round", "2", "--file", str(reply))
    assert r.returncode != 0 and "--overwrite" in r.stderr
    assert snapshot(clone) == before


def test_round1_recount_reads_every_reply():
    import recount_round1
    props = recount_round1.proposals()
    assert {p["panelist"] for p in props} == {p["id"] for p in json.load(
        open(os.path.join(ROOT, "panel.json"), encoding="utf-8"))["panel"]}
    t = recount_round1.tally(props)
    assert t["merges"] == {"D1+D2": 4, "D2+D3": 4, "D1+D2+D3": 2}
    assert t["any_merge_within_D1_D3"] == 10
    assert t["governance"] == 8


def test_robustness_matches_hand_calculation():
    import robustness
    toy = [("a", "X", "D1", 4), ("b", "X", "D1", 2), ("c", "Y", "D1", 1)]
    # V over all three = (3+1+0)/9; one vote per family = mean((3+1)/2, 0)/3; dropping X -> 0, dropping Y -> 4/6
    row = robustness.rows(toy)[0]
    assert row["v_all"] == 0.444 and row["v_one_vote_per_family"] == 0.333
    assert (row["v_min_leave_one_family_out"], row["v_max_leave_one_family_out"]) == (0.0, 0.667)
