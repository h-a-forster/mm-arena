"""Build the README figures from a run directory.

    uv run python scripts/figures.py results/core-v1 docs/figures

Writes leaderboard, spread (edge vs quote width), cost (edge vs list price and latency, with the
Pareto frontier), variance (realized vs expected P&L) and one example episode per LLM agent.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from matplotlib.colors import to_rgba

from mmarena.metrics import _step_usage, load_episodes
from mmarena.plots import (
    DPI,
    GRID,
    INK,
    INK_2,
    MUTED,
    SERIES_1,
    SERIES_2,
    SURFACE,
    _figure,
    _title,
    plot_episode,
    plot_leaderboard,
    plot_variance,
    save,
)
from mmarena.pricing import list_cost
from mmarena.report import build_report, is_llm, load_run, split_replicate

BASELINES = {
    "bayes",
    "bayes-noflow",
    "bayes-mean",
    "bayes-lookahead",
    "glosten-milgrom",
    "static",
    "random",
}
EFFORTS = ("low", "medium", "high")
# Label placement for the spread chart: (dx, dy in points, horizontal alignment).
LABEL_OFFSETS = {
    "opus 5.5@high": (-16, -6, "right"),
    "opus 5.5@low": (-24, 18, "right"),
    "fable 5.1@low": (24, -22, "left"),
    "haiku 5.5@high": (16, -26, "left"),
    "opus 5.5@medium": (-24, 20, "right"),
    "fable 5.1@high": (-6, 22, "right"),
    "fable 5.2@low": (-10, 30, "right"),
    "bayes": (-14, 14, "right"),
    "bayes-lookahead": (20, 12, "left"),
    "bayes-mean": (20, -22, "left"),
    "sonnet 5.5@high": (22, -22, "left"),
    "bayes-noflow": (20, 10, "left"),
    "glosten-milgrom": (0, -14, "center"),
    "haiku 5.5@low": (8, -12, "left"),
}


def short(name: str) -> str:
    """Display name: ``claude-cli:claude-fable-5-2@low#r2`` -> ``fable 5.2@low r2``."""
    out = re.sub(r"-(\d+)-(\d+)(?=@|#|$)", r" \1.\2", name.replace("claude-cli:claude-", ""))
    return re.sub(r"#r(\d+)$", r" r\1", out)


def is_baseline(name: str) -> bool:
    return name in BASELINES or not is_llm(name)


def file_tag(name: str) -> str:
    """Short, file-name-safe tag (model version kept): no spaces, '@', '#' or ':'."""
    tag = short(name).replace("@", "-").replace(" ", "-")
    return re.sub(r"[^A-Za-z0-9._-]", "", tag)


def plot_spread(report, path: Path) -> None:
    """Edge captured against quote width relative to the Bayes quote, one point per agent."""
    fig, (ax,) = _figure(7.5, 4.6)
    for row in report.leaderboard:
        name = row["agent"]
        ratio = row["width_sd"] / row["bayes_width_sd"]
        edge = row["edge_captured"]
        llm = not is_baseline(name)
        ax.scatter(
            ratio,
            edge,
            s=70 if llm else 45,
            color=SERIES_1 if llm else MUTED,
            zorder=3,
            edgecolor="white",
            linewidth=0.8,
        )
        dx, dy, ha = LABEL_OFFSETS.get(short(name), (7, 4, "left"))
        ax.annotate(
            short(name),
            (ratio, edge),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=9,
            color=INK if llm else INK_2,
            ha=ha,
            arrowprops={
                "arrowstyle": "-",
                "color": MUTED,
                "linewidth": 0.7,
                "shrinkA": 1,
                "shrinkB": 4,
            }
            if max(abs(dx), abs(dy)) > 12
            else None,
        )
    ax.set_xlim(0.2, 1.22)
    ax.set_ylim(-90, 128)
    ax.axhline(0, color=INK_2, linewidth=0.8)
    ax.axvline(1, color=SERIES_2, linewidth=1, linestyle="--")
    ax.text(1.0, ax.get_ylim()[0], " Bayes width", color=SERIES_2, fontsize=8.5, va="bottom")
    ax.set_xlabel("quote width / Bayes quote width (same states)")
    ax.set_ylabel("edge captured, % of Bayes")
    ax.grid(True, color=GRID, linewidth=0.6)
    _title(
        fig,
        "Edge tracks quote width",
        "Most setups quote far too narrow at low effort. High effort: centring costs nearly as "
        "much as width",
    )
    save(fig, path)


# One series per model version: a newer version of a model is a different model.
MODEL_COLORS = {
    "haiku 5.5": "#3a9e6f",
    "sonnet 5.5": "#7a5cc7",
    "opus 5.5": SERIES_1,
    "fable 5.1": SERIES_2,
    "fable 5.2": "#a32d2d",
}
FALLBACK_COLORS = (
    "#2a7f8e",
    "#c97a2b",
    "#6b8e23",
    "#b04a7f",
    "#4a6fa5",
    "#8c564b",
    "#5c7a7a",
    "#9e7b2f",
)
# Label placement for the cost chart, per panel: (dx, dy in points, horizontal alignment).
COST_OFFSETS = {
    "usd_1k": {
        "opus 5.5 medium": (12, -14, "left"),
        "sonnet 5.5 high": (-9, 5, "right"),
        "opus 5.5 low": (8, -14, "left"),
        "opus 5.5 high": (8, -14, "left"),
    },
    "sec": {
        "opus 5.5 low": (4, 10, "left"),
        "opus 5.5 medium": (-10, 10, "right"),
        "sonnet 5.5 high": (26, -26, "left"),
        "fable 5.1 low": (10, -14, "left"),
    },
}


def model_of(name: str) -> str:
    """Model and version of an LLM agent, e.g. ``fable 5.2`` or ``openai:qwen3-14b-q4km``."""
    return short(name).partition("@")[0]


def model_colors(models: Sequence[str]) -> dict[str, str]:
    """Color per model: ``MODEL_COLORS`` for known setups, deterministic fallbacks for others."""
    colors: dict[str, str] = {}
    extra = 0
    for model in models:
        if model in colors:
            continue
        if model in MODEL_COLORS:
            colors[model] = MODEL_COLORS[model]
        else:
            colors[model] = FALLBACK_COLORS[extra % len(FALLBACK_COLORS)]
            extra += 1
    return colors


def llm_costs(report, traces) -> list[dict]:
    """Per LLM setup: edge captured, list-price USD per 1,000 quotes, mean seconds per quote.

    Rows are the leaderboard (primary) setups. Cost and latency pool every run of the setup
    (primary and ``#rN`` replicates). Edge is the pooled edge when the report has one for the
    setup (several runs), else the primary run's edge.
    """
    pooled = {s["setup"]: s["pooled"] for s in (report.replicates or {}).get("setups", [])}
    rows = []
    for row in report.leaderboard:
        name = row["agent"]
        if is_baseline(name):
            continue
        runs = [n for n in traces if split_replicate(n)[0] == name]
        steps = [s for n in runs for t in traces[n] if t["status"] == "ok" for s in t["steps"]]
        lat = [(s.get("info") or {}).get("provider_latency_s") for s in steps]
        lat = [x for x in lat if isinstance(x, (int, float))]
        ttl = "1h" if name.startswith("claude-cli:") else "5m"
        cost = cost5 = 0.0
        for s in steps:
            info = s.get("info") or {}
            cost += _step_usage(info, ttl)[1] or 0.0
            usage = info.get("usage")
            five = None
            if isinstance(usage, dict):
                five = list_cost(info.get("model"), {**usage, "cache_write_1h_tokens": 0})
            cost5 += five if five is not None else (_step_usage(info, ttl)[1] or 0.0)
        effort = short(name).partition("@")[2]
        rows.append(
            {
                "name": name,
                "model": model_of(name),
                "effort": effort,
                "runs": len(runs),
                "edge": pooled[name]["edge_captured"] if name in pooled else row["edge_captured"],
                "pooled_edge": name in pooled,
                "usd_1k": 1000 * cost / len(steps),
                "usd_1k_5m": 1000 * cost5 / len(steps),
                "sec": float(np.mean(lat)) if lat else float("nan"),
            }
        )
    return rows


def pareto(rows: list[dict], key: str) -> list[dict]:
    """Setups that no other setup beats on both edge and ``key`` (lower is better)."""
    out, best = [], -np.inf
    for r in sorted(rows, key=lambda r: (r[key], -r["edge"])):
        if r["edge"] > best:
            out.append(r)
            best = r["edge"]
    return out


def plot_cost(rows: list[dict], static_edge: float, path: Path) -> None:
    """Edge captured against list price and against latency, with the Pareto frontier."""
    fig, axes = _figure(11, 4.8, ncols=2)
    panels = (
        ("usd_1k", "USD per 1,000 quotes at API list prices (log)"),
        ("sec", "seconds per quote (mean model latency)"),
    )
    present = {r["model"] for r in rows}
    ordered_models = [m for m in MODEL_COLORS if m in present] + sorted(present - set(MODEL_COLORS))
    colors = model_colors(ordered_models)
    for ax, (key, xlabel) in zip(axes, panels, strict=True):
        panel_rows = [r for r in rows if np.isfinite(r[key]) and (key != "usd_1k" or r[key] > 0)]
        front = pareto(panel_rows, key)
        xs = [r[key] for r in front]
        ys = [r["edge"] for r in front]
        if xs:
            ax.plot(
                xs, ys, drawstyle="steps-post", color=INK_2, linewidth=1, linestyle="--", zorder=2
            )
        for model in ordered_models:
            color = colors[model]
            pts = sorted(
                (r for r in panel_rows if r["model"] == model),
                key=lambda r: EFFORTS.index(r["effort"]) if r["effort"] in EFFORTS else 9,
            )
            if not pts:
                continue
            ax.plot([r[key] for r in pts], [r["edge"] for r in pts], color=color, alpha=0.5, lw=1.2)
            for r in pts:
                fill = {"low": SURFACE, "medium": to_rgba(color, 0.45)}.get(r["effort"], color)
                ax.scatter(
                    r[key],
                    r["edge"],
                    s=70,
                    facecolor=fill,
                    edgecolor=color,
                    linewidth=1.6,
                    zorder=3,
                )
                label = f"{model} {r['effort']}".strip()
                dx, dy, ha = COST_OFFSETS[key].get(label, (7, 4, "left"))
                ax.annotate(
                    label,
                    (r[key], r["edge"]),
                    xytext=(dx, dy),
                    textcoords="offset points",
                    fontsize=8.5,
                    color=INK,
                    ha=ha,
                    weight="bold" if r in front else "normal",
                    arrowprops={
                        "arrowstyle": "-",
                        "color": MUTED,
                        "linewidth": 0.7,
                        "shrinkA": 1,
                        "shrinkB": 5,
                    }
                    if max(abs(dx), abs(dy)) > 9
                    else None,
                )
        for y, text in ((100, "bayes"), (static_edge, "static (no model)")):
            ax.axhline(y, color=MUTED, linewidth=0.8, linestyle=":")
            ax.text(
                0.01,
                y,
                text,
                transform=ax.get_yaxis_transform(),
                color=MUTED,
                fontsize=8,
                va="bottom",
            )
        ax.axhline(0, color=INK_2, linewidth=0.8)
        if key == "usd_1k":
            ax.set_xscale("log")
            ticks = [1, 3, 10, 30, 100]
            ax.set_xticks(ticks, [f"${t}" for t in ticks])
            ax.minorticks_off()
        if key == "sec":
            ax.set_xlim(8.5, None)
        ax.set_ylim(-8, 106)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("edge captured, % of Bayes")
    _title(
        fig,
        "What the edge costs",
        "Hollow: low effort, half-filled: medium, filled: high. "
        "Dashed: Pareto frontier (bold labels). Latency through claude -p.",
    )
    save(fig, path)


def replicate_note(report) -> str:
    """Which replicate runs the effort figure shows as dots, e.g. ``opus high r2/r3``."""
    parts = []
    for st in (report.replicates or {}).get("setups", []):
        extra = [r["run"] for r in st["runs"] if r["run"] >= 2]
        if not extra:
            continue
        model, _, effort = short(st["setup"]).partition("@")
        parts.append(f"{model} {effort} " + "/".join(f"r{n}" for n in extra))
    return f"small dots: replicate runs ({', '.join(parts)})" if parts else ""


def plot_effort(report, path: Path) -> None:
    """Edge captured against reasoning effort, one line per model, replicate runs as small dots."""
    fig, (ax,) = _figure(7.5, 4.6)
    pos = {e: i for i, e in enumerate(EFFORTS)}
    rows = {r["agent"]: r for r in report.leaderboard}
    reps = {s["setup"]: s["runs"] for s in (report.replicates or {}).get("setups", [])}
    present = {
        model_of(name)
        for name in rows
        if not is_baseline(name) and short(name).partition("@")[2] in pos
    }
    models = list(MODEL_COLORS) + sorted(present - set(MODEL_COLORS))
    colors = model_colors(models)
    for k, model in enumerate(models):
        color = colors[model]
        pts = []
        for name, row in rows.items():
            effort = short(name).partition("@")[2]
            if is_baseline(name) or model_of(name) != model or effort not in pos:
                continue
            pts.append((pos[effort], row, name))
        pts.sort(key=lambda p: p[0])
        if not pts:
            continue
        shift = (k - (len(models) - 1) / 2) * 0.05
        xs = [p[0] + shift for p in pts]
        ys = [p[1]["edge_captured"] for p in pts]
        err = [
            [p[1]["edge_captured"] - p[1]["edge_lo"] for p in pts],
            [p[1]["edge_hi"] - p[1]["edge_captured"] for p in pts],
        ]
        # Solid between adjacent measured levels; dashed across a level with no run, which is
        # a gap in the data, not an interpolated measurement.
        for i in range(len(pts) - 1):
            ls = "-" if pts[i + 1][0] - pts[i][0] == 1 else (0, (3, 3))
            ax.plot(xs[i : i + 2], ys[i : i + 2], color=color, alpha=0.5, lw=1.2, ls=ls, zorder=2)
        ax.errorbar(
            xs, ys, yerr=err, fmt="o", color=color, ms=7, capsize=3, lw=1.3, zorder=3,
            label=model,
        )  # fmt: skip
        for x, (_, _, name) in zip(xs, pts, strict=True):
            side = -1 if k < len(models) / 2 else 1
            extra = [r for r in reps.get(name, []) if r["run"] >= 2]
            for j, r in enumerate(extra):
                ax.scatter(
                    x + side * (0.10 + 0.04 * j), r["edge_captured"], s=28, color=color, alpha=0.85,
                    edgecolor="white", linewidth=0.6, zorder=4,
                )  # fmt: skip
    ax.axhline(0, color=INK_2, linewidth=0.8)
    ax.set_xticks(range(len(EFFORTS)), EFFORTS)
    ax.set_xlim(-0.4, len(EFFORTS) - 0.6)
    ax.set_xlabel("reasoning effort")
    ax.set_ylabel("edge captured, % of Bayes")
    ax.legend(
        frameon=False, fontsize=8.5, loc="best",
        title="line: primary run, bars: 95% CI\ndashed: no run at the skipped level",
    )  # fmt: skip
    ax.legend_.get_title().set_fontsize(7.5)
    # The replicate list grows with every run, so it gets its own line instead of running off
    # the right edge.
    note = replicate_note(report)
    sub = "Primary runs with 95% bootstrap intervals" + (f";\n{note}" if note else "")
    _title(fig, "Edge rises with reasoning effort", sub)
    save(fig, path)


def main(run_dir: str, out_dir: str) -> None:
    from mmarena.session_report import is_session_run

    if is_session_run(run_dir):
        sys.exit(f"{run_dir} holds session traces; these figures are for core-v1 runs")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    report = build_report(run_dir, write=False)
    save(plot_leaderboard(report), out / "leaderboard")
    plot_spread(report, out / "spread")
    plot_effort(report, out / "effort")
    traces = load_run(run_dir)
    costs = llm_costs(report, traces)
    if costs:
        static = next((r["edge_captured"] for r in report.leaderboard if r["agent"] == "static"), 0)
        plot_cost(costs, static, out / "cost")
        print(
            "Cost and latency pool all runs of a setup; edge is pooled where runs > 1 (marked *), "
            "else the primary run's."
        )
        head = f"{'setup':18s} {'runs':>4s} {'edge':>7s}  {'USD/1k':>8s}"
        print(f"{head} {'USD/1k (5-min writes)':>22s}  {'s/quote':>7s}")
        for r in sorted(costs, key=lambda r: r["usd_1k"]):
            edge = f"{r['edge']:6.1f}" + ("*" if r["pooled_edge"] else " ")
            print(
                f"{short(r['name']):18s} {r['runs']:4d} {edge}  ${r['usd_1k']:7.2f} "
                f"{'$' + format(r['usd_1k_5m'], '.2f'):>22s}  {r['sec']:7.1f}"
            )
    agents = load_episodes(traces)
    llms = [r["agent"] for r in report.leaderboard if not is_baseline(r["agent"])]
    if len(llms) >= 2:
        # The two best LLM runs: close in skill, so the estimator choice matters most.
        a, b = llms[0], llms[1]
        fig = plot_variance(agents, a, b)
        fig.texts[0].set_text(f"Realized vs expected P&L: {short(a)} minus {short(b)}")
        save(fig, out / "variance")
    for name in llms:
        # The episode where the agent's expected P&L falls furthest below Bayes on its own path.
        eps = [t for t in traces[name] if t["status"] == "ok" and t["game"]["variant"] == "classic"]
        worst = min(eps, key=lambda t: (t["xpnl"] - t["bayes_xpnl_local"]) / t["game"]["prior_std"])
        tag = file_tag(name)
        # PNG only: the README embeds the PNGs, and the SVGs would be untracked clutter.
        plot_episode(worst).savefig(out / f"episode-{tag}.png", dpi=DPI, facecolor=SURFACE)
    print(f"wrote figures to {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2])
