#!/usr/bin/env python3
"""Generate dual-theme (light/dark) GitHub-native SVG workflow diagrams."""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

WIDTH = 840
HEIGHT = 472

THEMES = {
    "light": {
        "outer_bg": "#ffffff",
        "outer_border": "#d0d7de",
        "divider": "#eaeef2",
        "card_bg": "#f6f8fa",
        "card_bg_elevated": "#ffffff",
        "card_border": "#d0d7de",
        "card_border_subtle": "#e6ebf1",
        "card_border_opt": "#afb8c1",
        "text_primary": "#1f2328",
        "text_secondary": "#57606a",
        "text_muted": "#656d76",
        "accent_bg": "#eff6ff",
        "accent_border": "#2563eb",
        "accent_text": "#1d4ed8",
        "accent_surface": "#f4f8ff",
        "opt_pill_bg": "#eaeef2",
        "opt_pill_text": "#57606a",
        "badge_bg": "#1f2328",
        "badge_text": "#ffffff",
        "arrow_main": "#57606a",
        "arrow_opt": "#8c959f",
        "arrow_accent": "#2563eb",
        "danger_bg": "#fff5f5",
        "danger_border": "#e11d48",
        "danger_text": "#be123c",
        "phase5_bg": "#f6f8fa",
        "phase5_card_bg": "#ffffff",
        "green_bg": "#dafbe1",
        "green_text": "#1a7f37",
    },
    "dark": {
        "outer_bg": "#0d1117",
        "outer_border": "#30363d",
        "divider": "#21262d",
        "card_bg": "#161b22",
        "card_bg_elevated": "#0d1117",
        "card_border": "#30363d",
        "card_border_subtle": "#21262d",
        "card_border_opt": "#484f58",
        "text_primary": "#f0f6fc",
        "text_secondary": "#c9d1d9",
        "text_muted": "#8b949e",
        "accent_bg": "#172554",
        "accent_border": "#3b82f6",
        "accent_text": "#93c5fd",
        "accent_surface": "#111927",
        "opt_pill_bg": "#21262d",
        "opt_pill_text": "#a1aab4",
        "badge_bg": "#f0f6fc",
        "badge_text": "#0d1117",
        "arrow_main": "#8b949e",
        "arrow_opt": "#6e7681",
        "arrow_accent": "#60a5fa",
        "danger_bg": "#241318",
        "danger_border": "#fb7185",
        "danger_text": "#fda4af",
        "phase5_bg": "#161b22",
        "phase5_card_bg": "#0d1117",
        "green_bg": "#132e1e",
        "green_text": "#56d364",
    },
}


def render_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    parts: list[str] = []

    def add(s: str) -> None:
        parts.append(s)

    def pill(
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        bg: str,
        fg: str,
        font_cls: str = "sans",
        font_size: float = 9.5,
        font_weight: int = 500,
        stroke: str | None = None,
    ) -> None:
        stroke_attr = f' stroke="{stroke}" stroke-width="1"' if stroke else ""
        add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{h / 2:.1f}" fill="{bg}"{stroke_attr}/>'
        )
        add(
            f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + font_size * 0.35:.1f}" '
            f'text-anchor="middle" class="{font_cls}" font-size="{font_size}" '
            f'font-weight="{font_weight}" fill="{fg}">{escape(label)}</text>'
        )

    def row1_card(
        x: float,
        y: float,
        w: float,
        h: float,
        step: str,
        title: str,
        skill: str,
        desc: str,
        optional: bool = False,
        right_tag: str | None = None,
    ) -> None:
        dash = ' stroke-dasharray="5 3"' if optional else ""
        border = t["card_border_opt"] if optional else t["card_border"]
        add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" '
            f'fill="{t["card_bg"]}" stroke="{border}" stroke-width="1.2"{dash}/>'
        )
        # Step badge
        pill(
            x + 12,
            y + 11,
            24,
            16,
            step,
            t["opt_pill_bg"] if optional else t["badge_bg"],
            t["opt_pill_text"] if optional else t["badge_text"],
            font_cls="mono",
            font_size=9.5,
            font_weight=700,
        )
        # Right tag
        if right_tag:
            tag_w = 50 if len(right_tag) >= 4 else 34
            pill(
                x + w - tag_w - 10,
                y + 11,
                tag_w,
                16,
                right_tag,
                t["opt_pill_bg"],
                t["opt_pill_text"],
                font_size=9,
                font_weight=500,
            )
        # Title
        add(
            f'<text x="{x + 12:.1f}" y="{y + 46:.1f}" class="sans" '
            f'font-size="13" font-weight="600" fill="{t["text_primary"]}">{escape(title)}</text>'
        )
        # Skill mono label
        add(
            f'<text x="{x + 12:.1f}" y="{y + 64:.1f}" class="mono" '
            f'font-size="10.5" font-weight="500" fill="{t["accent_text"]}">{escape(skill)}</text>'
        )
        # Description
        add(
            f'<text x="{x + 12:.1f}" y="{y + 80:.1f}" class="sans" '
            f'font-size="10" fill="{t["text_muted"]}">{escape(desc)}</text>'
        )

    # SVG Header
    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="AI Coding Workflow">'
    )
    add("<defs>")
    add(
        "<style>"
        '.sans { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Noto Sans SC", Helvetica, Arial, sans-serif; }'
        '.mono { font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }'
        "</style>"
    )
    # Arrow markers
    for name, color in [
        ("arrow-main", t["arrow_main"]),
        ("arrow-opt", t["arrow_opt"]),
        ("arrow-accent", t["arrow_accent"]),
    ]:
        add(
            f'<marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" '
            f'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{color}"/>'
            f"</marker>"
        )
    add("</defs>")

    # Outer container
    add(
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" '
        f'fill="{t["outer_bg"]}" stroke="{t["outer_border"]}" stroke-width="1"/>'
    )

    # Top Header Bar
    add(
        f'<text x="24" y="34" class="sans" font-size="15.5" font-weight="600" '
        f'fill="{t["text_primary"]}">AI Coding Workflow</text>'
    )
    pill(
        180,
        19,
        88,
        20,
        "Idea → Ship",
        t["accent_bg"],
        t["accent_text"],
        font_cls="mono",
        font_size=10,
        font_weight=600,
    )

    # Compact Legend (right side, ending cleanly at x=816)
    # 1. 必经主干
    add(
        f'<rect x="514" y="25" width="14" height="9" rx="2.5" '
        f'fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1.2"/>'
    )
    add(
        f'<text x="533" y="33" class="sans" font-size="10.5" fill="{t["text_muted"]}">必经主干</text>'
    )
    # 2. 按需可选
    add(
        f'<rect x="588" y="25" width="14" height="9" rx="2.5" '
        f'fill="{t["card_bg"]}" stroke="{t["card_border_opt"]}" stroke-width="1.2" stroke-dasharray="3 2"/>'
    )
    add(
        f'<text x="607" y="33" class="sans" font-size="10.5" fill="{t["text_muted"]}">按需可选</text>'
    )
    # 3. 新会话边界
    add(
        f'<rect x="662" y="25" width="14" height="9" rx="2.5" '
        f'fill="{t["accent_surface"]}" stroke="{t["accent_border"]}" stroke-width="1.2" stroke-dasharray="3 2"/>'
    )
    add(
        f'<text x="681" y="33" class="sans" font-size="10.5" fill="{t["text_muted"]}">新会话边界</text>'
    )
    # 4. 写歪回滚
    add(
        f'<rect x="748" y="25" width="14" height="9" rx="2.5" '
        f'fill="{t["danger_bg"]}" stroke="{t["danger_border"]}" stroke-width="1.2" stroke-dasharray="3 2"/>'
    )
    add(
        f'<text x="767" y="33" class="sans" font-size="10.5" fill="{t["text_muted"]}">写歪回滚</text>'
    )

    # Divider under header
    add(
        f'<line x1="24" y1="50" x2="{WIDTH - 24}" y2="50" stroke="{t["divider"]}" stroke-width="1"/>'
    )

    # ==================== ROW 1: PLANNING & BREAKDOWN ====================
    add(
        f'<text x="24" y="70" class="sans" font-size="10.5" font-weight="600" '
        f'letter-spacing="0.3" fill="{t["text_muted"]}">'
        f"UPSTREAM · 探索与规划（当前会话对齐）</text>"
    )

    r1_y = 80
    r1_h = 92
    # Card 0: x=24..184 (w=160)
    row1_card(
        24,
        r1_y,
        160,
        r1_h,
        "00",
        "项目初始化",
        "git init · setup",
        "Local .scratch · AGENTS",
        optional=False,
        right_tag="每仓一次",
    )
    # Card 1: x=208..376 (w=168)
    row1_card(
        208,
        r1_y,
        168,
        r1_h,
        "01",
        "反向拷问对齐",
        "/grill-me",
        "AI 查事实 · 你拍板决策",
        optional=False,
    )
    # Card 2: x=400..580 (w=180)
    row1_card(
        400,
        r1_y,
        180,
        r1_h,
        "02",
        "一次性原型试错",
        "prototype",
        "逻辑 Demo / 项目内 3 套 UI",
        optional=True,
        right_tag="按需",
    )
    # Card 3: x=604..816 (w=212)
    row1_card(
        604,
        r1_y,
        212,
        r1_h,
        "03",
        "冻结规格 & 垂直拆票",
        "to-spec · to-tickets",
        "三合一 Spec · 单会话垂直切片",
        optional=True,
        right_tag="按需",
    )

    # Row 1 horizontal arrows
    ay = r1_y + r1_h / 2
    add(
        f'<line x1="184" y1="{ay:.1f}" x2="205" y2="{ay:.1f}" '
        f'stroke="{t["arrow_main"]}" stroke-width="1.4" marker-end="url(#arrow-main)"/>'
    )
    add(
        f'<line x1="376" y1="{ay:.1f}" x2="397" y2="{ay:.1f}" '
        f'stroke="{t["arrow_opt"]}" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#arrow-opt)"/>'
    )
    add(
        f'<line x1="580" y1="{ay:.1f}" x2="601" y2="{ay:.1f}" '
        f'stroke="{t["arrow_opt"]}" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#arrow-opt)"/>'
    )

    # ==================== TRANSITION ZONE (y=172..224) ====================
    # 1. Small-task dashed shortcut straight down from Card 1 (x=256) to Phase 4 top (y=222)
    add(
        f'<line x1="256" y1="172" x2="256" y2="219" '
        f'stroke="{t["arrow_opt"]}" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#arrow-opt)"/>'
    )
    pill(
        134,
        187,
        114,
        18,
        "小改动跳过 02 / 03",
        t["opt_pill_bg"],
        t["opt_pill_text"],
        font_size=9.5,
        font_weight=500,
    )

    # 2. Main handoff path from Card 3 bottom (x=710, y=172) -> down to y=196 -> left to x=346 -> down to y=222
    add(
        f'<path d="M 710 172 L 710 190 Q 710 196 704 196 L 352 196 Q 346 196 346 202 L 346 219" '
        f'fill="none" stroke="{t["arrow_accent"]}" stroke-width="1.5" marker-end="url(#arrow-accent)"/>'
    )
    pill(
        458,
        186,
        158,
        20,
        "✦ 新开干净会话 · 隔离上下文",
        t["accent_bg"],
        t["accent_text"],
        font_size=10,
        font_weight=600,
        stroke=t["accent_border"],
    )

    # ==================== ROW 2 LEFT: PHASE 4 EXECUTION LOOP ====================
    p4_x, p4_y, p4_w, p4_h = 24, 224, 412, 226
    add(
        f'<rect x="{p4_x}" y="{p4_y}" width="{p4_w}" height="{p4_h}" rx="10" '
        f'fill="{t["accent_surface"]}" stroke="{t["accent_border"]}" stroke-width="1.4" stroke-dasharray="6 3"/>'
    )
    # Phase 4 Header
    pill(
        p4_x + 14,
        p4_y + 12,
        24,
        17,
        "04",
        t["accent_border"],
        "#ffffff",
        font_cls="mono",
        font_size=9.5,
        font_weight=700,
    )
    add(
        f'<text x="{p4_x + 45}" y="{p4_y + 24.5}" class="sans" font-size="12.5" font-weight="600" '
        f'fill="{t["text_primary"]}">逐票执行循环</text>'
    )
    pill(
        p4_x + 128,
        p4_y + 12,
        70,
        17,
        "implement",
        t["card_bg_elevated"],
        t["accent_text"],
        font_cls="mono",
        font_size=9.5,
        font_weight=600,
        stroke=t["card_border"],
    )
    pill(
        p4_x + p4_w - 84,
        p4_y + 12,
        70,
        17,
        "新执行会话",
        t["accent_bg"],
        t["accent_text"],
        font_size=9.5,
        font_weight=600,
    )

    # Three inner mini-cards (x=38..422, width=384, 2 gaps of 15px -> 118px each)
    m_y = p4_y + 42
    m_h = 78
    mini_cards = [
        (38, 118, "高层 Seam TDD", "tdd", "红→绿 · 测对外行为"),
        (171, 118, "单票双轴审查", "code-review", "规范 + Spec 并行"),
        (304, 118, "独立存档点", "git commit", "1 票 1 Commit"),
    ]
    for mx, mw, mtitle, mskill, mdesc in mini_cards:
        add(
            f'<rect x="{mx}" y="{m_y}" width="{mw}" height="{m_h}" rx="7" '
            f'fill="{t["card_bg_elevated"]}" stroke="{t["card_border"]}" stroke-width="1"/>'
        )
        add(
            f'<text x="{mx + 10}" y="{m_y + 24}" class="sans" font-size="12" font-weight="600" '
            f'fill="{t["text_primary"]}">{escape(mtitle)}</text>'
        )
        add(
            f'<text x="{mx + 10}" y="{m_y + 43}" class="mono" font-size="10.5" font-weight="500" '
            f'fill="{t["accent_text"]}">{escape(mskill)}</text>'
        )
        add(
            f'<text x="{mx + 10}" y="{m_y + 62}" class="sans" font-size="9.8" '
            f'fill="{t["text_muted"]}">{escape(mdesc)}</text>'
        )

    # Arrows between mini-cards
    may = m_y + m_h / 2
    add(
        f'<line x1="156" y1="{may:.1f}" x2="168" y2="{may:.1f}" '
        f'stroke="{t["arrow_main"]}" stroke-width="1.3" marker-end="url(#arrow-main)"/>'
    )
    add(
        f'<line x1="289" y1="{may:.1f}" x2="301" y2="{may:.1f}" '
        f'stroke="{t["arrow_main"]}" stroke-width="1.3" marker-end="url(#arrow-main)"/>'
    )

    # Next-ticket loop arrow under mini-cards (from 4c bottom x=363 -> down y=366 -> left x=97 -> up into 4a)
    add(
        f'<path d="M 363 {m_y + m_h} L 363 360 Q 363 366 357 366 L 103 366 Q 97 366 97 360 L 97 {m_y + m_h + 3}" '
        f'fill="none" stroke="{t["arrow_accent"]}" stroke-width="1.3" stroke-dasharray="4 3" '
        f'marker-end="url(#arrow-accent)"/>'
    )
    pill(
        108,
        356,
        244,
        19,
        "↻ 逐票确认推进（过长再 /compact 或换会话）",
        t["card_bg_elevated"],
        t["accent_text"],
        font_size=9.2,
        font_weight=500,
        stroke=t["accent_border"],
    )

    # Rollback recovery strip at bottom of Phase 4
    rb_y = 392
    add(
        f'<rect x="38" y="{rb_y}" width="384" height="44" rx="7" '
        f'fill="{t["danger_bg"]}" stroke="{t["danger_border"]}" stroke-width="1.1" stroke-dasharray="4 3"/>'
    )
    add(
        f'<text x="50" y="{rb_y + 18}" class="sans" font-size="10.5" font-weight="600" '
        f'fill="{t["danger_text"]}">↺ 写歪止损机制（绝不在脏会话里硬扯）</text>'
    )
    add(
        f'<text x="50" y="{rb_y + 34}" class="sans" font-size="10" '
        f'fill="{t["text_secondary"]}">git reset / checkout 回滚存档 → 补强 Spec/Ticket → 换新会话重来</text>'
    )

    # ==================== CONNECTOR PHASE 4 -> PHASE 5 ====================
    add(
        f'<line x1="436" y1="336" x2="466" y2="336" '
        f'stroke="{t["arrow_main"]}" stroke-width="1.5" marker-end="url(#arrow-main)"/>'
    )
    add(
        f'<text x="451" y="326" text-anchor="middle" class="sans" font-size="9" '
        f'fill="{t["text_muted"]}">全票</text>'
    )
    add(
        f'<text x="451" y="349" text-anchor="middle" class="sans" font-size="9" '
        f'fill="{t["text_muted"]}">完成</text>'
    )

    # ==================== ROW 2 RIGHT: PHASE 5 FINAL VERIFICATION ====================
    p5_x, p5_y, p5_w, p5_h = 470, 224, 346, 226
    add(
        f'<rect x="{p5_x}" y="{p5_y}" width="{p5_w}" height="{p5_h}" rx="10" '
        f'fill="{t["phase5_bg"]}" stroke="{t["card_border"]}" stroke-width="1.2"/>'
    )
    # Phase 5 Header
    pill(
        p5_x + 14,
        p5_y + 12,
        24,
        17,
        "05",
        t["badge_bg"],
        t["badge_text"],
        font_cls="mono",
        font_size=9.5,
        font_weight=700,
    )
    add(
        f'<text x="{p5_x + 45}" y="{p5_y + 24.5}" class="sans" font-size="12.5" font-weight="600" '
        f'fill="{t["text_primary"]}">整单验收与收尾</text>'
    )
    pill(
        p5_x + p5_w - 72,
        p5_y + 12,
        58,
        17,
        "合主干前",
        t["green_bg"],
        t["green_text"],
        font_size=9.5,
        font_weight=600,
    )

    # Mandatory baseline bar at top of Phase 5
    add(
        f'<rect x="484" y="256" width="318" height="28" rx="6" '
        f'fill="{t["green_bg"]}" stroke="{t["green_text"]}" stroke-opacity="0.35" stroke-width="1"/>'
    )
    add(
        f'<text x="493" y="273.5" class="sans" font-size="9.5" font-weight="600" '
        f'fill="{t["green_text"]}">✓ 基线：lint/format · typecheck · 测试 · build · 人工确认</text>'
    )

    # 3 independent on-demand enhancement cards inside Phase 5 (x=484..802, w=318)
    s_cards = [
        (
            294,
            43,
            "/open-code-review",
            "深度审查",
            "大改动 / 核心 PR：跨模型查缺陷 · 行为影响面",
        ),
        (
            345,
            43,
            "/ego-browser",
            "真实浏览器 QA",
            "重交互 / 联调：复用登录态真点 · 测坏路径",
        ),
        (
            396,
            43,
            "/unslop",
            "UI 视觉精修",
            "面向用户的界面：9 步去 AI 味 · 统一视觉系统",
        ),
    ]
    for cy, ch, cskill, ctitle, cdesc in s_cards:
        add(
            f'<rect x="484" y="{cy}" width="318" height="{ch}" rx="7" '
            f'fill="{t["phase5_card_bg"]}" stroke="{t["card_border_opt"]}" stroke-width="1.1" stroke-dasharray="5 3"/>'
        )
        # Skill pill on top-left
        skill_w = max(60, len(cskill) * 6.5 + 14)
        pill(
            494,
            cy + 5.5,
            skill_w,
            16,
            cskill,
            t["accent_bg"],
            t["accent_text"],
            font_cls="mono",
            font_size=9.2,
            font_weight=600,
        )
        add(
            f'<text x="{494 + skill_w + 8:.1f}" y="{cy + 17.5}" class="sans" font-size="11.2" '
            f'font-weight="600" fill="{t["text_primary"]}">{escape(ctitle)}</text>'
        )
        pill(
            760,
            cy + 5.5,
            34,
            15,
            "按需",
            t["opt_pill_bg"],
            t["opt_pill_text"],
            font_size=8.8,
            font_weight=500,
        )
        add(
            f'<text x="494" y="{cy + 34.5}" class="sans" font-size="9.8" '
            f'fill="{t["text_muted"]}">{escape(cdesc)}</text>'
        )

    add("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("light", "dark"):
        out = ASSETS_DIR / f"workflow-{theme}.svg"
        out.write_text(render_svg(theme), encoding="utf-8")
        print(f"Generated {out}")


if __name__ == "__main__":
    main()
