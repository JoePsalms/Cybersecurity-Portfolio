#!/usr/bin/env python3
"""
generate_log.py

Generates a synthetic Linux SSH auth.log file to analyze. Uses a
fixed random seed so the output -- and therefore any findings drawn
from it -- is fully reproducible.

The generated log deliberately embeds several realistic patterns:
  - normal day-to-day logins from known users/IPs
  - a brute-force burst against many usernames from one attacker IP
  - that same attacker eventually succeeding (a compromise indicator)
  - a legitimate user logging in at an unusual hour
  - scattered invalid-username attempts from other sources

No real system, network, or user data is used -- everything here is
fabricated for this project.
"""

import random
from datetime import datetime, timedelta

random.seed(42)

HOST = "prod-web01"
VALID_USERS = ["joe", "deploy", "backup", "svc-monitor"]
KNOWN_IPS = {
    "joe": "10.0.0.15",
    "deploy": "10.0.0.22",
    "backup": "10.0.0.8",
    "svc-monitor": "10.0.0.9",
}
INVALID_USERS = ["admin", "root", "test", "oracle", "guest", "postgres", "ubuntu", "support"]
ATTACKER_IP = "203.0.113.77"
SCATTERED_IPS = ["198.51.100.23", "198.51.100.44", "203.0.113.9"]

def pid():
    return random.randint(1000, 32000)


def main():
    lines = []
    base = datetime(2026, 12, 6, 0, 0, 0)

    # --- Normal day-to-day logins, spread across the day ---
    for hour in [8, 9, 11, 13, 14, 16, 17, 20]:
        for user in random.sample(VALID_USERS, k=random.randint(1, 2)):
            ts = base + timedelta(hours=hour, minutes=random.randint(0, 59), seconds=random.randint(0, 59))
            lines.append((ts, f"{HOST} sshd[{pid()}]: Accepted password for {user} from {KNOWN_IPS[user]} port {random.randint(40000,60000)} ssh2"))

    # --- Scattered, unrelated invalid-username attempts throughout the day ---
    for _ in range(10):
        ts = base + timedelta(hours=random.randint(6, 22), minutes=random.randint(0, 59), seconds=random.randint(0, 59))
        user = random.choice(INVALID_USERS)
        ip = random.choice(SCATTERED_IPS)
        lines.append((ts, f"{HOST} sshd[{pid()}]: Failed password for invalid user {user} from {ip} port {random.randint(40000,60000)} ssh2"))

    # --- Brute-force burst: one attacker IP, many usernames, rapid-fire ---
    burst_start = base + timedelta(hours=3, minutes=14)
    burst_users = INVALID_USERS + ["root", "admin", "administrator", "finance", "jenkins"]
    t = burst_start
    for user in burst_users:
        t += timedelta(seconds=random.randint(2, 6))
        lines.append((t, f"{HOST} sshd[{pid()}]: Failed password for invalid user {user} from {ATTACKER_IP} port {random.randint(40000,60000)} ssh2"))

    # Attacker also tries a real username repeatedly (not "invalid user" this time)
    for _ in range(6):
        t += timedelta(seconds=random.randint(2, 6))
        lines.append((t, f"{HOST} sshd[{pid()}]: Failed password for deploy from {ATTACKER_IP} port {random.randint(40000,60000)} ssh2"))

    # --- Compromise indicator: the same attacker IP finally succeeds ---
    t += timedelta(seconds=random.randint(3, 8))
    lines.append((t, f"{HOST} sshd[{pid()}]: Accepted password for deploy from {ATTACKER_IP} port {random.randint(40000,60000)} ssh2"))

    # --- Off-hours login: a legitimate user logging in at an unusual hour ---
    off_hours_ts = base + timedelta(hours=2, minutes=47)
    lines.append((off_hours_ts, f"{HOST} sshd[{pid()}]: Accepted password for backup from {KNOWN_IPS['backup']} port {random.randint(40000,60000)} ssh2"))

    lines.sort(key=lambda row: row[0])

    with open("auth.log", "w") as f:
        for ts, rest in lines:
            f.write(f"{ts.strftime('%b %d %H:%M:%S')} {rest}\n")

    print(f"Wrote {len(lines)} log lines to auth.log")


if __name__ == "__main__":
    main()
