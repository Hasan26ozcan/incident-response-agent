import html
import pathlib

W = 1200
out = []


def esc(t):
    return html.escape(t)


C = {
    "core": ("#e8f0ff", "#4b6fd0", "#14233f"),
    "safe": ("#fff0ee", "#c4533f", "#3d1812"),
    "qa": ("#eefaf1", "#3f9a5a", "#12301c"),
    "plain": ("#f3f4f7", "#8a93a5", "#222"),
}


def band(x, y, w, h, title):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fafbfd" stroke="#c9d2e3"/>')
    out.append(f'<text x="{x + 16}" y="{y + 24}" class="bt">{esc(title)}</text>')


def row(x, y, w, items, kind="core", h=62, gap=12, tag=None):
    n = len(items)
    bw = (w - gap * (n - 1)) / n
    for i, (a, b) in enumerate(items):
        bx = x + i * (bw + gap)
        out.append(
            f'<rect x="{bx:.1f}" y="{y}" width="{bw:.1f}" height="{h}" rx="8" '
            f'fill="{C[kind][0]}" stroke="{C[kind][1]}" stroke-width="1.5"/>'
        )
        if b:
            out.append(
                f'<text x="{bx + bw / 2:.1f}" y="{y + h / 2 - 4}" class="t" fill="{C[kind][2]}" '
                f'text-anchor="middle">{esc(a)}</text>'
            )
            out.append(
                f'<text x="{bx + bw / 2:.1f}" y="{y + h / 2 + 14}" class="s" fill="{C[kind][2]}" '
                f'text-anchor="middle">{esc(b)}</text>'
            )
        else:
            out.append(
                f'<text x="{bx + bw / 2:.1f}" y="{y + h / 2 + 5}" class="t" fill="{C[kind][2]}" '
                f'text-anchor="middle">{esc(a)}</text>'
            )
    return [x + i * (bw + gap) + bw for i in range(n)]


def arrow(x, y1, y2, label="", dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    out.append(
        f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2 - 6}" stroke="#5a6577" '
        f'stroke-width="1.6"{d} marker-end="url(#ah)"/>'
    )
    if label:
        out.append(f'<text x="{x + 10}" y="{(y1 + y2) / 2 + 4}" class="a">{esc(label)}</text>')


M = 20
IW = W - 2 * M
y = 20
# 1 entry
band(M, y, IW, 110, "1 · Entry points")
row(
    M + 16,
    y + 38,
    IW - 32,
    [
        ("CLI", "incident-agent diagnose · pipeline run"),
        ("HTTP service", "scoped tokens · dashboard · /healthz /metrics /api"),
    ],
    h=58,
)
y1 = y + 110
arrow(600, y1, y1 + 36)
y = y1 + 36
# 2 durable
band(M, y, IW, 118, "2 · Durable run  —  event-sourced journal, resumes after a crash")
steps = [
    ("triage", ""),
    ("diagnose", ""),
    ("plan_action", ""),
    ("approval wait", "human decides"),
    ("execute", "at most once"),
    ("report", ""),
]
row(M + 16, y + 38, IW - 32, steps, h=60, gap=26)
yd = y + 118
arrow(300, yd, yd + 36, "diagnose step")
arrow(900, yd, yd + 36, "report")
y = yd + 36
# 3 agents (left) / outputs (right)
band(M, y, 760, 110, "3 · Diagnosing agents  (LLM line)")
row(
    M + 16,
    y + 38,
    728,
    [
        ("ReAct", "tool loop"),
        ("Orchestrator", "+ workers"),
        ("Swarm", "+ commander"),
        ("Debate", ""),
        ("Tree of Thought", ""),
        ("Risk guard", ""),
    ],
    h=58,
    gap=8,
)
band(800, y, 380, 110, "7 · Outputs")
row(816, y + 38, 348, [("Post-mortem", ""), ("Slack", ""), ("Dashboard", "cost · latency")], h=58, gap=8)
ya = y + 110
arrow(200, ya, ya + 36, "tools and knowledge")
arrow(750, ya, ya + 36, "model calls")
y = ya + 36
band(M, y, 680, 118, "4 · Evidence")
row(
    M + 16,
    y + 38,
    648,
    [
        ("Toolbox", "validated args"),
        ("4 MCP servers", "logs · metrics · deploys"),
        ("Knowledge", "BM25 + dense + RRF"),
        ("Memory", "episodic"),
    ],
    h=66,
    gap=8,
)
band(720, y, 460, 118, "5 · LLM layer")
row(
    736,
    y + 38,
    428,
    [("Providers", "Groq · OpenRouter · …"), ("Wrappers", "cache · fallback · cascade")],
    h=66,
    gap=10,
)
# 6 safety
y2 = y + 118 + 36
band(M, y2, IW, 118, "6 · Safety plane  —  between every plan and every command")
row(
    M + 16,
    y2 + 38,
    IW - 32,
    [
        ("Injection hardening", "on by default, cleans prompts and tool output"),
        ("Sandbox", "allow-list · Docker / namespace / process"),
        ("Human approval gate", "sealed · single-use · kill-switch · audit"),
    ],
    kind="safe",
    h=66,
    gap=12,
)
arrow(600, y2 - 36, y2, "guards the run above", dash=True)
# 8 QA
y3 = y2 + 118 + 36
band(M, y3, IW, 118, "8 · Quality plane  —  proves it works")
row(
    M + 16,
    y3 + 38,
    IW - 32,
    [
        ("Agentic eval gate", "CI baseline"),
        ("Security suite", "33 attacks"),
        ("Real-model measurement", "free providers"),
        ("Acceptance", "10 steps"),
    ],
    kind="qa",
    h=66,
    gap=12,
)
arrow(600, y3 - 36, y3, "exercises all of the above", dash=True)
H = y3 + 118 + 20
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    'font-family="Inter,Segoe UI,Arial,sans-serif">\n'
    "<title>Incident Response Agent architecture overview</title>\n"
    '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
    'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#5a6577"/></marker>\n'
    "<style>.bt{font-size:15px;font-weight:600;fill:#1b2430}.t{font-size:15px;font-weight:600}"
    ".s{font-size:11.5px}.a{font-size:12px;fill:#5a6577;font-style:italic}</style></defs>\n"
    f'<rect width="{W}" height="{H}" fill="#fff"/>\n' + "\n".join(out) + "\n</svg>"
)

pathlib.Path("docs/architecture/overview.svg").write_text(svg, encoding="utf-8")
