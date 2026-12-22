#!/usr/bin/env python3
"""Build BIT 329 Assignment 2 report (HTML + stamped screenshots + PDF)."""

from __future__ import annotations

import base64
import csv
import html
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FLOW_CSV = ROOT / "flow_data.csv"
RAW_SHOTS = ROOT / "screenshots"
STAMPED_SHOTS = ROOT / "screenshots_stamped"
OUT_HTML = ROOT / "Assignment2_CareLink_HMS_BC-ITS-24-197.html"
OUT_PDF = ROOT / "Assignment2_CareLink_HMS_BC-ITS-24-197.pdf"

INDEX_NO = "BC/ITS/24/197"
GITHUB_USER = "ObboyeBossman"
STAMP_TEXT = f"Index No: {INDEX_NO}   |   GitHub: {GITHUB_USER}"

BACKLOG = [
    ("HMS-01", "Project Setup & Folder Structure", 2, "Done",
     "Given a teammate clones the repo, when they open README.md, they see the folder layout and Definition of Done. The test runner passes cleanly on main."),
    ("HMS-02", "Database Design & Starter Tables", 5, "Done",
     "Given docs/schema.sql runs on SQLite/PostgreSQL, all 7 core tables are created with keys; invalid staff roles and duplicate MRNs are rejected."),
    ("HMS-03", "Staff Login & Role Access", 5, "Done",
     "Given a registered staff member enters valid credentials, they receive their role permissions; wrong passwords or inactive accounts are denied; doctors cannot access billing."),
    ("HMS-04", "Patient Registration & MRN Generator", 3, "Done",
     "Given valid patient details (name, DOB, gender, phone), saving generates a unique MRN (e.g., CL-2026-0001) and stores optional NHIS numbers; blank required fields return a clear error."),
    ("HMS-05", "Patient Search & Profile View", 3, "Done",
     "Given a partial name, MRN, or phone number, search returns matching patients; unknown terms return an empty list without errors; direct MRN lookup returns the exact profile."),
    ("HMS-06", "Doctor Appointment Booking & Queue", 5, "Done",
     "Given a registered patient and free doctor slot, booking creates a BOOKED appointment; double-booked slots trigger a clash warning; check-in updates status to CHECKED_IN."),
    ("HMS-07", "Nurse Triage & Vital Signs Recording", 3, "Review",
     "Given a checked-in patient, saving vitals stores readings with timestamp and nurse ID; out-of-range values are highlighted; latest vitals appear first on the doctor's screen."),
    ("HMS-08", "Doctor Consultation Notes & Diagnosis", 5, "In Progress",
     "Given a checked-in patient, saving symptoms and diagnosis links to the appointment; history displays in date order; receptionists cannot edit clinical diagnoses."),
    ("HMS-09", "Pharmacy Stock & Prescription Dispensing", 8, "Review",
     "Given a doctor's prescription, it appears in the pharmacy queue; dispensing deducts exact stock; low-stock or expired items trigger clear warnings."),
    ("HMS-10", "Lab Test Requests & Result Upload", 5, "In Progress",
     "Given a doctor requests a lab test, it enters the lab queue as PENDING; uploading results marks it READY and makes it visible immediately on the patient's visit."),
    ("HMS-11", "Patient Billing, NHIS Claims & Receipts", 13, "Backlog",
     "Given consultation, lab, and pharmacy fees, generating an invoice totals all items accurately, splits NHIS-covered amounts from cash payable, updates status (PARTIAL/PAID), and prints a receipt."),
    ("HMS-12", "Ward Bed Allocation & Discharge Summary", 5, "Backlog",
     "Given an available bed, admission marks it OCCUPIED and blocks double booking; saving a doctor-approved discharge summary releases the bed back to AVAILABLE."),
]

CAPTIONS = {
    "01_board_snapshot_1_initial": "Board Snapshot 1 (Initial State): WIP limits active — Ready (2/4), In Progress (2/3), Review (1/2), Done (5).",
    "02_board_snapshot_2_mid_flow": "Board Snapshot 2 (Card Movement): HMS-06 moved Review -> Done (6 Done), HMS-07 moved In Progress -> Review, HMS-09 moved Ready -> In Progress.",
    "03_board_snapshot_3_review_wip_full": "Board Snapshot 3 (Review WIP Full): HMS-09 moved to Review (2/2 — WIP limit reached) and HMS-10 pulled into In Progress (2/3).",
    "04_card_hms11_backlog_details": "Backlog Card Detail (HMS-11, 13 pts): Shows assigned team members, Fibonacci story-point label, plain-English story, and testable acceptance criteria.",
}


def stamp_screenshots() -> dict[str, tuple[str, str]]:
    """Stamp every image in screenshots/ with index number and GitHub username."""
    RAW_SHOTS.mkdir(exist_ok=True)
    STAMPED_SHOTS.mkdir(exist_ok=True)
    results: dict[str, tuple[str, str]] = {}
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    files = sorted(p for p in RAW_SHOTS.iterdir() if p.is_file() and p.suffix.lower() in exts)

    for src in files:
        img = Image.open(src).convert("RGB")
        w, h = img.size
        bar_h = max(40, int(h * 0.06))
        out = Image.new("RGB", (w, h + bar_h), (15, 23, 42))
        out.paste(img, (0, bar_h))
        draw = ImageDraw.Draw(out)

        font_size = max(16, int(bar_h * 0.52))
        font = None
        for font_path in [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]:
            if Path(font_path).exists():
                font = ImageFont.truetype(font_path, font_size)
                break
        if font is None:
            font = ImageFont.load_default()

        draw.text((16, (bar_h - font_size) // 2), STAMP_TEXT, fill=(255, 255, 255), font=font)
        dest = STAMPED_SHOTS / f"stamped_{src.stem}.png"
        out.save(dest, "PNG")

        b64 = base64.b64encode(dest.read_bytes()).decode("ascii")
        caption = CAPTIONS.get(src.stem, src.stem.replace("_", " ").replace("-", " ").title())
        results[src.stem] = (caption, f"data:image/png;base64,{b64}")
    return results


def load_flow_data() -> list[dict[str, str]]:
    with FLOW_CSV.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_flow_svg(rows: list[dict[str, str]], avg_lead: float, avg_cycle: float) -> str:
    w, h = 680, 240
    ml, mr, mt, mb = 60, 24, 30, 44
    pw, ph = w - ml - mr, h - mt - mb
    max_val = max(
        max((float(r["lead_hours"]) for r in rows), default=1.0),
        max((float(r["cycle_hours"]) for r in rows), default=1.0),
        1.0,
    )
    y_max = math.ceil(max_val * 1.15)

    def y_pos(val: float) -> float:
        return mt + ph - (val / y_max) * ph

    parts = [
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:680px;font-family:Arial,sans-serif;">',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff" stroke="#e2e8f0" rx="6"/>',
    ]

    for i in range(5):
        v = y_max * i / 4
        y = y_pos(v)
        parts.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{w - mr}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{ml - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="10" fill="#475569">{v:.1f}h</text>')

    n = max(len(rows), 1)
    group_w = pw / n
    bar_w = min(26, group_w * 0.28)
    base_y = mt + ph
    for idx, r in enumerate(rows):
        cx = ml + group_w * (idx + 0.5)
        lt = float(r["lead_hours"])
        ct = float(r["cycle_hours"])
        lt_h = max(2.0, base_y - y_pos(lt))
        ct_h = max(2.0, base_y - y_pos(ct))

        parts.append(f'<rect x="{cx - bar_w - 2:.1f}" y="{base_y - lt_h:.1f}" width="{bar_w:.1f}" height="{lt_h:.1f}" fill="#2563eb" rx="2"/>')
        parts.append(f'<rect x="{cx + 2:.1f}" y="{base_y - ct_h:.1f}" width="{bar_w:.1f}" height="{ct_h:.1f}" fill="#10b981" rx="2"/>')
        parts.append(f'<text x="{cx:.1f}" y="{base_y + 16:.1f}" text-anchor="middle" font-size="10" fill="#1e293b" font-weight="bold">{html.escape(r["story_id"])}</text>')

    y_al = y_pos(avg_lead)
    y_ac = y_pos(avg_cycle)
    parts.append(f'<line x1="{ml}" y1="{y_al:.1f}" x2="{w - mr}" y2="{y_al:.1f}" stroke="#1d4ed8" stroke-dasharray="5,4" stroke-width="1.5"/>')
    parts.append(f'<line x1="{ml}" y1="{y_ac:.1f}" x2="{w - mr}" y2="{y_ac:.1f}" stroke="#047857" stroke-dasharray="5,4" stroke-width="1.5"/>')

    parts.append(f'<rect x="{ml}" y="9" width="10" height="10" fill="#2563eb" rx="2"/>')
    parts.append(f'<text x="{ml + 14}" y="18" font-size="10.5" fill="#1e293b">Lead Time (Avg: {avg_lead:.2f}h)</text>')
    parts.append(f'<rect x="{ml + 185}" y="9" width="10" height="10" fill="#10b981" rx="2"/>')
    parts.append(f'<text x="{ml + 199}" y="18" font-size="10.5" fill="#1e293b">Cycle Time (Avg: {avg_cycle:.2f}h)</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def render_shot(caption: str, data_uri: str) -> str:
    return f"""<figure class="shot">
      <img src="{data_uri}" alt="{html.escape(caption)}" />
      <figcaption>{html.escape(caption)}</figcaption>
    </figure>"""


def main() -> None:
    rows = load_flow_data()
    avg_lead = sum(float(r["lead_hours"]) for r in rows) / len(rows)
    avg_cycle = sum(float(r["cycle_hours"]) for r in rows) / len(rows)
    total_points = sum(item[2] for item in BACKLOG)
    done_points = sum(item[2] for item in BACKLOG if item[3] == "Done")
    remaining_points = total_points - done_points

    forecast_cases = [
        ("Best Case", 21, math.ceil(total_points / 21), math.ceil(remaining_points / 21), "High focus, zero blockers, fast reviews"),
        ("Likely Case", 16, math.ceil(total_points / 16), math.ceil(remaining_points / 16), "Normal class workload and minor rework"),
        ("Worst Case", 11, math.ceil(total_points / 11), math.ceil(remaining_points / 11), "Exam pressure, illness, or slow review cycles"),
    ]

    stamped = stamp_screenshots()
    flow_svg = build_flow_svg(rows, avg_lead, avg_cycle)

    card_shot_html = ""
    if "04_card_hms11_backlog_details" in stamped:
        cap, uri = stamped["04_card_hms11_backlog_details"]
        card_shot_html = render_shot(cap, uri)

    board_shots = [
        render_shot(*stamped[k])
        for k in sorted(stamped.keys())
        if k != "04_card_hms11_backlog_details"
    ]
    board_shots_html = "\n".join(board_shots)

    backlog_rows_html = "\n".join(
        f"""<tr>
            <td><strong>{sid}</strong></td>
            <td>{html.escape(title)}</td>
            <td style="text-align:center;"><strong>{pts}</strong></td>
            <td><span class="badge badge-{status.lower().replace(' ', '-')}">{status}</span></td>
            <td>{html.escape(ac)}</td>
        </tr>"""
        for sid, title, pts, status, ac in BACKLOG
    )

    forecast_rows_html = "\n".join(
        f"""<tr>
            <td><strong>{case}</strong></td>
            <td style="text-align:center;">{vel} pts/sprint</td>
            <td style="text-align:center;">{total_sp} sprints ({total_sp} wks)</td>
            <td style="text-align:center;">{rem_sp} sprints ({rem_sp} wks)</td>
            <td>{html.escape(note)}</td>
        </tr>"""
        for case, vel, total_sp, rem_sp, note in forecast_cases
    )

    flow_rows_html = "\n".join(
        f"""<tr>
            <td><strong>{html.escape(r['story_id'])}</strong></td>
            <td>{html.escape(r['title'])}</td>
            <td style="text-align:center;">{html.escape(r['points'])}</td>
            <td>{html.escape(r['created_at'])}</td>
            <td>{html.escape(r['started_at'])}</td>
            <td>{html.escape(r['done_at'])}</td>
            <td style="text-align:center;">{float(r['lead_hours']):.2f} h</td>
            <td style="text-align:center;">{float(r['cycle_hours']):.2f} h</td>
        </tr>"""
        for r in rows
    )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>BIT 329 Assignment 2 — CareLink HMS ({INDEX_NO})</title>
<style>
  @page {{ size: A4; margin: 14mm 14mm; }}
  body {{ font-family: Arial, Helvetica, sans-serif; color: #1e293b; font-size: 10pt; line-height: 1.45; margin: 0; }}
  h1 {{ font-size: 17pt; color: #0f172a; margin: 0 0 4px 0; }}
  h2 {{ font-size: 12.5pt; color: #1d4ed8; border-bottom: 2px solid #dbeafe; padding-bottom: 4px; margin-top: 14px; margin-bottom: 8px; }}
  h3 {{ font-size: 10.5pt; color: #0f172a; margin: 10px 0 4px 0; }}
  p {{ margin: 5px 0; }}
  ul {{ margin: 5px 0 8px 18px; padding: 0; }}
  li {{ margin-bottom: 4px; }}
  .header {{ background: #f8fafc; border: 1px solid #cbd5e1; border-left: 5px solid #1d4ed8; padding: 11px 14px; border-radius: 6px; margin-bottom: 12px; }}
  .meta {{ font-size: 9.2pt; color: #475569; margin-top: 4px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 7px 0 10px 0; font-size: 8.6pt; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 4.5px 6px; vertical-align: top; text-align: left; }}
  th {{ background: #eff6ff; color: #1e3a8a; font-weight: bold; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .badge {{ display: inline-block; padding: 2px 6px; border-radius: 10px; font-size: 7.8pt; font-weight: bold; }}
  .badge-done {{ background: #dcfce7; color: #166534; }}
  .badge-review {{ background: #fef9c3; color: #854d0e; }}
  .badge-in-progress {{ background: #dbeafe; color: #1e40af; }}
  .badge-ready {{ background: #f3e8ff; color: #6b21a8; }}
  .badge-backlog {{ background: #e2e8f0; color: #334155; }}
  .box {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 9px 11px; margin: 8px 0; }}
  .shot {{ margin: 9px 0 12px 0; text-align: center; page-break-inside: avoid; }}
  .shot img {{ max-width: 100%; max-height: 295px; width: auto; border: 1px solid #cbd5e1; border-radius: 4px; }}
  .shot figcaption {{ font-size: 8.5pt; color: #334155; margin-top: 4px; font-weight: bold; }}
  .page-break {{ page-break-before: always; }}
  .summary-grid {{ display: flex; gap: 10px; margin: 8px 0 10px 0; }}
  .kpi {{ flex: 1; background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 6px; padding: 7px 8px; text-align: center; }}
  .kpi .num {{ font-size: 13pt; font-weight: bold; color: #1d4ed8; }}
  .kpi .lbl {{ font-size: 8.2pt; color: #475569; }}
</style>
</head>
<body>

<div class="header">
  <h1>Assignment 2 — Estimate, Plan and Measure Flow</h1>
  <div class="meta">
    <strong>Project:</strong> CareLink HMS (Hospital Management System) &nbsp;|&nbsp;
    <strong>Course:</strong> BIT 329 &nbsp;|&nbsp;
    <strong>Team Size:</strong> 4 Members<br/>
    <strong>Index Number:</strong> {INDEX_NO} &nbsp;|&nbsp;
    <strong>GitHub Username:</strong> {GITHUB_USER} &nbsp;|&nbsp;
    <strong>Date:</strong> 21–22 December 2026
  </div>
</div>

<h2>1. Refined and Estimated Team Backlog</h2>
<p>
  Our 4-member team (Obboye Bossman, Michael Arthur, Wasila Abubakar, and Patrick) is building <strong>CareLink HMS</strong>, a simple hospital management system that replaces paper folders with one shared digital record for staff login, patient registration, appointments, triage vitals, consultations, pharmacy, lab tests, billing, and ward beds.
  We refined <strong>12 user stories</strong> totaling <strong>{total_points} story points</strong>. Each story has clear, testable acceptance criteria so anyone on the team knows when it is done.
  We estimated the stories using <strong>Planning Poker</strong> with the Fibonacci scale (1, 2, 3, 5, 8, 13), focusing on effort, complexity, and uncertainty rather than hours.
</p>

<table>
  <thead>
    <tr>
      <th style="width:9%;">ID</th>
      <th style="width:24%;">Story</th>
      <th style="width:6%;text-align:center;">Pts</th>
      <th style="width:11%;">Status</th>
      <th style="width:50%;">Acceptance Criteria</th>
    </tr>
  </thead>
  <tbody>
    {backlog_rows_html}
  </tbody>
</table>

<h3>Why Our Two Largest Stories Scored Highest</h3>
<div class="box">
  <p><strong>1. HMS-11 — Patient Billing, NHIS Claims &amp; Receipts (13 points):</strong>
    This is our biggest and riskiest story. Unlike patient registration, billing pulls data from three separate areas at once: doctor consultations, lab tests, and pharmacy prescriptions. On top of that, Ghana's NHIS rules mean some items are covered while others are paid in cash, and patients sometimes make partial payments. Any small rounding mistake or wrong split creates financial errors, so it needs extra design, validation, and testing.</p>
  <p><strong>2. HMS-09 — Pharmacy Stock &amp; Prescription Dispensing (8 points):</strong>
    Pharmacy dispensing is more complex than a normal form because stock changes in real time. Every time a pharmacist dispenses medicine, the system must subtract the exact quantity, stop stock from going negative, check batch expiry dates, and warn staff before drugs run out. Handling edge cases like partial dispensing or expired batches makes it clearly larger than a 5-point story.</p>
</div>

{card_shot_html}

<h2 class="page-break">2. Release Forecast and Assumptions</h2>
<p>
  Our full backlog is <strong>{total_points} story points</strong>, and we have already finished <strong>{done_points} points</strong> ({len(rows)} foundational stories), leaving <strong>{remaining_points} points</strong> remaining.
  Using a 1-week sprint length for our 4-person student team, we estimated three velocity cases and divided the backlog by each velocity, rounding up to full sprints.
</p>

<table>
  <thead>
    <tr>
      <th style="width:16%;">Scenario</th>
      <th style="width:16%;text-align:center;">Velocity</th>
      <th style="width:20%;text-align:center;">Full Backlog ({total_points} pts)</th>
      <th style="width:20%;text-align:center;">Remaining ({remaining_points} pts)</th>
      <th style="width:28%;">What This Case Means</th>
    </tr>
  </thead>
  <tbody>
    {forecast_rows_html}
  </tbody>
</table>

<h3>Forecast Assumptions</h3>
<ul>
  <li><strong>Sprint length:</strong> 1 week (7 calendar days) per sprint.</li>
  <li><strong>Team size and time:</strong> 4 student developers contributing about 6–8 focused hours per person each week alongside lectures and other courses.</li>
  <li><strong>Fixed scope:</strong> No new modules are added to the {total_points}-point release plan unless an equal-sized item is removed.</li>
  <li><strong>Academic calendar:</strong> Likely and worst-case numbers allow for quiz weeks, other course deadlines, and holiday slowdowns.</li>
  <li><strong>Definition of Done:</strong> Story points only count toward velocity when code/docs are pushed to GitHub, unit tests pass, and a teammate has reviewed the work.</li>
  <li><strong>Board discipline:</strong> The team follows the WIP limits on Trello so work finishes instead of piling up half-done.</li>
</ul>

<h2 class="page-break">3. WIP-Limited Board Evidence (Trello)</h2>
<p>
  We track CareLink HMS on our Trello board (<strong>CareLink HMS — Sprint Board (BIT 329)</strong>) with all 4 team members assigned across cards and five columns:
  <strong>Backlog</strong> &rarr; <strong>Ready (WIP: 4)</strong> &rarr; <strong>In Progress (WIP: 3)</strong> &rarr; <strong>Review (WIP: 2)</strong> &rarr; <strong>Done</strong>.
  Capping <em>In Progress</em> at 3 and <em>Review</em> at 2 stops the team from starting too many cards at once and makes review queues easy to spot.
  All {len(rows)} completed stories (HMS-01 to HMS-06) are backed by working code and passing unit tests in our GitHub repository (<code>ObboyeBossman/carelink-hms</code>).
</p>

{board_shots_html}

<h2 class="page-break">4. Cycle-Time and Lead-Time Data</h2>
<p>
  We measured flow for our <strong>{len(rows)} completed items</strong> using two standard formulas:
  <strong>Lead Time = Done &minus; Created</strong> (total waiting plus active work) and
  <strong>Cycle Time = Done &minus; Started</strong> (active work time once pulled into <em>In Progress</em>).
  Because we launched this dedicated CareLink HMS board on 21–22 December 2026, exact times are recorded in <strong>hours</strong> so every number stays honest and verifiable.
</p>

<div class="summary-grid">
  <div class="kpi"><div class="num">{len(rows)}</div><div class="lbl">Completed Items</div></div>
  <div class="kpi"><div class="num">{done_points} pts</div><div class="lbl">Story Points Done</div></div>
  <div class="kpi"><div class="num">{avg_lead:.2f} h</div><div class="lbl">Average Lead Time</div></div>
  <div class="kpi"><div class="num">{avg_cycle:.2f} h</div><div class="lbl">Average Cycle Time</div></div>
</div>

<table>
  <thead>
    <tr>
      <th>ID</th>
      <th>Completed Story</th>
      <th style="text-align:center;">Pts</th>
      <th>Created</th>
      <th>Started</th>
      <th>Done</th>
      <th style="text-align:center;">Lead Time</th>
      <th style="text-align:center;">Cycle Time</th>
    </tr>
  </thead>
  <tbody>
    {flow_rows_html}
    <tr>
      <td colspan="6" style="text-align:right;"><strong>Average across {len(rows)} completed items</strong></td>
      <td style="text-align:center;"><strong>{avg_lead:.2f} h</strong></td>
      <td style="text-align:center;"><strong>{avg_cycle:.2f} h</strong></td>
    </tr>
  </tbody>
</table>

<div style="text-align:center;margin-top:8px;">
  {flow_svg}
</div>

<div class="page-break"></div>
<h2>5. One-Page Flow Analysis</h2>

<h3>What Our Data Says About Team Flow</h3>
<p>
  Across our {len(rows)} completed items (HMS-01 through HMS-06, totaling {done_points} story points), our
  <strong>average lead time was {avg_lead:.2f} hours</strong> while our <strong>average cycle time was {avg_cycle:.2f} hours</strong>.
  That gap immediately tells an important story: once a developer actively picks up a well-defined card, the coding and testing move fast (under 10 minutes per starter module),
  but cards spend most of their life <strong>waiting</strong> before someone picks them up or reviews them.
  Specifically, <em>HMS-01</em> through <em>HMS-05</em> finished quickly in our first work block, while <em>HMS-06 (Doctor Appointment Booking, 5 pts)</em> sat overnight waiting for final review and wrap-up, giving it a real lead time of <strong>12.35 hours</strong> compared to just <strong>0.15 hours</strong> of active finish work.
</p>
<p>
  To be transparent about our tracking window: because our team was also juggling other course projects earlier in the semester, we set up this dedicated CareLink HMS Trello board on 21 December 2026 and tracked a compressed 24-hour pilot window instead of a full seven-day cycle.
  Even in this shorter window, measuring real start, review, and done times gave us clear evidence of how work actually moves through our team.
</p>

<h3>Our Main Bottleneck</h3>
<p>
  Our main bottleneck is the <strong>Review column (WIP: 2) and waiting between handoffs</strong>.
  Two clear pieces of evidence from our board and metrics prove this:
</p>
<ul>
  <li><strong>Waiting dominates lead time:</strong> On <em>HMS-06</em>, waiting time accounted for over 98% of its 12.35-hour lead time, pulling our team's average lead time up to {avg_lead:.2f} hours even though average active cycle time was only {avg_cycle:.2f} hours.</li>
  <li><strong>Review WIP limit hit immediately:</strong> In Board Snapshot 3, as soon as <em>HMS-09 (8 pts)</em> joined <em>HMS-07 (3 pts)</em> in <em>Review (WIP: 2)</em>, the Review column hit full capacity (2 of 2) while two more stories (<em>HMS-08</em> and <em>HMS-10</em>) were already active in <em>In Progress</em>. Without fast reviews, finished code backs up right before Done.</li>
</ul>

<h3>The One Change We Will Make Next Sprint</h3>
<p>
  <strong>Change: Adopt a strict "Review First, Finish Before Starting" rule paired with our Review WIP limit of 2.</strong>
</p>
<p>
  Before any of our 4 team members pulls a new card from <em>Ready</em> into <em>In Progress</em>, they must first check <em>Review (WIP: 2)</em> and review or test any waiting card.
  We will also split our largest upcoming story (<em>HMS-11: Billing &amp; NHIS, 13 pts</em>) into two smaller 5- and 8-point stories before it enters <em>Ready</em> so no single card clogs the board.
</p>
<p>
  <strong>How we will know it worked:</strong> In our next full 7-day sprint, we expect our average lead time to drop much closer to our cycle time, zero cards sitting in <em>Review</em> for more than 12 hours, and a steady weekly velocity close to our likely forecast of <strong>16 points per sprint</strong>.
</p>

</body>
</html>
"""

    OUT_HTML.write_text(doc, encoding="utf-8")
    subprocess.run(
        [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--print-to-pdf={OUT_PDF}",
            "--no-pdf-header-footer",
            str(OUT_HTML),
        ],
        check=True,
    )
    print(f"Generated HTML: {OUT_HTML}")
    print(f"Generated PDF:  {OUT_PDF}")
    print(f"Stamped screenshots included: {len(stamped)}")


if __name__ == "__main__":
    main()
