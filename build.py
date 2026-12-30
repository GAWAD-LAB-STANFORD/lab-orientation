#!/usr/bin/env python3
"""Build the Gawad Lab orientation site.

    python3 build.py        # writes docs/index.html

The schematic and the skill-map table are drawn from components.json, and the
weekly check-in from checkin.json. src/index.html holds the page text, with
{{PLACEHOLDERS}} where the generated parts go and {q:key} wherever the text names
a check-in question by number. GitHub Pages serves docs/ from the main branch.
"""
import html, json, datetime, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "components.json").read_text())

def esc(s): return html.escape(str(s), quote=True)

CHIP = {  # label, rect class, width in px (fits the 11px label)
    "built":   ("BUILT",   "c-built",   62),
    "partial": ("PARTIAL", "c-partial", 78),
    "planned": ("PLANNED", "c-planned", 84),
}

# Layout constants for the drawing (pixels in the SVG viewBox, not data).
H = 196                      # box height
W = 262                      # box width in the four-across rows
XS = [24, 326, 628, 930]     # left edges of the four columns
Y1 = 56                      # week-one row
YC = Y1 + H + 86             # the two checks before a new idea or experiment
CH, CW = 150, 564            # their height and width
Y2 = YC + CH + 86            # weekly top row
Y3 = Y2 + H + 60             # weekly bottom row
YR = Y3 + H + 46             # project record bar and the paper box
RH = 150                     # their height
REC_W = 836                  # record bar width; the paper box takes the rest of the row
VB_H = YR + RH + 16          # viewBox height

def chip(status, right, y):
    label, ccls, cw = CHIP[status]
    cx = right - 16 - cw
    return (f'<rect class="{ccls}" x="{cx}" y="{y+14}" width="{cw}" height="22" rx="11"/>'
            f'<text class="chip {ccls}-t" x="{cx + cw/2}" y="{y+29}" text-anchor="middle">{label}</text>')

def box(c, x, y, w, h=H):
    person = c["who"] == "person"
    cls = "box " + ("human" if person else "agent") + (" planned" if c["status"] == "planned" else "")
    out = [f'<g><rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/>']
    kicker = f'{c["id"]} · {c["tag"]}' + (" · CHUCK" if person else "")
    out.append(f'<text class="k{" kh" if person else ""}" x="{x+20}" y="{y+30}">{esc(kicker)}</text>')
    if c["status"] in CHIP:
        out.append(chip(c["status"], x + w, y))
    out.append(f'<text class="h" x="{x+20}" y="{y+60}">{esc(c["title"])}</text>')
    for i, line in enumerate(c["lines"]):
        out.append(f'<text class="t" x="{x+20}" y="{y+88+21*i}">{esc(line)}</text>')
    n = len(c["skills"])
    for i, s in enumerate(c["skills"]):
        cl = "sk muted" if s.startswith("added by") else "sk"
        out.append(f'<text class="{cl}" x="{x+20}" y="{y+h-18-18*(n-1-i)}">{esc(s)}</text>')
    out.append("</g>")
    return "".join(out)

def schematic_desc():
    """Screen-reader description, built from the box titles so it cannot go stale."""
    week = ", ".join(c["title"].lower() for c in DATA["week_one"])
    checks = " ".join(c["title"] for c in DATA["checks"])
    cycle = ", ".join(c["title"].lower() for c in DATA["weekly"])
    return (f"In week one a new member works through {week}. Before a new idea or a new experiment, two checks ask: {checks} Every week, each project then runs through {cycle}, "
            f"and returns to the first weekly step. Under the cycle, each project's record holds its goals, dated estimates, "
            f"and methods and results entries, which step 12 assembles into the paper.")

def schematic():
    W1, W7 = DATA["week_one"], {c["id"]: c for c in DATA["weekly"]}
    mid = lambda y: y + H // 2
    s = [f'<svg viewBox="0 0 1216 {VB_H}" role="img" aria-labelledby="sch-title sch-desc" xmlns="http://www.w3.org/2000/svg">',
         '<title id="sch-title">Gawad Lab onboarding and weekly research cycle</title>',
         f'<desc id="sch-desc">{esc(schematic_desc())}</desc>',
         """<defs>
  <marker id="ab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#4D7A8E"/></marker>
  <marker id="aa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#F6A30C"/></marker>
</defs>
<style>
  .box{stroke-width:1.6}
  .agent{fill:#E8F0F3;stroke:#4D7A8E}
  .human{fill:#FFF4DF;stroke:#F6A30C}
  .planned{fill:#F7FAFB;stroke-dasharray:7 5}
  .k{font-family:"Space Grotesk",Inter,sans-serif;font-weight:700;font-size:12px;letter-spacing:.12em;fill:#2F5D70}
  .kh{fill:#8C1515}
  .h{font-family:"Space Grotesk",Inter,sans-serif;font-weight:700;font-size:19px;fill:#17212B}
  .t{font-family:Inter,system-ui,sans-serif;font-size:14.5px;fill:#3A4652}
  .sk{font-family:ui-monospace,"SF Mono",Menlo,monospace;font-size:13px;fill:#2F5D70}
  .muted{fill:#64707C;font-family:Inter,system-ui,sans-serif;font-style:italic}
  .chip{font-family:"Space Grotesk",Inter,sans-serif;font-weight:700;font-size:11px;letter-spacing:.1em}
  .c-built{fill:#2F5D70} .c-built-t{fill:#fff}
  .c-partial{fill:#fff;stroke:#2F5D70;stroke-width:1.5} .c-partial-t{fill:#2F5D70}
  .c-planned{fill:#fff;stroke:#9AA5AF;stroke-width:1.5;stroke-dasharray:4 3} .c-planned-t{fill:#64707C}
  .lab{font-family:"Space Grotesk",Inter,sans-serif;font-weight:700;font-size:13px;letter-spacing:.14em;fill:#8C1515}
  .note{font-family:Inter,system-ui,sans-serif;font-size:13px;fill:#64707C}
  .fb{fill:none;stroke:#4D7A8E;stroke-width:2.5;marker-end:url(#ab)}
  .fa{fill:none;stroke:#F6A30C;stroke-width:2.5;marker-end:url(#aa)}
  .dot{fill:none;stroke:#9AA5AF;stroke-width:1.6;stroke-dasharray:3 4}
</style>"""]
    right_mid = XS[3] + W // 2
    left_mid = XS[0] + W // 2 + 4
    # Week one row
    s.append(f'<text class="lab" x="24" y="{Y1-18}">WEEK ONE · JOIN THE LAB</text>')
    for c, x in zip(W1, XS):
        s.append(box(c, x, Y1, W))
    for x in XS[:-1]:
        s.append(f'<path class="fb" d="M{x+W} {mid(Y1)} H{x+W+32}"/>')
    # Down into the two checks, then into the weekly cycle
    turn = Y1 + H + 34
    s.append(f'<path class="fb" d="M{right_mid} {Y1+H} V{turn} H{left_mid} V{YC-8}"/>')
    s.append(f'<text class="lab" x="{left_mid+36}" y="{YC-20}">BEFORE A NEW IDEA OR EXPERIMENT · DON\'T REINVENT THE WHEEL</text>')
    for c, x in zip(DATA["checks"], (24, 628)):
        s.append(box(c, x, YC, CW, CH))
    s.append(f'<path class="fb" d="M{24+CW} {YC+CH//2} H{628-8}"/>')
    turn = YC + CH + 34
    s.append(f'<path class="fb" d="M{right_mid} {YC+CH} V{turn} H{left_mid} V{Y2-8}"/>')
    s.append(f'<text class="lab" x="{left_mid+36}" y="{Y2-20}">EVERY WEEK · FOR EACH PROJECT</text>')
    # Weekly top row: 05 06 07 08
    for cid, x in zip(["05", "06", "07", "08"], XS):
        s.append(box(W7[cid], x, Y2, W))
    for x in XS[:-1]:
        s.append(f'<path class="fb" d="M{x+W} {mid(Y2)} H{x+W+32}"/>')
    # Bottom row, right to left: 09 check-in, 10 response, 11 plan
    s.append(f'<path class="fb" d="M{right_mid} {Y2+H} V{Y3-8}"/>')
    s.append(box(W7["09"], 824, Y3, 368))
    s.append(box(W7["10"], 424, Y3, 360))
    s.append(box(W7["11"], 24, Y3, 360))
    s.append(f'<path class="fa" d="M824 {mid(Y3)} H792"/>')
    s.append(f'<path class="fa" d="M424 {mid(Y3)} H392"/>')
    s.append(f'<path class="fb" d="M{left_mid} {Y3} V{Y2+H+8}"/>')
    s.append(f'<text class="note" x="{left_mid+12}" y="{Y2+H+36}">next week</text>')
    # Project record bar, then the paper it feeds
    r = DATA["registry"]
    rec_cls = "box agent" + (" planned" if r["status"] == "planned" else "")
    s.append(f'<rect class="{rec_cls}" x="24" y="{YR}" width="{REC_W}" height="{RH}" rx="14"/>')
    s.append(f'<text class="k" x="44" y="{YR+30}">{esc(r["tag"])}</text>')
    if r["status"] in CHIP:
        s.append(chip(r["status"], 24 + REC_W, YR))
    for i, line in enumerate(r["lines"]):
        s.append(f'<text class="t" x="44" y="{YR+58+22*i}">{esc(line)}</text>')
    for x in (204, 604, 840):   # steps 11, 10 and 09 write to the record
        s.append(f'<path class="dot" d="M{x} {Y3+H} V{YR}"/>')
    px = 24 + REC_W + 40
    s.append(box(DATA["paper"], px, YR, 1192 - px, RH))
    s.append(f'<path class="fb" d="M{24+REC_W} {YR+RH//2} H{px-8}"/>')
    s.append("</svg>")
    return "\n".join(s)

CHIP_HTML = {"built": '<span class="chip chip-built">Built</span>',
             "partial": '<span class="chip chip-partial">Partial</span>',
             "planned": '<span class="chip chip-planned">Planned</span>',
             "person": '<span class="chip chip-human">Chuck</span>'}
LEGEND_TEXT = {"built": "skill exists in the lab", "partial": "covered in part by existing skills",
               "planned": "to be built", "person": "done by Chuck"}
ALL = DATA["week_one"] + DATA["checks"] + DATA["weekly"] + [DATA["registry"], DATA["paper"]]

# ---------- Weekly check-in ----------
CHECKIN = json.loads((ROOT / "checkin.json").read_text())
QUESTIONS = [q for g in CHECKIN["groups"] for q in g["questions"]]
for i, q in enumerate(QUESTIONS, 1):          # numbers follow the order in checkin.json
    q["n"] = i
QNUM = {q["key"]: q["n"] for q in QUESTIONS}
LABEL = {r["key"]: r["label"] for r in CHECKIN["responses"]}
WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen".split()
def words(n): return WORDS[n] if n < len(WORDS) else str(n)

def resolve(text):
    """Replace {q:key} with 'question N'. An unknown key stops the build."""
    def sub(m):
        if m.group(1) not in QNUM:
            raise SystemExit(f"checkin reference to unknown question key: {m.group(1)}")
        return f"question {QNUM[m.group(1)]}"
    return re.sub(r"\{q:(\w+)\}", sub, text)

def join_or(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " or " + items[-1]

def response_sentence():
    d = [r["label"] for r in CHECKIN["responses"] if r["kind"] == "direction"]
    a = [r["label"] for r in CHECKIN["responses"] if r["kind"] == "action"]
    m = [r["label"] for r in CHECKIN["responses"] if r["kind"] == "member"]
    out = f"For each project Chuck chooses {join_or(d)}, and adds {join_or(a)} when the project needs either."
    if m:
        out += f" {join_or(m)} applies to a member's projects as a whole."
    return out

def response_cards():
    out = []
    for r in CHECKIN["responses"]:
        scope = {"direction": "for each project", "action": "for each project, added to a direction",
                 "member": "across a member's projects"}[r["kind"]]
        out.append(f'<div class="resp resp-{esc(r["key"])}"><h4>{esc(r["label"])}</h4>'
                   f'<p class="muted">{scope}</p><p>{esc(r["effect"])}</p></div>')
    return "\n".join(out)

def question_rows():
    rows = []
    for g in CHECKIN["groups"]:
        scope = "asked once per member" if g["scope"] == "member" else "asked for each project"
        rows.append(f'<tr class="grp"><td colspan="3">{esc(g["name"])} <span class="muted">· {scope}</span></td></tr>')
        for q in g["questions"]:
            tags = " ".join(f'<span class="rtag rtag-{k}">{esc(LABEL[k])}</span>' for k in q["informs"])
            if q.get("saves_to"):
                tags += ' <span class="rtag rtag-save">Saved to {}</span>'.format(esc(q["saves_to"]))
            cond = f' <span class="muted">Asked only if {esc(resolve(q["ask_if"]))}.</span>' if q.get("ask_if") else ""
            rows.append(f'<tr><td class="qn">{q["n"]}</td><td>{esc(resolve(q["ask"]))}{cond}</td><td>{tags}</td></tr>')
    return "\n".join(rows)

def flag_items():
    return "\n".join(f"<li>{esc(resolve(f['text']))}</li>" for f in CHECKIN["response_needed_when"])

def skill_rows():
    rows = []
    for c in ALL:
        rows.append(f'<tr><td><strong>{esc(c["id"])}</strong> {esc(c["title"])}</td><td>{CHIP_HTML[c["status"]]}</td>'
                    f'<td>{esc(c["existing"])}</td><td>{esc(c["to_build"])}</td></tr>')
    return "\n".join(rows)

def legend_chips():
    present = [k for k in ("built", "partial", "planned", "person") if any(c["status"] == k for c in ALL)]
    return "\n".join(f"      <span>{CHIP_HTML[k]} {LEGEND_TEXT[k]}</span>" for k in present)

RULES = json.loads((ROOT / "rules.json").read_text())["rules"]
def rule_items():
    return "\n".join(f'      <li><strong>{esc(r["lead"])}</strong> {esc(r["text"])}</li>' for r in RULES)

n_proj_q = sum(len(g["questions"]) for g in CHECKIN["groups"] if g["scope"] == "project")
n_mem_q = sum(len(g["questions"]) for g in CHECKIN["groups"] if g["scope"] == "member")

page = (ROOT / "src" / "index.html").read_text()
page = (page.replace("{{SCHEMATIC}}", schematic())
            .replace("{{SKILL_ROWS}}", skill_rows())
            .replace("{{LEGEND}}", legend_chips())
            .replace("{{RESPONSE_SENTENCE}}", response_sentence())
            .replace("{{RESPONSES}}", response_cards())
            .replace("{{QUESTION_ROWS}}", question_rows())
            .replace("{{FLAGS}}", flag_items())
            .replace("{{RULES}}", rule_items())
            .replace("{{DATA_RULE}}", esc(CHECKIN["data_rule"]))
            .replace("{{N_QUESTIONS}}", words(len(QUESTIONS)))
            .replace("{{N_PROJECT_Q}}", words(n_proj_q))
            .replace("{{N_MEMBER_Q}}", words(n_mem_q))
            .replace("{{UPDATED}}", datetime.date.today().strftime("%-d %B %Y")))
page = resolve(page)
left = [t for t in ("{{", "}}", "{q:") if t in page]
if left: raise SystemExit(f"unfilled placeholder in docs/index.html: {left}")
(ROOT / "docs" / "index.html").write_text(page)
counts = {}
for c in ALL:
    counts[c["status"]] = counts.get(c["status"], 0) + 1
print("wrote docs/index.html", counts, "questions:", len(QUESTIONS), f"({n_proj_q} per project, {n_mem_q} per member)",
      "responses:", len(CHECKIN["responses"]))
