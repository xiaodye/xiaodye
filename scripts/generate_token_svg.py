#!/usr/bin/env python3
"""
Generate light & dark GitHub-native SVG token usage dashboard cards
from `tokscale graph --offline --no-spinner` JSON output.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


CLIENT_META: dict[str, tuple[str, str, str]] = {
    # key -> (Display Name, Light Color, Dark Color)
    "antigravity": ("Antigravity", "#2563EB", "#60A5FA"),
    "dsh": ("DeepSeek Harness", "#7C3AED", "#A78BFA"),
    "workbuddy": ("WorkBuddy", "#059669", "#34D399"),
    "codex": ("Codex", "#D97706", "#FBBF24"),
    "claude": ("Claude Code", "#DC2626", "#F87171"),
    "opencode": ("OpenCode", "#0891B2", "#22D3EE"),
    "other": ("Other", "#6B7280", "#9CA3AF"),
}

THEMES: dict[str, dict[str, Any]] = {
    "light": {
        "bg": "#ffffff",
        "border": "#d0d7de",
        "tile_bg": "#f6f8fa",
        "tile_border": "#e6ebf1",
        "title": "#1f2328",
        "text": "#24292f",
        "muted": "#656d76",
        "subtle": "#8c959f",
        "divider": "#e6ebf1",
        "pill_bg": "#eff6ff",
        "pill_text": "#1d4ed8",
        "bar_bg": "#eaeef2",
        "model_bar": "#2da44e",
        "heat": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
    },
    "dark": {
        "bg": "#0d1117",
        "border": "#30363d",
        "tile_bg": "#161b22",
        "tile_border": "#21262d",
        "title": "#f0f6fc",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "divider": "#21262d",
        "pill_bg": "#1f2937",
        "pill_text": "#93c5fd",
        "bar_bg": "#21262d",
        "model_bar": "#3fb950",
        "heat": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
    },
}


def normalize_client(raw: str) -> str:
    cid = (raw or "").lower()
    if cid.startswith("antigravity"):
        return "antigravity"
    if cid in ("dsh", "deepseek-harness"):
        return "dsh"
    if cid in ("workbuddy", "codebuddy"):
        return "workbuddy"
    if cid == "codex":
        return "codex"
    if cid == "claude":
        return "claude"
    if cid == "opencode":
        return "opencode"
    return "other"


def fmt_tokens(n: float | int) -> str:
    n = float(n)
    if n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.2f}B"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(int(round(n)))


def fmt_count(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}K"
    return f"{n:,}"


def truncate_text(s: str, max_len: int) -> str:
    if len(s) <= max_len:
        return s
    return s[: max_len - 1] + "…"


def run_tokscale(tokscale_bin: str) -> dict[str, Any]:
    cmd = [tokscale_bin, "graph", "--offline", "--no-spinner"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def aggregate_data(graph: dict[str, Any]) -> dict[str, Any]:
    contributions = graph.get("contributions", [])
    daily_tokens: dict[str, int] = {}
    client_totals: dict[str, dict[str, int]] = defaultdict(
        lambda: {"tokens": 0, "input": 0, "output": 0, "cacheRead": 0, "reasoning": 0, "messages": 0}
    )
    model_totals: dict[str, int] = defaultdict(int)

    total_tokens = 0
    total_input = 0
    total_output = 0
    total_cache_read = 0
    total_cache_write = 0
    total_reasoning = 0
    total_messages = 0

    for day in contributions:
        date_str = day.get("date", "")
        day_tot = int(day.get("totals", {}).get("tokens", 0))
        day_msgs = int(day.get("totals", {}).get("messages", 0))
        if date_str:
            daily_tokens[date_str] = daily_tokens.get(date_str, 0) + day_tot

        tb = day.get("tokenBreakdown", {})
        total_input += int(tb.get("input", 0))
        total_output += int(tb.get("output", 0))
        total_cache_read += int(tb.get("cacheRead", 0))
        total_cache_write += int(tb.get("cacheWrite", 0))
        total_reasoning += int(tb.get("reasoning", 0))
        total_tokens += day_tot
        total_messages += day_msgs

        for c in day.get("clients", []):
            key = normalize_client(c.get("client", ""))
            ct = c.get("tokens", {})
            c_in = int(ct.get("input", 0))
            c_out = int(ct.get("output", 0))
            c_cr = int(ct.get("cacheRead", 0))
            c_cw = int(ct.get("cacheWrite", 0))
            c_rs = int(ct.get("reasoning", 0))
            c_tot = c_in + c_out + c_cr + c_cw + c_rs
            client_totals[key]["tokens"] += c_tot
            client_totals[key]["input"] += c_in
            client_totals[key]["output"] += c_out
            client_totals[key]["cacheRead"] += c_cr
            client_totals[key]["reasoning"] += c_rs
            client_totals[key]["messages"] += int(c.get("messages", 0))

            model_id = str(c.get("modelId", "unknown"))
            model_totals[model_id] += c_tot

    # Compute active days, streaks, peak day
    active_dates = sorted(dt.date.fromisoformat(d) for d, v in daily_tokens.items() if v > 0)
    active_days = len(active_dates)

    longest_streak = 0
    current_streak = 0
    if active_dates:
        run = 1
        longest_streak = 1
        for i in range(1, len(active_dates)):
            if (active_dates[i] - active_dates[i - 1]).days == 1:
                run += 1
                longest_streak = max(longest_streak, run)
            else:
                run = 1

        today = dt.date.today()
        latest = active_dates[-1]
        if (today - latest).days <= 1:
            current_streak = 1
            for i in range(len(active_dates) - 2, -1, -1):
                if (active_dates[i + 1] - active_dates[i]).days == 1:
                    current_streak += 1
                else:
                    break

    peak_date = ""
    peak_tokens = 0
    for d, v in daily_tokens.items():
        if v > peak_tokens:
            peak_tokens = v
            peak_date = d

    denom = total_input + total_cache_read
    cache_rate = (total_cache_read / denom * 100.0) if denom > 0 else 0.0
    avg_per_active_day = (total_tokens / active_days) if active_days > 0 else 0.0

    # Filter tiny clients (<0.1%) into "other" only if > 4 clients exist
    sorted_clients = sorted(client_totals.items(), key=lambda kv: -kv[1]["tokens"])
    display_clients: list[tuple[str, dict[str, int]]] = []
    other_bucket = {"tokens": 0, "input": 0, "output": 0, "cacheRead": 0, "reasoning": 0, "messages": 0}
    for idx, (k, v) in enumerate(sorted_clients):
        pct = (v["tokens"] / total_tokens * 100.0) if total_tokens > 0 else 0.0
        if idx < 4 and pct >= 0.1:
            display_clients.append((k, v))
        else:
            for fk in other_bucket:
                other_bucket[fk] += v[fk]
    if other_bucket["tokens"] > 0 and (other_bucket["tokens"] / max(total_tokens, 1) * 100.0) >= 0.1:
        display_clients.append(("other", other_bucket))

    top_models = sorted(model_totals.items(), key=lambda kv: -kv[1])[:5]

    return {
        "daily_tokens": daily_tokens,
        "total_tokens": total_tokens,
        "total_input": total_input,
        "total_output": total_output,
        "total_cache_read": total_cache_read,
        "total_reasoning": total_reasoning,
        "total_messages": total_messages,
        "active_days": active_days,
        "longest_streak": longest_streak,
        "current_streak": current_streak,
        "peak_date": peak_date,
        "peak_tokens": peak_tokens,
        "cache_rate": cache_rate,
        "avg_per_active_day": avg_per_active_day,
        "clients": display_clients,
        "top_models": top_models,
        "date_range": graph.get("meta", {}).get("dateRange", {}),
    }


def intensity_level(val: int, thresholds: list[float]) -> int:
    if val <= 0:
        return 0
    for idx, t in enumerate(thresholds, start=1):
        if val <= t:
            return idx
    return 4


def compute_thresholds(daily_tokens: dict[str, int]) -> list[float]:
    positives = sorted(v for v in daily_tokens.values() if v > 0)
    if not positives:
        return [1, 2, 3]
    # Use log-spaced / quantile hybrid for visually rich GitHub heatmap contrast
    def pct(p: float) -> float:
        idx = min(len(positives) - 1, max(0, int(math.floor(p * (len(positives) - 1)))))
        return float(positives[idx])

    return [pct(0.30), pct(0.60), pct(0.85)]


def render_svg(data: dict[str, Any], theme_name: str, updated_date: str) -> str:
    th = THEMES[theme_name]
    is_dark = theme_name == "dark"

    width = 840
    height = 438
    pad_x = 24

    font_sans = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'
    font_mono = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace'

    parts: list[str] = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="AI Token Usage Dashboard">'
    )
    parts.append(
        "<defs>"
        "<style>"
        f".sans {{ font-family: {font_sans}; }}"
        f".mono {{ font-family: {font_mono}; font-variant-numeric: tabular-nums; }}"
        "</style>"
        "</defs>"
    )

    # Outer card
    parts.append(
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" '
        f'fill="{th["bg"]}" stroke="{th["border"]}" stroke-width="1"/>'
    )

    # --- Header (y: 20..52) ---
    parts.append(
        f'<text x="{pad_x}" y="35" class="sans" font-size="16" font-weight="600" fill="{th["title"]}">'
        "AI Token Usage"
        "</text>"
    )

    # Pill badge next to title
    start_d = data["date_range"].get("start", "")
    pill_label = f"Since {start_d}" if start_d else "Local Multi-Agent"
    pill_w = max(92, len(pill_label) * 6.8 + 18)
    parts.append(
        f'<rect x="{pad_x + 128}" y="20" width="{pill_w:.0f}" height="20" rx="10" fill="{th["pill_bg"]}"/>'
    )
    parts.append(
        f'<text x="{pad_x + 128 + pill_w / 2:.1f}" y="33.5" text-anchor="middle" class="sans" '
        f'font-size="10.5" font-weight="500" fill="{th["pill_text"]}">{html.escape(pill_label)}</text>'
    )

    # Right-aligned updated stamp
    parts.append(
        f'<text x="{width - pad_x}" y="34" text-anchor="end" class="mono" font-size="11" fill="{th["muted"]}">'
        f"Updated {html.escape(updated_date)}"
        "</text>"
    )

    # --- 4 KPI Stat Tiles (y: 54..116) ---
    tile_y = 54
    tile_h = 62
    tile_gap = 12
    tile_w = (width - pad_x * 2 - tile_gap * 3) / 4

    streak_sub = (
        f"{data['current_streak']}d streak · Best {data['longest_streak']}d"
        if data["current_streak"] > 0
        else f"Best streak {data['longest_streak']}d"
    )
    kpis = [
        (
            "TOTAL TOKENS",
            fmt_tokens(data["total_tokens"]),
            f"{fmt_tokens(data['total_input'])} in · {fmt_tokens(data['total_output'])} out",
        ),
        (
            "CACHE HIT RATE",
            f"{data['cache_rate']:.1f}%",
            f"{fmt_tokens(data['total_cache_read'])} cached",
        ),
        (
            "ACTIVE DAYS",
            f"{data['active_days']}d",
            streak_sub,
        ),
        (
            "MESSAGES",
            fmt_count(data["total_messages"]),
            f"Avg {fmt_tokens(data['avg_per_active_day'])} / day",
        ),
    ]

    for i, (label, val, sub) in enumerate(kpis):
        tx = pad_x + i * (tile_w + tile_gap)
        parts.append(
            f'<rect x="{tx:.1f}" y="{tile_y}" width="{tile_w:.1f}" height="{tile_h}" rx="8" '
            f'fill="{th["tile_bg"]}" stroke="{th["tile_border"]}" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{tx + 12:.1f}" y="{tile_y + 17}" class="sans" font-size="9.5" '
            f'font-weight="600" letter-spacing="0.5" fill="{th["muted"]}">{html.escape(label)}</text>'
        )
        parts.append(
            f'<text x="{tx + 12:.1f}" y="{tile_y + 39}" class="mono" font-size="19" '
            f'font-weight="700" fill="{th["title"]}">{html.escape(val)}</text>'
        )
        parts.append(
            f'<text x="{tx + 12:.1f}" y="{tile_y + 53}" class="sans" font-size="10" '
            f'fill="{th["muted"]}">{html.escape(sub)}</text>'
        )

    # --- 52-Week Activity Heatmap (y: 132..262) ---
    hm_top = 148
    cell = 11.5
    gap = 3.0
    step = cell + gap  # 14.5
    weeks = 52
    # Right-align 52 columns to width - pad_x
    grid_w = weeks * step - gap
    grid_x = width - pad_x - grid_w  # leaves ~38px on left for Mon/Wed/Fri labels

    today = dt.date.today()
    # Align end of last column to the Saturday of current week (or Sunday-first GitHub layout)
    # GitHub contribution graph: rows 0=Sun, 1=Mon, ..., 6=Sat
    today_row = (today.weekday() + 1) % 7
    last_sunday = today - dt.timedelta(days=today_row)
    start_sunday = last_sunday - dt.timedelta(weeks=weeks - 1)

    thresholds = compute_thresholds(data["daily_tokens"])
    daily_tokens = data["daily_tokens"]

    # Month labels along top of heatmap
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    last_month = None
    last_label_x = -100.0
    for w in range(weeks):
        col_date = start_sunday + dt.timedelta(weeks=w)
        # Label when a month starts in this week (check Sunday..Saturday)
        m_start = None
        for d_off in range(7):
            cand = col_date + dt.timedelta(days=d_off)
            if cand.day == 1:
                m_start = cand.month
                break
        if w == 0 and m_start is None:
            m_start = col_date.month
        if m_start is not None and m_start != last_month:
            lx = grid_x + w * step
            if lx - last_label_x >= 32:
                parts.append(
                    f'<text x="{lx:.1f}" y="{hm_top - 6}" class="sans" font-size="10" '
                    f'fill="{th["muted"]}">{month_names[m_start - 1]}</text>'
                )
                last_label_x = lx
            last_month = m_start

    # Weekday labels (Mon, Wed, Fri -> rows 1, 3, 5)
    for row_idx, day_lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        ly = hm_top + row_idx * step + cell - 2.0
        parts.append(
            f'<text x="{pad_x}" y="{ly:.1f}" class="sans" font-size="10" fill="{th["muted"]}">{day_lbl}</text>'
        )

    # Heatmap cells
    for w in range(weeks):
        for r in range(7):
            cur = start_sunday + dt.timedelta(days=w * 7 + r)
            if cur > today:
                continue
            iso = cur.isoformat()
            tok = daily_tokens.get(iso, 0)
            lvl = intensity_level(tok, thresholds)
            cx = grid_x + w * step
            cy = hm_top + r * step
            fill = th["heat"][lvl]
            title_txt = f"{iso}: {fmt_tokens(tok)} tokens" if tok > 0 else f"{iso}: 0 tokens"
            parts.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                f'rx="2.2" fill="{fill}"><title>{html.escape(title_txt)}</title></rect>'
            )

    # Heatmap footer: Peak day on left, Less ... More legend on right
    hm_footer_y = hm_top + 7 * step + 14
    if data["peak_date"]:
        peak_str = f"Peak day: {data['peak_date']} ({fmt_tokens(data['peak_tokens'])} tokens)"
        parts.append(
            f'<text x="{grid_x:.1f}" y="{hm_footer_y:.1f}" class="sans" font-size="10.5" '
            f'fill="{th["muted"]}">{html.escape(peak_str)}</text>'
        )

    # Legend (Less [5 boxes] More)
    leg_right = width - pad_x
    parts.append(
        f'<text x="{leg_right}" y="{hm_footer_y:.1f}" text-anchor="end" class="sans" '
        f'font-size="10" fill="{th["muted"]}">More</text>'
    )
    box_s = 10.0
    box_g = 3.0
    leg_boxes_end = leg_right - 30
    for idx in range(5):
        bx = leg_boxes_end - (5 - idx) * (box_s + box_g)
        parts.append(
            f'<rect x="{bx:.1f}" y="{hm_footer_y - 8.8:.1f}" width="{box_s}" height="{box_s}" '
            f'rx="2" fill="{th["heat"][idx]}"/>'
        )
    parts.append(
        f'<text x="{leg_boxes_end - 5 * (box_s + box_g) - 6:.1f}" y="{hm_footer_y:.1f}" '
        f'text-anchor="end" class="sans" font-size="10" fill="{th["muted"]}">Less</text>'
    )

    # --- Divider (y: 278) ---
    div_y = 278
    parts.append(
        f'<line x1="{pad_x}" y1="{div_y}" x2="{width - pad_x}" y2="{div_y}" '
        f'stroke="{th["divider"]}" stroke-width="1"/>'
    )

    # --- Bottom Split: Left = Tools Breakdown, Right = Top Models (y: 294..430) ---
    col_gap = 36
    left_x = pad_x
    left_w = 396
    right_x = left_x + left_w + col_gap
    right_w = width - pad_x - right_x

    # Left section title
    parts.append(
        f'<text x="{left_x}" y="{div_y + 22}" class="sans" font-size="11.5" font-weight="600" '
        f'fill="{th["title"]}">Tools &amp; Harnesses</text>'
    )

    # Segmented bar
    bar_y = div_y + 32
    bar_h = 9
    total_tok = max(data["total_tokens"], 1)
    clip_id = f"segbar-{theme_name}"
    parts.append(
        f'<clipPath id="{clip_id}"><rect x="{left_x}" y="{bar_y}" width="{left_w}" height="{bar_h}" rx="4.5"/></clipPath>'
    )
    parts.append(
        f'<rect x="{left_x}" y="{bar_y}" width="{left_w}" height="{bar_h}" rx="4.5" fill="{th["bar_bg"]}"/>'
    )
    parts.append(f'<g clip-path="url(#{clip_id})">')
    cur_x = float(left_x)
    clients_list = data["clients"]
    for idx, (ckey, cval) in enumerate(clients_list):
        _, c_light, c_dark = CLIENT_META.get(ckey, CLIENT_META["other"])
        ccolor = c_dark if is_dark else c_light
        seg_w = (cval["tokens"] / total_tok) * left_w
        if idx == len(clients_list) - 1:
            seg_w = max(0.0, (left_x + left_w) - cur_x)
        parts.append(
            f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{max(seg_w, 0.5):.2f}" height="{bar_h}" fill="{ccolor}"/>'
        )
        cur_x += seg_w
    parts.append("</g>")

    # Client rows
    row_start_y = bar_y + 28
    row_step = 23
    for idx, (ckey, cval) in enumerate(clients_list[:5]):
        cname, c_light, c_dark = CLIENT_META.get(ckey, CLIENT_META["other"])
        ccolor = c_dark if is_dark else c_light
        ry = row_start_y + idx * row_step
        pct = cval["tokens"] / total_tok * 100.0
        parts.append(f'<circle cx="{left_x + 5}" cy="{ry - 3.5}" r="4" fill="{ccolor}"/>')
        parts.append(
            f'<text x="{left_x + 16}" y="{ry}" class="sans" font-size="12" font-weight="500" '
            f'fill="{th["text"]}">{html.escape(cname)}</text>'
        )
        parts.append(
            f'<text x="{left_x + left_w - 52}" y="{ry}" text-anchor="end" class="mono" font-size="11.5" '
            f'font-weight="600" fill="{th["title"]}">{fmt_tokens(cval["tokens"])}</text>'
        )
        parts.append(
            f'<text x="{left_x + left_w}" y="{ry}" text-anchor="end" class="mono" font-size="11" '
            f'fill="{th["muted"]}">{pct:.1f}%</text>'
        )

    # Right section: Top Models
    parts.append(
        f'<text x="{right_x}" y="{div_y + 22}" class="sans" font-size="11.5" font-weight="600" '
        f'fill="{th["title"]}">Top Models</text>'
    )

    top_models = data["top_models"]
    max_model_tok = top_models[0][1] if top_models else 1
    m_start_y = div_y + 44
    m_step = 24
    for idx, (mname, mtok) in enumerate(top_models):
        my = m_start_y + idx * m_step
        bar_max_w = 96.0
        bar_w = max(4.0, (mtok / max_model_tok) * bar_max_w)
        bar_x = right_x + right_w - 58 - bar_max_w

        parts.append(
            f'<text x="{right_x}" y="{my}" class="mono" font-size="11" '
            f'fill="{th["text"]}">{html.escape(truncate_text(mname, 24))}</text>'
        )
        parts.append(
            f'<rect x="{bar_x:.1f}" y="{my - 8.5:.1f}" width="{bar_max_w:.1f}" height="6" '
            f'rx="3" fill="{th["bar_bg"]}"/>'
        )
        parts.append(
            f'<rect x="{bar_x:.1f}" y="{my - 8.5:.1f}" width="{bar_w:.1f}" height="6" '
            f'rx="3" fill="{th["model_bar"]}" opacity="0.85"/>'
        )
        parts.append(
            f'<text x="{right_x + right_w}" y="{my}" text-anchor="end" class="mono" font-size="11" '
            f'font-weight="600" fill="{th["title"]}">{fmt_tokens(mtok)}</text>'
        )

    parts.append("</svg>\n")
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate AI Token Usage SVG cards.")
    parser.add_argument("--tokscale-bin", default="tokscale", help="Path to tokscale binary")
    parser.add_argument("--input-json", default="", help="Optional pre-generated tokscale graph JSON")
    parser.add_argument("--out-dir", required=True, help="Output directory for SVGs")
    args = parser.parse_args()

    if args.input_json:
        with open(args.input_json, "r", encoding="utf-8") as f:
            graph = json.load(f)
    else:
        graph = run_tokscale(args.tokscale_bin)

    data = aggregate_data(graph)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Check if aggregate data actually changed before bumping updated date
    fingerprint = json.dumps(
        {
            "total_tokens": data["total_tokens"],
            "total_messages": data["total_messages"],
            "active_days": data["active_days"],
            "clients": data["clients"],
            "top_models": data["top_models"],
        },
        sort_keys=True,
    )
    meta_file = out_dir / ".ai-tokens-meta.json"
    today_str = dt.date.today().isoformat()
    if meta_file.exists():
        try:
            prev = json.loads(meta_file.read_text(encoding="utf-8"))
            if prev.get("fingerprint") == fingerprint and prev.get("updated_date"):
                today_str = prev["updated_date"]
        except Exception:
            pass

    meta_file.write_text(
        json.dumps({"fingerprint": fingerprint, "updated_date": today_str}, indent=2) + "\n",
        encoding="utf-8",
    )

    for theme in ("light", "dark"):
        svg = render_svg(data, theme, today_str)
        (out_dir / f"ai-tokens-{theme}.svg").write_text(svg, encoding="utf-8")

    print(
        f"Generated SVGs in {out_dir}: total={fmt_tokens(data['total_tokens'])}, "
        f"days={data['active_days']}, msgs={data['total_messages']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
