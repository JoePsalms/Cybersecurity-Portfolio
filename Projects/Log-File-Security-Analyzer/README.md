# Log File Security Analyzer

A self-directed Python project that parses a Linux-style SSH
`auth.log` file and automatically flags four categories of
suspicious activity — the same things a human analyst would look
for scrolling through logs by hand, but automated and reproducible.

This is a natural next step from the
[SQL Log Analysis](../SQL-Log-Analysis/README.md) project: that one
analyzed structured login data with SQL queries; this one parses
**real, unstructured log text** with regex instead, which is a
closer match to what an actual `/var/log/auth.log` file looks like.

## Objective

Go from "scrolling through a log file manually, looking for
anything suspicious" to a script that parses the log once and
reports exactly what matters, with evidence (timestamps, IPs,
counts) attached to every finding.

## Environment

- Language: Python 3, standard library only (`re`, `datetime`,
  `collections`) — no external dependencies
- Log format: Linux SSH `auth.log` style, e.g.:
  ```
  Dec 06 03:14:02 prod-web01 sshd[6008]: Failed password for invalid user admin from 203.0.113.77 port 45242 ssh2
  ```

## How It Works

- **`generate_log.py`** — generates a synthetic `auth.log` with a
  fixed random seed, so the findings below are fully reproducible.
  It deliberately embeds: normal day-to-day logins, a brute-force
  burst against many usernames from one attacker IP, that same
  attacker eventually succeeding, a legitimate user logging in at an
  unusual hour, and scattered unrelated invalid-username attempts.
  No real system or user data is involved.
- **`analyzer.py`** — parses the log with a single regex that
  handles both `Accepted` and `Failed` lines (with or without the
  `invalid user` marker), then runs four independent detections:
  1. **Brute-force attempts** — an IP with 5+ failed logins within
     any 2-minute window. Once flagged, its *entire* failed-attempt
     span is reported (not just the first qualifying window), so
     this number stays consistent with the compromise finding below.
  2. **Successful login after failures** — an IP that failed 3+
     times before eventually succeeding — a likely compromise
     indicator, not just noise.
  3. **Off-hours logins** — successful logins between midnight and
     6am, a simple but genuinely useful anomaly signal.
  4. **Invalid usernames** — every distinct nonexistent username
     probed, with how many times and from how many distinct IPs.
- **`report.py`** — builds a self-contained HTML report (same
  design language as the Automated Port Scanner project, for a
  consistent look across the portfolio): a colored summary row, then
  one table per detection category.

## Usage

```bash
python3 generate_log.py            # creates auth.log (synthetic, reproducible)
python3 analyzer.py auth.log --out log_report.html
```

To run it against a real log instead (your own system, with
authorization): point it at the real file, e.g.
`python3 analyzer.py /var/log/auth.log --out report.html`. Note
that real auth.log lines include the year only implicitly (syslog
timestamps don't include it); the parser assumes the current year,
which is fine for a live log but would need adjusting for an
archived one spanning a year boundary.

## Key Findings (from the synthetic sample)

Running the analyzer against the generated `auth.log` (43 entries)
surfaced:

- **1 brute-force source**: `203.0.113.77`, with 19 total failed
  attempts between 03:14:02 and 03:15:18 — a rapid-fire burst
  against many different usernames, the classic shape of an
  automated credential-guessing attack.
- **1 likely compromise**: that same IP, after 19 failed attempts,
  succeeded logging in as `deploy` at 03:15:25 — exactly the kind of
  event that should trigger an immediate incident response, not get
  lost in a sea of routine log lines.
- **2 off-hours logins**: the legitimate `backup` account logging in
  at 02:47 (plausibly a scheduled job, but worth a human confirming
  that), and the compromised `deploy` login above, which also
  happened to fall in the off-hours window — a good example of two
  independent detections correctly agreeing on the same real event.
- **11 distinct invalid usernames probed**, led by `root` (4
  attempts, from 3 different IPs) and `admin`/`support` (3 attempts
  each) — a mix of the attacker's burst and unrelated scattered
  background noise, both normal to see on any internet-facing host.

## What I Learned

The most important design decision in this project was making the
brute-force detector report the *entire* attack span once an IP
qualifies, rather than just the first 2-minute window that crossed
the threshold. My first version did the latter, and it produced two
tables that disagreed with each other — the brute-force table said
"5 failed attempts" while the compromise table said "19 prior
failures" for the exact same IP. Both numbers were technically
correct, but a report that contradicts itself undermines trust in
the whole tool, even when every individual number is accurate. I
caught this by actually rendering and reading the report rather than
just checking that the script ran without errors.

This project also reinforced why *off-hours* and *brute-force* are
genuinely independent signals worth detecting separately, even when
a real attack often trips more than one at once: the compromised
`deploy` login showing up in both the compromise table and the
off-hours table isn't duplicate noise — it's two different pieces
of independent evidence pointing at the same real incident, which is
exactly how a human analyst would want to see it corroborated.

## Ethical Considerations

All log data analyzed here is synthetically generated with a fixed
random seed — no real server, network, username, or IP address was
involved. The tool itself only reads a local log file; it performs
no scanning or network activity and would need no special
authorization to run against a real, authorized log source.
