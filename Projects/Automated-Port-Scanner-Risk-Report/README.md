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

Two reports are included in this folder:

- **`sample_report.html`** — generated from **mock scan data**, not
  a real scan. It exists to show the tool's output against a varied,
  representative mix of ports (SSH, HTTP/S, MySQL, Redis, and an
  unclassified port) without needing a live target.
- **`my_report.html`** — a **real scan**, run with `python3
  scanner.py 127.0.0.1 --ports 1-2000` against my own Kali Linux VM.

## Key Findings

**Real scan (`my_report.html`):** An initial scan of ports 1-1000
against my own VM returned no open ports at all — a genuinely clean
result, verified independently with `sudo ss -tulnp`, which showed
the same thing (nothing listening in that range). Widening the scan
to 1-2000 picked up one open port: **1716** (`tcpwrapped`), almost
certainly KDE Connect/GSConnect, which Kali's desktop environment
uses for phone-to-PC syncing. Since 1716 isn't in the hand-curated
risk ruleset, the tool correctly fell back to flagging it `Info —
review manually` rather than guessing at a risk level it has no
real basis for.

**Mock sample (`sample_report.html`):** Sorting findings by risk
level surfaces the two ports that actually need attention first —
an open Redis port (flagged `High`, since Redis ships with no
authentication by default) and an exposed MySQL port (flagged
`Medium`) — ahead of the standard SSH/HTTP/HTTPS ports. This is the
actual point of the tool: a real Nmap scan can return dozens of open
ports, and manually figuring out which ones matter most is exactly
the step this automates.

## What I Learned

This project was about moving from "running Nmap and reading its
output" to actually wrapping it in code — using `python-nmap` to get
structured, parseable scan data instead of raw terminal text, then
writing logic on top of that data (the risk classification) that a
plain Nmap scan doesn't give you on its own.

Running it for real also surfaced a good habit: rather than just
trusting the tool's first result, I cross-checked the "no open
ports" finding against `sudo ss -tulnp` to confirm it wasn't a bug
in my own code silently swallowing results. Verifying a security
tool's output against an independent source before trusting it is a
habit worth keeping, not just a one-off check for this project.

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
