"""Build comparison figures for a session-suite run directory (``core-v2``, ``pilot-v2``).

    uv run python scripts/figures_v2.py results/core-v2 docs/figures/core-v2

Writes ``leaderboard``, ``tiers`` (open vs mixed), ``pareto`` (2-panel score vs output tokens/quote
and score vs median latency/quote with explicit Pareto frontier envelopes), ``learning`` (score vs
learning response and latency), and ``shortfall`` (pricing vs information breakdown) as PNG and SVG.
"""

from __future__ import annotations

import math
import re
import sys
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from mmarena.plots import (
    BAND,
    INK,
    INK_2,
    MUTED,
    SERIES_1,
    SERIES_2,
    SURFACE,
    _figure,
    _panel_title,
    _title,
)
from mmarena.report import split_replicate
from mmarena.runner import read_traces
from mmarena.session_metrics import select_ok
from mmarena.session_report import build_session_report, is_session_run

DPI_V2 = 300


def _save_v2(fig: Any, path: Path) -> list[Path]:
    """Write ``path.png`` at 300 DPI and deterministic ``path.svg``."""
    import matplotlib

    path = Path(path)
    if path.suffix in (".png", ".svg"):
        path = path.with_suffix("")
    path.parent.mkdir(parents=True, exist_ok=True)
    out = []
    for ext in ("png", "svg"):
        p = path.with_suffix(f".{ext}")
        meta = {"Date": None} if ext == "svg" else None
        with matplotlib.rc_context({"svg.hashsalt": "mm-arena"}):
            fig.savefig(p, dpi=DPI_V2, facecolor=SURFACE, metadata=meta)
        out.append(p)
    return out


def _header(fig: Any, title: str, subtitle: str) -> None:
    """Place a figure-level title and subtitle cleanly above multi-panel plots."""
    fig.suptitle(title, x=0.015, y=0.985, ha="left", fontsize=11.5, color=INK, fontweight="bold")
    fig.text(0.015, 0.928, subtitle, ha="left", va="top", fontsize=8.5, color=INK_2)
    fig.get_layout_engine().set(rect=(0.0, 0.0, 1.0, 0.89))


def _data_to_norm(ax: Any, x: float, y: float) -> tuple[float, float]:
    """Map data coordinates to normalized axes [0, 1] coordinates (handles log axes)."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    if ax.get_xscale() == "log":
        ux = (math.log10(x) - math.log10(x0)) / (math.log10(x1) - math.log10(x0))
    else:
        ux = (x - x0) / (x1 - x0)
    if ax.get_yscale() == "log":
        uy = (math.log10(y) - math.log10(y0)) / (math.log10(y1) - math.log10(y0))
    else:
        uy = (y - y0) / (y1 - y0)
    return ux, uy


def _boxes_overlap(
    a: tuple[float, float, float, float], b: tuple[float, float, float, float]
) -> bool:
    return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])


def _place_labels(
    ax: Any,
    items: Sequence[Mapping[str, Any]],
    reserved: Sequence[tuple[float, float, float, float]] = (),
    fontsize: float = 7.8,
) -> None:
    """Deterministically place scatter labels without box overlaps, adding leader lines if moved."""
    if not items:
        return
    # Approximate character width & line height in normalized axes coordinates.
    bbox = ax.get_position()
    fig_w, fig_h = ax.figure.get_size_inches()
    ax_w = max(bbox.width * fig_w, 3.0)
    ax_h = max(bbox.height * fig_h, 3.0)
    char_w = (fontsize * 0.60 / 72.0) / ax_w
    line_h = (fontsize * 1.65 / 72.0) / ax_h
    pad_x = 0.012
    pad_y = 0.010

    occupied: list[tuple[float, float, float, float]] = list(reserved)
    pts_norm = [_data_to_norm(ax, it["x"], it["y"]) for it in items]
    # Reserve exclusion zones around every scatter point so labels never sit on markers.
    dot_r_x = 0.020
    dot_r_y = 0.024
    dot_boxes = [(ux - dot_r_x, uy - dot_r_y, ux + dot_r_x, uy + dot_r_y) for ux, uy in pts_norm]

    # Candidate offsets in normalized axes coordinates: (dux, duy, ha).
    # Close offsets clear both the point's own dot and horizontal dashed Pareto segments.
    candidates: list[tuple[float, float, str]] = [
        (0.026, 0.022, "left"),
        (-0.026, 0.022, "right"),
        (0.026, -0.028, "left"),
        (-0.026, -0.028, "right"),
        (0.0, 0.044, "center"),
        (0.0, -0.046, "center"),
        (0.015, -0.052, "right"),
        (-0.015, -0.052, "left"),
        (0.015, 0.052, "right"),
        (-0.015, 0.052, "left"),
    ]
    for ring in (0.062, 0.102, 0.148, 0.198, 0.252, 0.312):
        for dy in (0.024, -0.032, 0.065, -0.068, 0.110, -0.112, 0.155, -0.158, 0.200, -0.202):
            candidates.append((ring, dy, "left"))
            candidates.append((-ring, dy, "right"))
        candidates.append((0.0, ring, "center"))
        candidates.append((0.0, -ring, "center"))
        candidates.append((0.015, -ring, "right"))
        candidates.append((0.015, ring, "right"))
        candidates.append((-0.015, -ring, "left"))
        candidates.append((-0.015, ring, "left"))

    # Place highest-priority (e.g. Pareto front) and highest-y items first.
    order = sorted(
        range(len(items)),
        key=lambda i: (not items[i].get("priority", False), -pts_norm[i][1], pts_norm[i][0]),
    )

    for idx in order:
        it = items[idx]
        ux, uy = pts_norm[idx]
        text = str(it["text"])
        w = len(text) * char_w + 2 * pad_x
        h = line_h + pad_y

        best: tuple[float, float, str, tuple[float, float, float, float]] | None = None
        best_penalty = math.inf
        # Pass 1: strictly avoid both occupied label boxes AND all marker discs.
        for dux, duy, ha in candidates:
            tx = ux + dux
            ty = uy + duy
            if ha == "left":
                bx0, bx1 = tx, tx + w
            elif ha == "right":
                bx0, bx1 = tx - w, tx
            else:
                bx0, bx1 = tx - w / 2, tx + w / 2
            by0, by1 = ty - h / 2, ty + h / 2
            if bx0 < 0.01 or bx1 > 0.99 or by0 < 0.02 or by1 > 0.98:
                continue
            box = (bx0, by0, bx1, by1)
            if any(_boxes_overlap(box, o) for o in occupied):
                continue
            if any(_boxes_overlap(box, db) for db in dot_boxes):
                continue
            dist = math.hypot(dux, duy)
            if dist < best_penalty:
                best_penalty = dist
                best = (tx, ty, ha, box)
                if dist <= 0.045:
                    break

        if best is None:
            # Pass 2: allow dot overlap only if strictly unavoidable, minimizing hits + distance.
            for dux, duy, ha in candidates:
                tx, ty = ux + dux, uy + duy
                if ha == "left":
                    bx0, bx1 = tx, tx + w
                elif ha == "right":
                    bx0, bx1 = tx - w, tx
                else:
                    bx0, bx1 = tx - w / 2, tx + w / 2
                by0, by1 = ty - h / 2, ty + h / 2
                if bx0 < 0.005 or bx1 > 0.995 or by0 < 0.01 or by1 > 0.99:
                    continue
                box = (bx0, by0, bx1, by1)
                lbl_hits = sum(1 for o in occupied if _boxes_overlap(box, o))
                dot_hits = sum(1 for db in dot_boxes if _boxes_overlap(box, db))
                penalty = lbl_hits * 10.0 + dot_hits * 2.0 + math.hypot(dux, duy)
                if penalty < best_penalty:
                    best_penalty = penalty
                    best = (tx, ty, ha, box)

        assert best is not None
        tx, ty, ha, box = best
        occupied.append(box)
        dist = math.hypot(tx - ux, ty - uy)
        arrow = (
            {
                "arrowstyle": "-",
                "color": MUTED,
                "lw": 0.7,
                "alpha": 0.75,
                "shrinkA": 2,
                "shrinkB": 4,
            }
            if dist > 0.042
            else None
        )
        ax.annotate(
            text,
            xy=(ux, uy),
            xycoords="axes fraction",
            xytext=(tx, ty),
            textcoords="axes fraction",
            ha=ha,
            va="center",
            fontsize=fontsize,
            fontweight="bold" if it.get("bold") else "normal",
            color=it.get("color", INK),
            arrowprops=arrow,
            zorder=7,
        )


KEY_BASELINES = (
    "oracle",
    "bayes-lookahead",
    "bayes",
    "bayes-nolearn",
    "bayes-mean",
    "static",
)

MODEL_COLORS: dict[str, str] = {
    "fable 5.2": "#a32d2d",
    "fable 5.1": SERIES_2,
    "opus 5.5": SERIES_1,
    "sonnet 5.5": "#7a5cc7",
    "haiku 5.5": "#3a9e6f",
    "gemini 4 neon": "#d97706",
    "gemini 4 hydrogen": "#0d9488",
    "gemini 4 carbon": "#b04a7f",
    "gemini helium": "#1e3a8a",
}
FALLBACK_COLORS = (
    "#2a7f8e",
    "#c97a2b",
    "#6b8e23",
    "#4a6fa5",
    "#8c564b",
    "#5c7a7a",
)


def short_v2(name: str) -> str:
    """Short readable label for a session-suite agent name."""
    s = name
    if s.startswith("claude-cli:claude-"):
        s = s.removeprefix("claude-cli:claude-")
        s = re.sub(r"-(\d+)-(\d+)(?=@|#|$)", r" \1.\2", s)
    elif s.startswith("agy-cli:"):
        s = s.removeprefix("agy-cli:")
        m = re.match(r"^gemini-(\d+)-([a-z]+)-(low|medium|high|xhigh|max)(#r\d+)?$", s)
        if m:
            ver, tier, eff, rep = m.groups()
            s = f"gemini {ver} {tier}@{eff}{rep or ''}"
        else:
            m2 = re.match(r"^gemini-([a-z]+)-(low|medium|high|xhigh|max)(#r\d+)?$", s)
            if m2:
                tier, eff, rep = m2.groups()
                s = f"gemini {tier}@{eff}{rep or ''}"
    elif s.startswith("openai:"):
        s = s.removeprefix("openai:")
    return re.sub(r"#r(\d+)$", r" r\1", s)


def model_family(name: str) -> str:
    """Model family without effort or replicate tag."""
    return short_v2(split_replicate(name)[0]).partition("@")[0]


def color_for(name: str, extra_map: dict[str, str]) -> str:
    fam = model_family(name)
    if fam in MODEL_COLORS:
        return MODEL_COLORS[fam]
    if fam not in extra_map:
        extra_map[fam] = FALLBACK_COLORS[len(extra_map) % len(FALLBACK_COLORS)]
    return extra_map[fam]


def _load_step_stats(run_dir: Path) -> dict[str, dict[str, float]]:
    """Mean latency (s/quote), output tokens/quote, and thinking tokens/quote per setup."""
    traces = []
    for path in sorted(run_dir.glob("*.jsonl")):
        traces += read_traces(path)
    by_setup: dict[str, list[dict[str, Any]]] = {}
    for t in select_ok(traces):
        setup = split_replicate(t["agent"])[0]
        by_setup.setdefault(setup, []).extend(t.get("steps", []))
    out: dict[str, dict[str, float]] = {}
    for setup, steps in by_setup.items():
        if not steps:
            continue
        lats = []
        outs = []
        thinks = []
        for s in steps:
            info = s.get("info") or {}
            lat = info.get("provider_latency_s")
            if isinstance(lat, (int, float)) and math.isfinite(lat):
                lats.append(float(lat))
            usage = info.get("usage") or {}
            if isinstance(usage, Mapping):
                if isinstance(usage.get("output_tokens"), (int, float)):
                    outs.append(float(usage["output_tokens"]))
                if isinstance(usage.get("reasoning_tokens"), (int, float)):
                    thinks.append(float(usage["reasoning_tokens"]))
        out[setup] = {
            "sec": float(np.mean(lats)) if lats else math.nan,
            "median_sec": float(np.median(lats)) if lats else math.nan,
            "out_tokens": float(np.mean(outs)) if outs else math.nan,
            "think_tokens": float(np.mean(thinks)) if thinks else math.nan,
        }
    return out


def _primary_rows(summary: Mapping[str, Any], include_all_baselines: bool = False) -> list[dict]:
    """Primary rows (replicate == 1) for LLMs plus selected baselines, sorted by pooled score."""
    rows = []
    for a in summary["agents"]:
        if a["llm"] and a["replicate"] != 1:
            continue
        if not a["llm"] and not include_all_baselines and a["agent"] not in KEY_BASELINES:
            continue
        rows.append(a)
    return rows


def _replicates_by_setup(summary: Mapping[str, Any]) -> dict[str, list[dict[str, Any]]]:
    reps: dict[str, list[dict[str, Any]]] = {}
    for a in summary["agents"]:
        if a["llm"] and a["replicate"] >= 2:
            reps.setdefault(a["setup"], []).append(a)
    return reps


def _pareto(rows: Sequence[dict[str, Any]], xkey: str, ykey: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    best = -math.inf
    for r in sorted(rows, key=lambda item: (item[xkey], -item[ykey])):
        if r[ykey] > best:
            out.append(r)
            best = r[ykey]
    return out


def plot_v2_leaderboard(summary: Mapping[str, Any], path: Path) -> None:
    """Pooled oracle share with 95% CIs, ceiling band, and replicate dots."""
    rows = _primary_rows(summary)
    reps = _replicates_by_setup(summary)
    extra: dict[str, str] = {}
    fig, (ax,) = _figure(8.0, max(4.2, 0.44 * len(rows) + 1.5))
    y = np.arange(len(rows))[::-1]

    ceil = (summary.get("ceiling") or {}).get("pooled")
    if ceil:
        ax.axvspan(ceil["lo"], ceil["hi"], color=BAND, alpha=0.85, zorder=1)
        ax.axvline(ceil["value"], color=MUTED, linewidth=1.0, linestyle="--", zorder=2)
        ax.text(
            ceil["value"] - 1.0,
            len(rows) - 0.35,
            f"ceiling ~{ceil['value']:.0f}",
            ha="right",
            va="top",
            fontsize=8,
            color=INK_2,
        )
    ax.axvline(0, color=INK_2, linewidth=0.8, zorder=2)
    ax.axvline(100, color=INK_2, linewidth=0.8, linestyle=":", zorder=2)

    all_vals = []
    for yi, a in zip(y, rows, strict=True):
        val = a["pooled"]["value"]
        lo, hi = a["pooled"]["lo"], a["pooled"]["hi"]
        llm = a["llm"]
        color = color_for(a["agent"], extra) if llm else MUTED
        if math.isfinite(lo) and math.isfinite(hi):
            ax.plot(
                [lo, hi],
                [yi, yi],
                color=color,
                linewidth=2.2 if llm else 1.5,
                alpha=0.9 if llm else 0.7,
                solid_capstyle="round",
                zorder=3,
            )
            all_vals.extend([lo, hi])
        ax.scatter(
            [val],
            [yi],
            s=56 if llm else 36,
            color=color,
            edgecolors=SURFACE,
            linewidths=1.5,
            zorder=4,
        )
        all_vals.append(val)
        for rep in reps.get(a["setup"], []):
            rv = rep["pooled"]["value"]
            ax.scatter(
                [rv],
                [yi],
                s=22,
                color=SURFACE,
                edgecolors=color,
                linewidths=1.2,
                zorder=5,
            )
            all_vals.append(rv)
        right = max(v for v in (hi, val) if math.isfinite(v))
        ax.annotate(
            f"{val:.1f}",
            xy=(right, yi),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            fontsize=8.5,
            fontweight="bold" if llm else "normal",
            color=INK if llm else INK_2,
        )

    xmin = min(-25.0, min(all_vals) - 8.0) if all_vals else -25.0
    xmin = max(xmin, -90.0)
    ax.set_xlim(xmin, 112.0)
    ax.set_yticks(y, [short_v2(a["agent"]) for a in rows])
    ax.tick_params(axis="y", length=0, labelsize=9, labelcolor=INK)
    ax.grid(False, axis="y")
    ax.set_xlabel("pooled score, % of known-regime oracle (95% bootstrap CI)")
    _title(
        fig,
        f"{summary['suite']}: Leaderboard",
        f"{summary['sessions']} sessions; filled dots: primary runs, hollow dots: replicates, "
        "band: estimated ceiling (ce-1)",
    )
    _save_v2(fig, path)


def plot_v2_tiers(summary: Mapping[str, Any], path: Path) -> None:
    """Open vs mixed tier scores (dumbbell plot), showing the difficulty gradient."""
    tiers = summary.get("tiers", [])
    if "open" not in tiers or "mixed" not in tiers:
        return
    rows = _primary_rows(summary)
    fig, (ax,) = _figure(8.0, max(4.2, 0.44 * len(rows) + 1.5))
    y = np.arange(len(rows))[::-1]
    ax.axvline(0, color=INK_2, linewidth=0.8, zorder=1)
    ax.axvline(100, color=INK_2, linewidth=0.8, linestyle=":", zorder=1)

    vals = []
    for yi, a in zip(y, rows, strict=True):
        vo = a["tiers"]["open"]["value"]
        vm = a["tiers"]["mixed"]["value"]
        llm = a["llm"]
        vals.extend([vo, vm])
        ax.plot(
            [vm, vo],
            [yi, yi],
            color=INK_2 if llm else MUTED,
            linewidth=1.8 if llm else 1.2,
            alpha=0.65,
            zorder=2,
        )
        ax.scatter(
            [vo],
            [yi],
            s=54 if llm else 36,
            color=SERIES_1,
            edgecolors=SURFACE,
            linewidths=1.2,
            zorder=3,
            label="open tier" if yi == y[0] else None,
        )
        ax.scatter(
            [vm],
            [yi],
            s=54 if llm else 36,
            color=SERIES_2,
            edgecolors=SURFACE,
            linewidths=1.2,
            zorder=4,
            label="mixed tier" if yi == y[0] else None,
        )
        right = max(vo, vm)
        gap = vo - vm
        ax.annotate(
            f"{gap:+.1f}",
            xy=(right, yi),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            fontsize=8,
            color=INK if llm else MUTED,
        )

    xmin = max(min(-25.0, min(vals) - 8.0), -90.0) if vals else -25.0
    ax.set_xlim(xmin, 114.0)
    ax.set_yticks(y, [short_v2(a["agent"]) for a in rows])
    ax.tick_params(axis="y", length=0, labelsize=9, labelcolor=INK)
    ax.grid(False, axis="y")
    ax.set_xlabel("score, % of known-regime oracle (annotation: open minus mixed)")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    _title(
        fig,
        f"{summary['suite']}: Open vs mixed tier",
        "Higher mixed score requires learning the hidden informed share under noisier flow",
    )
    _save_v2(fig, path)


def plot_v2_learning(
    summary: Mapping[str, Any], step_stats: Mapping[str, Mapping[str, float]], path: Path
) -> None:
    """Two panels: (1) pooled score vs learning response; (2) pooled score vs seconds/quote."""
    rows = _primary_rows(summary)
    extra: dict[str, str] = {}
    fig, (ax1, ax2) = _figure(12.2, 5.4, ncols=2)

    # Panel 1: score vs learning response
    p1_items: list[dict[str, Any]] = []
    p1_scores: list[float] = []
    for a in rows:
        lr = a["learning_response"]["value"]
        sc = a["pooled"]["value"]
        if not (math.isfinite(lr) and math.isfinite(sc)):
            continue
        llm = a["llm"]
        color = color_for(a["agent"], extra) if llm else MUTED
        ax1.scatter(
            [lr],
            [sc],
            s=65 if llm else 40,
            color=color,
            edgecolors="white",
            linewidths=0.9,
            zorder=4 if llm else 3,
        )
        p1_scores.append(sc)
        p1_items.append(
            {
                "x": lr,
                "y": sc,
                "text": short_v2(a["agent"]),
                "color": INK if llm else INK_2,
                "bold": llm,
                "priority": llm,
            }
        )
    ax1.axhline(0, color=INK_2, linewidth=0.8)
    ax1.axvline(0, color=MUTED, linewidth=0.8, linestyle=":")
    ax1.axvline(1.0, color=SERIES_2, linewidth=0.9, linestyle="--")
    ax1.set_xlim(-0.15, 1.32)
    y1_lo = min(-8.0, min(p1_scores) - 8.0) if p1_scores else -8.0
    y1_hi = max(107.0, max(p1_scores) + 8.0) if p1_scores else 107.0
    ax1.set_ylim(y1_lo, y1_hi)
    ax1.set_xlabel("learning response (1 = tracks Bayes half-width)")
    ax1.set_ylabel("pooled score, % of oracle")
    _panel_title(ax1, "Score tracks regime-learning response")
    _place_labels(ax1, p1_items, fontsize=7.6)

    # Panel 2: score vs latency (LLMs only)
    llm_pts = []
    for a in rows:
        if not a["llm"]:
            continue
        st = step_stats.get(a["setup"], {})
        sec = st.get("sec", math.nan)
        sc = a["pooled"]["value"]
        if math.isfinite(sec) and sec > 0 and math.isfinite(sc):
            llm_pts.append({"agent": a["agent"], "sec": sec, "score": sc})
    bayes_sc = next((a["pooled"]["value"] for a in rows if a["agent"] == "bayes"), None)
    if llm_pts:
        front = _pareto(llm_pts, "sec", "score")
        front_ids = {p["agent"] for p in front}
        x_min = min(p["sec"] for p in llm_pts) * 0.72
        x_max = max(p["sec"] for p in llm_pts) * 1.45
        ax2.plot(
            [*[p["sec"] for p in front], x_max],
            [*[p["score"] for p in front], front[-1]["score"]],
            drawstyle="steps-post",
            color=INK_2,
            linewidth=1.1,
            linestyle="--",
            zorder=2,
        )
        p2_items: list[dict[str, Any]] = []
        for p in llm_pts:
            on_front = p["agent"] in front_ids
            color = color_for(p["agent"], extra)
            ax2.scatter(
                [p["sec"]],
                [p["score"]],
                s=74 if on_front else 54,
                facecolor=color if on_front else SURFACE,
                edgecolor=color,
                linewidths=1.6,
                zorder=5 if on_front else 4,
            )
            p2_items.append(
                {
                    "x": p["sec"],
                    "y": p["score"],
                    "text": short_v2(p["agent"]),
                    "color": INK if on_front else INK_2,
                    "bold": on_front,
                    "priority": on_front,
                }
            )
        ax2.set_xscale("log")
        ax2.set_xlim(x_min, x_max)
        ticks = [5, 10, 20, 40, 80, 160]
        vis = [t for t in ticks if x_min <= t <= x_max]
        if vis:
            ax2.set_xticks(vis, [f"{t}s" for t in vis])
            ax2.minorticks_off()
        y2_lo = min(-8.0, min(p["score"] for p in llm_pts) - 8.0)
        y2_hi = max(107.0, max(p["score"] for p in llm_pts) + 12.0)
        ax2.set_ylim(y2_lo, y2_hi)
        reserved2: list[tuple[float, float, float, float]] = []
        if bayes_sc is not None:
            ax2.axhline(bayes_sc, color=MUTED, linewidth=0.8, linestyle=":")
            _, by_u = _data_to_norm(ax2, x_min, bayes_sc)
            ax2.text(
                0.02,
                bayes_sc - 1.5,
                f"bayes ({bayes_sc:.1f})",
                transform=ax2.get_yaxis_transform(),
                va="top",
                fontsize=7.5,
                color=MUTED,
            )
            reserved2.append((0.0, by_u - 0.055, 0.25, by_u + 0.015))
        _place_labels(ax2, p2_items, reserved=reserved2, fontsize=7.6)
    ax2.axhline(0, color=INK_2, linewidth=0.8)
    ax2.set_xlabel("seconds per quote (mean provider latency, log)")
    ax2.set_ylabel("pooled score, % of oracle")
    _panel_title(ax2, "Score vs mean latency (dashed: Pareto frontier)")

    _header(
        fig,
        f"{summary['suite']}: Learning and speed trade-offs",
        "Primary LLM runs alongside key baselines; bold labels sit on the latency frontier",
    )
    _save_v2(fig, path)


def plot_v2_shortfall(summary: Mapping[str, Any], path: Path) -> None:
    """Pooled shortfall decomposition: pricing vs information vs path+residual."""
    rows = [a for a in _primary_rows(summary) if a["agent"] not in ("oracle", "static")]
    fig, (ax,) = _figure(8.4, max(4.2, 0.44 * len(rows) + 1.5))
    y = np.arange(len(rows))[::-1]
    h = 0.34
    pricing = [a["shortfall"]["pooled"]["pricing"] for a in rows]
    info = [a["shortfall"]["pooled"]["information"] for a in rows]
    other = [a["shortfall"]["pooled"]["path"] + a["shortfall"]["pooled"]["residual"] for a in rows]

    ax.barh(y + h / 2, pricing, height=h, color=SERIES_2, label="pricing error (vs myopic Bayes)")
    ax.barh(y - h / 2, info, height=h, color=SERIES_1, label="information gap (hidden regime)")
    for yi, p, inf, oth in zip(y, pricing, info, other, strict=True):
        tot = p + inf + oth
        right = max(p, inf, 0.0)
        ax.annotate(
            f"total {tot:.1f}",
            xy=(right, yi),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            fontsize=8,
            color=INK_2,
        )
    ax.axvline(0, color=INK_2, linewidth=0.8)
    ax.set_yticks(y, [short_v2(a["agent"]) for a in rows])
    ax.tick_params(axis="y", length=0, labelsize=9, labelcolor=INK)
    ax.grid(False, axis="y")
    ax.set_xlabel("shortfall to known-regime oracle (oracle points, lower is better)")
    ax.margins(x=0.16)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    _title(
        fig,
        f"{summary['suite']}: Shortfall decomposition",
        "Pricing error: profit lost vs myopic Bayes at same states; "
        "information: cost of hidden alpha",
    )
    _save_v2(fig, path)


def _llm_setup_rows(
    summary: Mapping[str, Any], step_stats: Mapping[str, Mapping[str, float]]
) -> list[dict[str, Any]]:
    """One row per LLM setup (pooling replicates when present), with tokens and median latency."""
    by_setup: dict[str, list[dict[str, Any]]] = {}
    for a in summary["agents"]:
        if a["llm"]:
            by_setup.setdefault(a["setup"], []).append(a)
    rows: list[dict[str, Any]] = []
    for setup, runs in by_setup.items():
        st = step_stats.get(setup, {})
        score = float(np.mean([r["pooled"]["value"] for r in runs]))
        toks = st.get("out_tokens", math.nan)
        if not math.isfinite(toks):
            vals = [r.get("output_tokens_per_quote") or math.nan for r in runs]
            vals = [v for v in vals if math.isfinite(v) and v > 0]
            toks = float(np.mean(vals)) if vals else math.nan
        med_sec = st.get("median_sec", math.nan)
        rows.append(
            {
                "agent": setup,
                "label": short_v2(setup) + ("*" if len(runs) > 1 else ""),
                "runs": len(runs),
                "score": score,
                "out_tokens": toks,
                "median_sec": med_sec,
            }
        )
    return rows


def plot_v2_pareto(
    summary: Mapping[str, Any], step_stats: Mapping[str, Mapping[str, float]], path: Path
) -> None:
    """2-panel Pareto frontier: (1) Score vs Output Tokens/Quote; (2) Score vs Median s/Quote."""
    rows = _llm_setup_rows(summary, step_stats)
    if not rows:
        return
    extra: dict[str, str] = {}
    fig, axes = _figure(12.6, 5.5, ncols=2)
    panels = (
        (
            "out_tokens",
            "output tokens per quote (mean, log scale)",
            "Score vs output tokens per quote",
            [500, 1000, 2000, 5000, 10000, 20000, 30000],
            lambda t: f"{t // 1000}k" if t >= 1000 else str(t),
        ),
        (
            "median_sec",
            "median latency per quote, seconds (log scale)",
            "Score vs median latency per quote",
            [5, 10, 20, 40, 80, 160],
            lambda t: f"{t}s",
        ),
    )
    bayes_sc = next(
        (a["pooled"]["value"] for a in summary["agents"] if a["agent"] == "bayes"), None
    )
    ceil = (summary.get("ceiling") or {}).get("pooled")

    for ax, (xkey, xlabel, title, ticks, fmt_tick) in zip(axes, panels, strict=True):
        pts = [
            r for r in rows if math.isfinite(r[xkey]) and r[xkey] > 0 and math.isfinite(r["score"])
        ]
        if not pts:
            continue
        front = _pareto(pts, xkey, "score")
        front_ids = {p["agent"] for p in front}
        x_max = max(p[xkey] for p in pts) * 1.45
        x_min = min(p[xkey] for p in pts) * 0.72
        y_lo = min(-8.0, min(p["score"] for p in pts) - 8.0)
        y_hi = max(108.0, max(p["score"] for p in pts) + 14.0)

        ax.set_xscale("log")
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_lo, y_hi)

        reserved: list[tuple[float, float, float, float]] = []
        if ceil:
            ax.axhspan(ceil["lo"], ceil["hi"], color=BAND, alpha=0.65, zorder=1)
            ax.axhline(ceil["value"], color=MUTED, linewidth=0.9, linestyle=":", zorder=2)
            _, cu = _data_to_norm(ax, x_max, ceil["hi"])
            ax.text(
                0.99,
                ceil["hi"] + 0.8,
                f"ceiling ~{ceil['value']:.0f}",
                transform=ax.get_yaxis_transform(),
                ha="right",
                va="bottom",
                fontsize=7.5,
                color=INK_2,
            )
            reserved.append((0.76, cu, 1.0, cu + 0.055))
        if bayes_sc is not None:
            ax.axhline(bayes_sc, color=MUTED, linewidth=0.8, linestyle=":", zorder=2)
            _, bu = _data_to_norm(ax, x_min, bayes_sc)
            ax.text(
                0.015,
                bayes_sc - 1.2,
                f"bayes ({bayes_sc:.1f})",
                transform=ax.get_yaxis_transform(),
                ha="left",
                va="top",
                fontsize=7.5,
                color=MUTED,
            )
            reserved.append((0.0, bu - 0.055, 0.25, bu + 0.015))
        ax.axhline(0, color=INK_2, linewidth=0.8, zorder=2)

        xs = [p[xkey] for p in front]
        ys = [p["score"] for p in front]
        if xs:
            ax.plot(
                [*xs, x_max],
                [*ys, ys[-1]],
                drawstyle="steps-post",
                color=INK,
                linewidth=1.3,
                linestyle="--",
                alpha=0.8,
                zorder=3,
                label="Pareto frontier",
            )

        label_items: list[dict[str, Any]] = []
        for p in pts:
            on_front = p["agent"] in front_ids
            color = color_for(p["agent"], extra)
            ax.scatter(
                [p[xkey]],
                [p["score"]],
                s=92 if on_front else 58,
                facecolor=color if on_front else SURFACE,
                edgecolor=color,
                linewidths=1.8,
                zorder=5 if on_front else 4,
            )
            label_items.append(
                {
                    "x": p[xkey],
                    "y": p["score"],
                    "text": f"{p['label']} ({p['score']:.1f})",
                    "color": INK if on_front else INK_2,
                    "bold": on_front,
                    "priority": on_front,
                }
            )

        vis_ticks = [t for t in ticks if x_min <= t <= x_max]
        if vis_ticks:
            ax.set_xticks(vis_ticks, [fmt_tick(t) for t in vis_ticks])
            ax.minorticks_off()
        ax.set_xlabel(xlabel)
        ax.set_ylabel("pooled score, % of known-regime oracle")
        _panel_title(ax, title)
        _place_labels(ax, label_items, reserved=reserved, fontsize=7.6)

    has_reps = any(r["runs"] > 1 for r in rows)
    rep_note = " *mean across replicate runs." if has_reps else ""
    _header(
        fig,
        f"{summary['suite']}: Efficiency Pareto frontier",
        "Filled markers & bold labels sit on the Pareto frontier; hollow markers are dominated "
        f"(no invented USD pricing).{rep_note}",
    )
    _save_v2(fig, path)


def main(run_dir: str, out_dir: str) -> None:
    if not is_session_run(run_dir):
        sys.exit(f"{run_dir} does not hold session traces; use scripts/figures.py for core-v1")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        summary = build_session_report(run_dir, out_dir=tmp)
    step_stats = _load_step_stats(Path(run_dir))
    plot_v2_leaderboard(summary, out / "leaderboard")
    plot_v2_tiers(summary, out / "tiers")
    plot_v2_pareto(summary, step_stats, out / "pareto")
    plot_v2_learning(summary, step_stats, out / "learning")
    plot_v2_shortfall(summary, out / "shortfall")
    print(f"wrote session figures to {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
