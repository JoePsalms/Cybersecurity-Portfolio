"""
report.py

Builds a self-contained HTML report from the analyzer's findings.
Plain string building, no external templating library -- consistent
with the Automated Port Scanner project elsewhere in this portfolio.
"""

from datetime import datetime

HTML_HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Log Security Analysis Report</title>
<style>
  body {{ font-family: -apple-system, Segoe UI, Arial, sans-serif; background:#f4f6f7; color:#1c2833; margin:0; padding:2rem; }}
  .container {{ max-width: 960px; margin: 0 auto; background:#fff; border-radius:8px; padding:2rem; box-shadow: 0 1px 4px rgba(0,0,0,0.1); }}
  h1 {{ margin-top:0; font-size:1.4rem; }}
  h2 {{ font-size:1.05rem; margin-top:2rem; border-bottom:2px solid #eaecee; padding-bottom:0.4rem; }}
  .meta {{ color:#566573; font-size:0.9rem; margin-bottom:1.5rem; }}
  table {{ width:100%; border-collapse: collapse; margin-top:0.8rem; }}
  th, td {{ text-align:left; padding:0.55rem 0.8rem; border-bottom:1px solid #eaecee; font-size:0.9rem; vertical-align:top; }}
  th {{ background:#f8f9f9; text-transform:uppercase; font-size:0.72rem; letter-spacing:0.03em; color:#5d6d7e; }}
  .summary {{ display:flex; gap:1rem; margin:1.2rem 0; flex-wrap:wrap; }}
  .summary-card {{ flex:1; min-width:130px; border-radius:6px; padding:0.8rem; color:#fff; text-align:center; }}
  .summary-card .count {{ font-size:1.6rem; font-weight:700; display:block; }}
  .summary-card .label {{ font-size:0.75rem; text-transform:uppercase; }}
  .empty {{ color:#839192; font-style:italic; padding:0.6rem 0; }}
  .footer-note {{ margin-top:2rem; font-size:0.8rem; color:#839192; border-top:1px solid #eaecee; padding-top:1rem; }}
</style>
</head>
<body>
<div class="container">
<h1>Log Security Analysis Report</h1>
<div class="meta">
  Log file: <strong>{logfile}</strong> &nbsp;|&nbsp;
  Entries parsed: <strong>{total_events}</strong> &nbsp;|&nbsp;
  Generated: {generated_at}
</div>
"""

HTML_TAIL = """
<div class="footer-note">
  Thresholds (5+ failed logins from one IP within 2 minutes = brute-force;
  midnight-6am = off-hours) are simple, configurable heuristics for a
  first-pass triage, not a substitute for a real SIEM correlation engine.
</div>
</div>
</body>
</html>
"""


def _table(headers, rows, empty_message):
    if not rows:
        return f'<p class="empty">{empty_message}</p>'
    html = "<table><thead><tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr></thead><tbody>"
    for row in rows:
        html += "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
    html += "</tbody></table>"
    return html


def generate_html_report(logfile, total_events, brute_force, compromises, off_hours, invalid_users, output_path):
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    summary = '<div class="summary">'
    cards = [
        ("#c0392b", len(brute_force), "Brute-Force Sources"),
        ("#922b21", len(compromises), "Likely Compromises"),
        ("#d68910", len(off_hours), "Off-Hours Logins"),
        ("#2471a3", len(invalid_users), "Invalid Usernames"),
    ]
    for color, count, label in cards:
        summary += f'<div class="summary-card" style="background:{color}"><span class="count">{count}</span><span class="label">{label}</span></div>'
    summary += "</div>"

    brute_force_table = _table(
        ["Source IP", "Total Failed Attempts", "First Attempt", "Last Attempt"],
        [[f["ip"], f["count"], f["window_start"], f["window_end"]] for f in brute_force],
        "No brute-force patterns detected.",
    )

    compromise_table = _table(
        ["Source IP", "Username", "Time of Success", "Prior Failures"],
        [[f["ip"], f["user"], f["time"], f["prior_failures"]] for f in compromises],
        "No successful logins followed a brute-force pattern.",
    )

    off_hours_table = _table(
        ["Username", "Source IP", "Time"],
        [[f["user"], f["ip"], f["time"]] for f in off_hours],
        "No successful logins occurred outside normal hours.",
    )

    invalid_table = _table(
        ["Username Attempted", "Attempt Count", "Distinct Source IPs", "Last Seen"],
        [[f["user"], f["count"], f["distinct_ips"], f["last_seen"]] for f in invalid_users],
        "No invalid-username attempts found.",
    )

    html = HTML_HEAD.format(logfile=logfile, total_events=total_events, generated_at=generated_at)
    html += summary
    html += "<h2>Brute-Force Attempts</h2>" + brute_force_table
    html += "<h2>Successful Login After Failures (Likely Compromise)</h2>" + compromise_table
    html += "<h2>Off-Hours Logins</h2>" + off_hours_table
    html += "<h2>Invalid Username Attempts</h2>" + invalid_table
    html += HTML_TAIL

    with open(output_path, "w") as f:
        f.write(html)

    return output_path
