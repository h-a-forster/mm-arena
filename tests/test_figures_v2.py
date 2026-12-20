"""Tests for session-suite comparison figures (``scripts/figures_v2.py``)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from mmarena.cli import main

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def _figures_v2():
    spec = importlib.util.spec_from_file_location("figures_v2", SCRIPTS / "figures_v2.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_short_v2_formats_claude_and_agy_names() -> None:
    mod = _figures_v2()
    assert mod.short_v2("claude-cli:claude-fable-5-2@high") == "fable 5.2@high"
    assert mod.short_v2("claude-cli:claude-opus-5-5@high#r2") == "opus 5.5@high r2"
    assert mod.short_v2("agy-cli:gemini-4-neon-high") == "gemini 4 neon@high"
    assert mod.short_v2("agy-cli:gemini-4-neon-medium") == "gemini 4 neon@medium"
    assert mod.short_v2("agy-cli:gemini-4-hydrogen-high") == "gemini 4 hydrogen@high"
    assert mod.short_v2("agy-cli:gemini-4-carbon-medium") == "gemini 4 carbon@medium"
    assert mod.short_v2("agy-cli:gemini-helium-high") == "gemini helium@high"
    assert mod.short_v2("openai:qwen4-35b-a3b-iq4xs") == "qwen4-35b-a3b-iq4xs"
    assert mod.short_v2("bayes-lookahead") == "bayes-lookahead"


def test_figures_v2_refuses_v1_run(tmp_path: Path) -> None:
    pytest.importorskip("matplotlib")
    run_dir = tmp_path / "v1"
    assert main(["run", "--agent", "static", "--suite", "smoke", "--out", str(run_dir)]) == 0
    with pytest.raises(SystemExit, match="does not hold session traces"):
        _figures_v2().main(str(run_dir), str(tmp_path / "out"))


def test_figures_v2_writes_session_charts(tmp_path: Path) -> None:
    pytest.importorskip("matplotlib")
    run_dir = tmp_path / "v2"
    out_dir = tmp_path / "figs"
    assert main(["run", "--agent", "oracle", "--suite", "smoke-v2", "--out", str(run_dir)]) == 0
    assert main(["run", "--agent", "bayes", "--suite", "smoke-v2", "--out", str(run_dir)]) == 0
    assert main(["run", "--agent", "static", "--suite", "smoke-v2", "--out", str(run_dir)]) == 0
    assert (
        main(
            [
                "run",
                "--agent",
                'scripted:{"bid": 10, "ask": 20}',
                "--name",
                "agy-cli:gemini-4-hydrogen-high",
                "--suite",
                "smoke-v2",
                "--out",
                str(run_dir),
            ]
        )
        == 0
    )
    _figures_v2().main(str(run_dir), str(out_dir))
    for stem in ("leaderboard", "tiers", "pareto", "learning", "shortfall"):
        assert (out_dir / f"{stem}.png").exists()
        assert (out_dir / f"{stem}.svg").exists()
