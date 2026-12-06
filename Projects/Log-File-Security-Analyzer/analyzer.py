#!/usr/bin/env python3
"""
analyzer.py

Parses a Linux-style SSH auth.log file and flags four categories of
suspicious activity:

  1. Brute-force attempts  -- an IP with many failed logins in a
     short time window
  2. Successful login after failures -- an IP that failed several
     times then succeeded (a likely compromise indicator)
  3. Off-hours logins -- successful logins outside normal hours
  4. Invalid usernames -- attempts against usernames that don't
     exist on the system

Pure standard library (re + datetime) -- no external dependencies.

Usage:
    python3 analyzer.py auth.log [--out report.html]
"""

import argparse
import re
from collections import defaultdict
from datetime import datetime

from report import generate_html_report

LOG_PATTERN = re.compile(
    r"^(?P<month>\w{3})\s+(?P<day>\d{1,2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+"
    r"(?P<host>\S+)\s+sshd\[\d+\]:\s+"
    r"(?P<result>Accepted|Failed)\s+password\s+for\s+"
    r"(?:(?P<invalid>invalid user)\s+)?"
    r"(?P<user>\S+)\s+from\s+(?P<ip>[\d.]+)\s+port\s+\d+\s+ssh2"
)

BRUTE_FORCE_THRESHOLD = 5      # failed attempts
BRUTE_FORCE_WINDOW_SEC = 120   # within this many seconds
OFF_HOURS_RANGE = (0, 6)       # midnight - 6am counts as off-hours


def parse_log(path):
    events = []
    year = datetime.now().year  # auth.log lines have no year; assume current
    with open(path) as f:
        for line in f:
            m = LOG_PATTERN.match(line.strip())
            if not m:
                continue
            ts = datetime.strptime(f"{year} {m['month']} {m['day']} {m['time']}", "%Y %b %d %H:%M:%S")
            events.append({
                "ts": ts,
                "result": m["result"],
                "invalid": bool(m["invalid"]),
                "user": m["user"],
                "ip": m["ip"],
            })
    events.sort(key=lambda e: e["ts"])
    return events


def find_brute_force(events):
    """
    IPs that had at least one burst of >= BRUTE_FORCE_THRESHOLD failed
    attempts within BRUTE_FORCE_WINDOW_SEC. Once an IP qualifies, report
    its FULL failed-attempt span (not just the first qualifying window)
    so this stays consistent with other sections (e.g. the "prior
    failures" count in the compromise findings) that look at the whole
    attack rather than one window slice.
    """
    by_ip = defaultdict(list)
    for e in events:
        if e["result"] == "Failed":
            by_ip[e["ip"]].append(e["ts"])

    findings = []
    for ip, timestamps in by_ip.items():
        timestamps.sort()
        window = []
        qualifies = False
        for ts in timestamps:
            window.append(ts)
            window = [t for t in window if (ts - t).total_seconds() <= BRUTE_FORCE_WINDOW_SEC]
            if len(window) >= BRUTE_FORCE_THRESHOLD:
                qualifies = True
                break
        if qualifies:
            findings.append({
                "ip": ip,
                "count": len(timestamps),
                "window_start": timestamps[0].strftime("%Y-%m-%d %H:%M:%S"),
                "window_end": timestamps[-1].strftime("%Y-%m-%d %H:%M:%S"),
            })
    return findings


def find_compromise_after_brute_force(events, brute_force_ips):
    """IPs flagged as brute-forcing that later succeeded."""
    findings = []
    for ip in brute_force_ips:
        ip_events = [e for e in events if e["ip"] == ip]
        fail_count = 0
        for e in ip_events:
            if e["result"] == "Failed":
                fail_count += 1
            elif e["result"] == "Accepted" and fail_count >= 3:
                findings.append({
                    "ip": ip,
                    "user": e["user"],
                    "time": e["ts"].strftime("%Y-%m-%d %H:%M:%S"),
                    "prior_failures": fail_count,
                })
    return findings


def find_off_hours_logins(events):
    findings = []
    for e in events:
        if e["result"] == "Accepted" and OFF_HOURS_RANGE[0] <= e["ts"].hour < OFF_HOURS_RANGE[1]:
            findings.append({
                "user": e["user"],
                "ip": e["ip"],
                "time": e["ts"].strftime("%Y-%m-%d %H:%M:%S"),
            })
    return findings


def find_invalid_usernames(events):
    findings = []
    counts = defaultdict(lambda: {"count": 0, "ips": set(), "last_seen": None})
    for e in events:
        if e["invalid"]:
            rec = counts[e["user"]]
            rec["count"] += 1
            rec["ips"].add(e["ip"])
            rec["last_seen"] = e["ts"]
    for user, rec in counts.items():
        findings.append({
            "user": user,
            "count": rec["count"],
            "distinct_ips": len(rec["ips"]),
            "last_seen": rec["last_seen"].strftime("%Y-%m-%d %H:%M:%S"),
        })
    findings.sort(key=lambda f: -f["count"])
    return findings


def main():
    parser = argparse.ArgumentParser(description="SSH auth.log security analyzer")
    parser.add_argument("logfile", help="Path to the auth.log-style file to analyze")
    parser.add_argument("--out", default="log_report.html", help="Output HTML report path")
    args = parser.parse_args()

    events = parse_log(args.logfile)
    print(f"[*] Parsed {len(events)} log entries from {args.logfile}")

    brute_force = find_brute_force(events)
    brute_force_ips = [f["ip"] for f in brute_force]
    compromises = find_compromise_after_brute_force(events, brute_force_ips)
    off_hours = find_off_hours_logins(events)
    invalid_users = find_invalid_usernames(events)

    print(f"[*] Brute-force sources: {len(brute_force)}")
    print(f"[*] Likely compromises: {len(compromises)}")
    print(f"[*] Off-hours logins: {len(off_hours)}")
    print(f"[*] Distinct invalid usernames probed: {len(invalid_users)}")

    out_path = generate_html_report(
        logfile=args.logfile,
        total_events=len(events),
        brute_force=brute_force,
        compromises=compromises,
        off_hours=off_hours,
        invalid_users=invalid_users,
        output_path=args.out,
    )
    print(f"[+] Report written to {out_path}")


if __name__ == "__main__":
    main()
