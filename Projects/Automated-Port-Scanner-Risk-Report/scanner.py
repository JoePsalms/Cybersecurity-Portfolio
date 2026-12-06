#!/usr/bin/env python3
"""
scanner.py

Automated Port Scanner & Risk Report.

Wraps Nmap (via the python-nmap library) to scan a target, classify
each open port against a small curated risk ruleset, and generate a
self-contained HTML report.

IMPORTANT: Only scan systems you own or are explicitly authorized to
test (your own machine/VM, an authorized lab target such as Hack The
Box, or a PortSwigger lab environment). Scanning systems without
authorization is illegal in most jurisdictions.

Usage:
    python3 scanner.py <target> [--ports 1-1000] [--out report.html]

Requires:
    - nmap installed on the system (e.g. `sudo apt install nmap`)
    - python-nmap (`pip install python-nmap`)
"""

import argparse
import sys
from datetime import datetime

from risk_rules import classify_port
from report import generate_html_report

try:
    import nmap
except ImportError:
    nmap = None


def run_scan(target: str, ports: str):
    if nmap is None:
        print(
            "ERROR: the 'python-nmap' library isn't installed.\n"
            "Install it with: pip install python-nmap",
            file=sys.stderr,
        )
        sys.exit(1)

    scanner = nmap.PortScanner()
    try:
        scanner.scan(hosts=target, ports=ports, arguments="-sV")
    except nmap.PortScannerError as e:
        print(f"ERROR: nmap scan failed — is nmap installed and are you authorized to scan this target?\n{e}",
              file=sys.stderr)
        sys.exit(1)

    rows = []
    for host in scanner.all_hosts():
        for proto in scanner[host].all_protocols():
            port_list = scanner[host][proto].keys()
            for port in sorted(port_list):
                port_info = scanner[host][proto][port]
                if port_info.get("state") != "open":
                    continue
                risk, rationale = classify_port(port)
                rows.append({
                    "port": port,
                    "state": port_info.get("state", "unknown"),
                    "service": port_info.get("name", ""),
                    "product": port_info.get("product", ""),
                    "version": port_info.get("version", ""),
                    "risk": risk,
                    "rationale": rationale,
                })
    return rows


def main():
    parser = argparse.ArgumentParser(description="Automated Port Scanner & Risk Report")
    parser.add_argument("target", help="IP address or hostname to scan (must be authorized)")
    parser.add_argument("--ports", default="1-1000", help="Port range to scan (default: 1-1000)")
    parser.add_argument("--out", default="report.html", help="Output HTML report path (default: report.html)")
    args = parser.parse_args()

    print(f"[*] Scanning {args.target} (ports {args.ports}) — this may take a minute...")
    scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = run_scan(args.target, args.ports)

    print(f"[*] Found {len(rows)} open port(s). Generating report...")
    output_path = generate_html_report(args.target, rows, args.out, scan_time=scan_time)
    print(f"[+] Report written to {output_path}")


if __name__ == "__main__":
    main()
