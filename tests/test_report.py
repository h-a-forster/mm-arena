"""Report building and plots on a small run directory."""

from __future__ import annotations

import csv
import importlib.util
import json
from pathlib import Path

import pytest

from mmarena.agents.baselines import BASELINES
from mmarena.report import build_report
from mmarena.runner import run_suite
from mmarena.suite import Block, Suite

SUITE = Suite(
    name="tiny",
    description="",
    episodes=2,
    blocks=(
        Block("dice", "classic", 1, 1000),
        Block("dice", "perturbed", 2, 5000),
        Block("coin", "perturbed", 2, 8000),
        Block("urn", "classic", 1, 1400),
    ),
)
AGENTS = ("bayes", "bayes-noflow", "static", "random")
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("run")
    for name in AGENTS:
        run_suite(SUITE, BASELINES[name], d / f"{name}.jsonl", resume=False)
    return d


def test_build_report_writes_files(run_dir):
    r = build_report(run_dir, n_boot=200)
    for f in ("summary.json", "leaderboard.csv", "REPORT.md", "bayes.jsonl"):
        assert b"\r\n" not in (run_dir / f).read_bytes()  # LF on every OS
    by = {row["agent"]: row for row in r.leaderboard}
    assert set(by) == set(AGENTS)
    assert by["bayes"]["edge_captured"] == pytest.approx(100.0)
    assert by["bayes"]["rank"] == 1
    assert by["random"]["edge_captured"] < by["static"]["edge_captured"] < 100
    assert r.reference_generated == 0
    assert len(r.pairwise) == 6
    assert all(p["p_holm"] >= p["p_value"] for p in r.pairwise)
    assert r.variance["top_llm_pair"] is None  # baselines only

    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    assert summary["leaderboard"][0]["agent"] == "bayes"
    rows = list(csv.DictReader((run_dir / "leaderboard.csv").open(encoding="utf-8")))
    assert [row["agent"] for row in rows] == [row["agent"] for row in r.leaderboard]
    md = (run_dir / "REPORT.md").read_text(encoding="utf-8")
    for heading in ("## Leaderboard", "## By family and variant", "## Pairwise vs `bayes`"):
        assert heading in md


def test_report_is_deterministic(run_dir, tmp_path):
    a = build_report(run_dir, out_dir=tmp_path / "a", n_boot=100, seed=7)
    b = build_report(run_dir, out_dir=tmp_path / "b", n_boot=100, seed=7)
    assert (tmp_path / "a" / "summary.json").read_text() == (
        tmp_path / "b" / "summary.json"
    ).read_text()
    assert a.leaderboard[0]["edge_lo"] == b.leaderboard[0]["edge_lo"]


def test_report_without_reference_file(run_dir, tmp_path):
    sub = tmp_path / "noref"
    sub.mkdir()
    for name in ("static", "random"):
        (sub / f"{name}.jsonl").write_bytes((run_dir / f"{name}.jsonl").read_bytes())
    full = {row["agent"]: row for row in build_report(run_dir, write=False, n_boot=50).leaderboard}
    r = build_report(sub, n_boot=50)
    assert r.reference_generated == SUITE.episodes * sum(b.games for b in SUITE.blocks)
    for row in r.leaderboard:
        assert row["edge_captured"] == pytest.approx(full[row["agent"]]["edge_captured"])


def test_error_episodes_are_excluded(run_dir, tmp_path):
    sub = tmp_path / "err"
    sub.mkdir()
    lines = (run_dir / "static.jsonl").read_text(encoding="utf-8").splitlines()
    bad = json.loads(lines[0])
    bad.update(status="error", error="infra: test", game={**bad["game"], "id": "dice-missing"})
    (sub / "static.jsonl").write_text("\n".join([*lines, json.dumps(bad)]) + "\n", encoding="utf-8")
    (sub / "bayes.jsonl").write_bytes((run_dir / "bayes.jsonl").read_bytes())
    r = build_report(sub, n_boot=50)
    row = next(x for x in r.leaderboard if x["agent"] == "static")
    assert row["n_error"] == 1
    assert row["episodes"] == len(lines)
    assert "Episodes excluded" in (sub / "REPORT.md").read_text(encoding="utf-8")


def test_plots_render(run_dir, tmp_path):
    pytest.importorskip("matplotlib")
    from mmarena.plots import plot_run

    paths = plot_run(run_dir, tmp_path / "plots", pair=("bayes", "static"))
    assert len(paths) == 4
    for p in paths:
        assert p.exists() and p.stat().st_size > 0
        assert p.with_suffix(".svg").exists()


def test_rebuild_check_catches_edits_and_replay_mismatches(run_dir, tmp_path):
    spec = importlib.util.spec_from_file_location("readme_numbers", SCRIPTS / "readme_numbers.py")
    readme_numbers = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(readme_numbers)
    for name in ("bayes", "static"):
        (tmp_path / f"{name}.jsonl").write_bytes((run_dir / f"{name}.jsonl").read_bytes())
    build_report(tmp_path)
    assert readme_numbers.check_report(str(tmp_path)) == []

    board = tmp_path / "leaderboard.csv"
    board.write_text(board.read_text(encoding="utf-8").replace(",100.0,", ",100.1,", 1))
    assert readme_numbers.check_report(str(tmp_path))[0].startswith("leaderboard.csv")

    # A trace whose recorded step value no longer replays, with a report rebuilt to match it.
    trace = tmp_path / "static.jsonl"
    lines = trace.read_text(encoding="utf-8").splitlines()
    first = json.loads(lines[0])
    first["steps"][0]["ev"] += 1.0
    trace.write_text("\n".join([json.dumps(first), *lines[1:]]) + "\n", encoding="utf-8")
    build_report(tmp_path)
    assert readme_numbers.check_report(str(tmp_path)) == ["replay mismatches {'static': 1}"]


def test_figures_fallback_colors_for_open_weight_models(run_dir, tmp_path):
    pytest.importorskip("matplotlib")
    spec = importlib.util.spec_from_file_location("figures", SCRIPTS / "figures.py")
    figures = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(figures)

    assert figures.model_of("openai:qwen3-14b-q4km") == "openai:qwen3-14b-q4km"
    assert figures.model_of("agy-cli:gemini-4-neon@high") == "agy-cli:gemini-4-neon"
    colors = figures.model_colors(
        ["opus 5.5", "openai:qwen3-14b-q4km", "agy-cli:gemini-4-neon", "opus 5.5"]
    )
    assert colors["opus 5.5"] == figures.MODEL_COLORS["opus 5.5"]
    assert colors["openai:qwen3-14b-q4km"] == figures.FALLBACK_COLORS[0]
    assert colors["agy-cli:gemini-4-neon"] == figures.FALLBACK_COLORS[1]

    # Build a small run containing bayes + an open-weight-style LLM trace with zero list cost.
    sub = tmp_path / "open_weight_run"
    sub.mkdir()
    (sub / "bayes.jsonl").write_bytes((run_dir / "bayes.jsonl").read_bytes())
    raw_lines = (run_dir / "static.jsonl").read_text(encoding="utf-8").splitlines()
    ow_lines = []
    for line in raw_lines:
        tr = json.loads(line)
        tr["agent"] = "openai:qwen3-14b-q4km@high"
        for s in tr["steps"]:
            s["info"] = {
                "model": "qwen3-14b-q4km",
                "usage": {"input_tokens": 500, "output_tokens": 900},
                "cost_usd": None,
                "provider_latency_s": 12.0,
            }
        ow_lines.append(json.dumps(tr))
    (sub / "openai_qwen3-14b-q4km@high.jsonl").write_text(
        "\n".join(ow_lines) + "\n", encoding="utf-8"
    )
    out = tmp_path / "figs"
    figures.main(str(sub), str(out))
    for stem in ("leaderboard", "spread", "effort", "cost"):
        assert (out / f"{stem}.png").exists() and (out / f"{stem}.png").stat().st_size > 0
