"""Generate docs/architecture/pipeline.svg (sequence diagram of one incident run)."""

import html
import pathlib

E = html.escape
W = 1200
L = {"op": 110, "svc": 320, "eng": 540, "ag": 760, "gate": 960, "sbx": 1120}
N = {
    "op": "Operator",
    "svc": "CLI / HTTP service",
    "eng": "Durable engine\n+ journal",
    "ag": "Agents + LLM\n+ evidence",
    "gate": "Approval gate",
    "sbx": "Sandbox",
}
out = []


def msg(a, b, y, text, dash=False, col="#4b6fd0"):
    xa, xb = L[a], L[b]
    d = ' stroke-dasharray="6 4"' if dash else ""
    out.append(
        f'<line x1="{xa}" y1="{y}" x2="{xb + (-7 if xb > xa else 7)}" y2="{y}" '
        f'stroke="{col}" stroke-width="1.8"{d} marker-end="url(#ah)"/>'
    )
    out.append(f'<text x="{(xa + xb) / 2}" y="{y - 7}" class="m" text-anchor="middle">{E(text)}</text>')


def note(x1, x2, y, h, text, kind="n"):
    fill, st = {"n": ("#fff8e1", "#d9a400"), "s": ("#fff0ee", "#c4533f"), "g": ("#eefaf1", "#3f9a5a")}[kind]
    out.append(f'<rect x="{x1}" y="{y}" width="{x2 - x1}" height="{h}" rx="7" fill="{fill}" stroke="{st}"/>')
    for i, t in enumerate(text.split("\n")):
        out.append(f'<text x="{(x1 + x2) / 2}" y="{y + 19 + 16 * i}" class="n" text-anchor="middle">{E(t)}</text>')


def frame(y1, y2, label):
    out.append(
        f'<rect x="30" y="{y1}" width="{W - 60}" height="{y2 - y1}" rx="8" fill="none" '
        'stroke="#8a93a5" stroke-dasharray="3 3"/>'
    )
    out.append(f'<text x="40" y="{y1 + 16}" class="f">{E(label)}</text>')


top = 92
msg("op", "svc", 130, "1  report an incident (alert + logs)")
msg("svc", "eng", 170, "2  start run, journal the start")
msg("eng", "ag", 210, "3  triage, then diagnose")
note(
    630,
    1060,
    226,
    52,
    "ReAct / orchestrator / swarm / debate / tree of thought\n"
    "calls tools and knowledge, injection hardening on every input",
    "s",
)
msg("ag", "eng", 306, "4  diagnosis + evidence (journaled)", dash=True)
note(440, 640, 322, 36, "5  plan_action: one command + risk", "n")
msg("eng", "gate", 396, "6  request approval, bound to this exact command")
note(440, 1060, 412, 36, "run waits as a durable signal; a crash or restart here loses nothing", "g")
frame(462, 590, "alt")
out.append(f'<text x="70" y="{482}" class="f">shadow mode (default)</text>')
msg("gate", "eng", 508, "7a  no approval in time: timeout, dry run only", dash=True, col="#8a93a5")
out.append(f'<text x="70" y="{536}" class="f">assist mode</text>')
msg("op", "svc", 556, "7b  operator approves")
msg("svc", "gate", 580, "sealed, HMAC, single-use token")
msg("gate", "eng", 622, "8  signal: approved (kill-switch can halt before this)", col="#c4533f")
msg("eng", "sbx", 664, "9  execute, allow-list checked, at most once")
msg("sbx", "eng", 702, "10  result (journaled)", dash=True)
msg("eng", "op", 746, "11  report: post-mortem, Slack message, dashboard")
H = 790
life = "".join(
    f'<line x1="{x}" y1="{top + 34}" x2="{x}" y2="{H - 20}" stroke="#c9d2e3" stroke-dasharray="4 4"/>'
    for x in L.values()
)
heads = ""
for k, x in L.items():
    lines = N[k].split("\n")
    heads += (
        f'<rect x="{x - 78}" y="{top - 56}" width="156" height="{44 if len(lines) == 2 else 34}" '
        'rx="8" fill="#e8f0ff" stroke="#4b6fd0" stroke-width="1.5"/>'
    )
    for i, t in enumerate(lines):
        yy = top - 56 + (18 if len(lines) == 1 else 18 + 15 * i) + (8 if len(lines) == 1 else 0)
        heads += f'<text x="{x}" y="{yy - (2 if len(lines) == 1 else 0)}" class="h" text-anchor="middle">{E(t)}</text>'
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    'font-family="Inter,Segoe UI,Arial,sans-serif">\n'
    "<title>One incident run, step by step</title>\n"
    '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
    'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#4b6fd0"/></marker>\n'
    "<style>.h{font-size:13px;font-weight:600;fill:#14233f}.m{font-size:12.5px;fill:#1b2430}"
    ".n{font-size:12px;fill:#3a3320}.f{font-size:12px;font-style:italic;fill:#5a6577}</style></defs>\n"
    f'<rect width="{W}" height="{H}" fill="#fff"/>\n' + life + "\n" + heads + "\n" + "\n".join(out) + "\n</svg>"
)
p = pathlib.Path(__file__).resolve().parent.parent / "docs" / "architecture" / "pipeline.svg"
p.write_text(svg, encoding="utf-8")
print("wrote", p)
