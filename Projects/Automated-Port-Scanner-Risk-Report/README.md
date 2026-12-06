# Automated Port Scanner & Risk Report

A self-directed Python project that wraps Nmap in an automation
script: scan a target, classify every open port against a curated
risk ruleset, and generate a clean, shareable HTML report — turning
a manual "run Nmap, read the output, decide what's risky" process
into a single repeatable command.

## Objective

Go beyond running Nmap by hand (as in the earlier HTB/Nmap labs in
this portfolio) and build a tool that automates the next step an
analyst would normally do manually: interpreting raw scan output
and triaging which open ports actually deserve attention.

## Environment

- Language: Python 3
- Library: [`python-nmap`](https://pypi.org/project/python-nmap/) —
  a Python wrapper around the Nmap binary
- Requires Nmap itself installed on the system (`sudo apt install
  nmap` on Kali/Debian-based systems)
- Developed and intended to run on my Kali Linux VM

## How It Works

The project is split into three small modules:

- **`risk_rules.py`** — a hand-curated dictionary mapping ~20
  well-known ports (FTP, Telnet, SMB, Redis, MongoDB, RDP, common
  databases, etc.) to a risk level (`High`/`Medium`/`Low`/`Info`)
  and a short rationale explaining *why*. Any open port not in the
  list is flagged `Info` — "not in the curated ruleset, review
  manually" — rather than silently ignored.
- **`report.py`** — builds a self-contained HTML report from the
  scan results: a colored summary (count of High/Medium/Low/Info
  findings), followed by a sortable table of every open port,
  service, detected version, risk level, and rationale. No external
  templating library is used, so it runs with nothing beyond the
  Python standard library once the scan data is collected.
- **`scanner.py`** — the entry point. Takes a target and port range
  from the command line, runs an Nmap service/version scan (`-sV`)
  via `python-nmap`, feeds each open port through `risk_rules.py`,
  and hands the results to `report.py`.

## Usage

```bash
pip install python-nmap
python3 scanner.py <target> [--ports 1-1000] [--out report.html]
```

Example:
```bash
python3 scanner.py 192.168.56.101 --ports 1-1000 --out report.html
```

**Only ever run this against systems you own or are explicitly
authorized to test** — your own VM, your own home lab, or an
authorized platform like Hack The Box. Scanning systems without
authorization is illegal in most jurisdictions, and this tool
performs real Nmap scans, not a simulation.

## Sample Output

`sample_report.html` in this folder is generated from **mock scan
data**, not a real scan — it exists purely to show what the tool's
output looks like without needing a live target. It demonstrates the
summary cards and risk table styling against a representative mix of
ports (SSH, HTTP/S, MySQL, Redis, and an unclassified port).

## Key Findings (from the mock sample)

Sorting findings by risk level surfaces the two ports that actually
need attention first — in the sample data, an open Redis port
(flagged `High`, since Redis ships with no authentication by
default) and an exposed MySQL port (flagged `Medium`) — ahead of the
standard SSH/HTTP/HTTPS ports, which carry their own lower-priority
notes. This is the actual point of the tool: an Nmap scan against a
real host can return dozens of open ports, and manually figuring out
which ones matter most is exactly the step this automates.

## What I Learned

This project was about moving from "running Nmap and reading its
output" to actually wrapping it in code — using `python-nmap` to get
structured, parseable scan data instead of raw terminal text, then
writing logic on top of that data (the risk classification) that a
plain Nmap scan doesn't give you on its own.

It also reinforced a security-specific judgment call: a hand-curated
ruleset is necessarily incomplete, so the tool is explicit about
that — anything it doesn't recognize is flagged for manual review
rather than silently treated as safe. An automation tool that hides
its own blind spots is more dangerous than no automation at all.

## Ethical Considerations

This tool performs real network scans via Nmap and must only be
pointed at systems the operator owns or has explicit written
authorization to test. The sample report included here was generated
from mock data specifically to avoid needing to scan any real host
for a portfolio demonstration.
