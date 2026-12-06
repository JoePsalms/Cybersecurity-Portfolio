"""
risk_rules.py

A simple, hand-curated ruleset mapping well-known ports to a risk
level and a short rationale. This is intentionally basic -- a real
risk assessment would also weigh service version, authentication
status, and exposure (internal vs internet-facing). Here it's meant
to demonstrate automating a first-pass triage, not replace a human
analyst.

Risk levels: "High", "Medium", "Low", "Info"
"""

RISK_RULES = {
    21:    ("High",   "FTP — often allows anonymous login; credentials and data sent in cleartext."),
    22:    ("Low",    "SSH — standard remote admin; confirm key-based auth, disabled root login, and patched version."),
    80:    ("Low",    "HTTP — unencrypted web traffic; confirm sensitive data isn't transmitted without TLS."),
    443:   ("Info",   "HTTPS — standard encrypted web traffic."),
    23:    ("High",   "Telnet — unencrypted remote administration; credentials sent in cleartext."),
    25:    ("Low",    "SMTP — mail relay; check for open relay misconfiguration."),
    53:    ("Low",    "DNS — can be abused for amplification/zone transfer if misconfigured."),
    69:    ("High",   "TFTP — no authentication by design; frequently used to pull device configs."),
    110:   ("Medium", "POP3 — commonly sends credentials in cleartext unless wrapped in TLS."),
    111:   ("Medium", "RPCbind — historically linked to information disclosure and DoS issues."),
    135:   ("Medium", "MSRPC — Windows RPC endpoint mapper; common lateral-movement target."),
    139:   ("High",   "NetBIOS — legacy Windows file sharing, frequent target for enumeration."),
    143:   ("Medium", "IMAP — commonly sends credentials in cleartext unless wrapped in TLS."),
    161:   ("Medium", "SNMP — default community strings (e.g. 'public') often left unchanged."),
    389:   ("Medium", "LDAP — directory service; unencrypted binds can expose credentials."),
    445:   ("High",   "SMB — frequent target for worms/ransomware (e.g. EternalBlue); patch and restrict exposure."),
    1433:  ("Medium", "Microsoft SQL Server — exposed database, verify authentication is enforced."),
    1521:  ("Medium", "Oracle DB listener — exposed database, verify authentication is enforced."),
    3306:  ("Medium", "MySQL — exposed database, verify it isn't reachable from untrusted networks."),
    3389:  ("Medium", "RDP — frequent brute-force target; ensure NLA and strong passwords/MFA are enforced."),
    5432:  ("Medium", "PostgreSQL — exposed database, verify it isn't reachable from untrusted networks."),
    5900:  ("High",   "VNC — remote desktop access, historically weak/default authentication."),
    6379:  ("High",   "Redis — frequently deployed with no authentication at all by default."),
    8009:  ("Medium", "AJP (Tomcat) — has had serious file-read/RCE vulnerabilities (e.g. Ghostcat)."),
    9200:  ("High",   "Elasticsearch — frequently exposed with no authentication, leaking entire indices."),
    27017: ("High",   "MongoDB — frequently deployed with no authentication at all by default."),
}

DEFAULT_RULE = ("Info", "Not in the curated ruleset — review manually to confirm expected/authorized service.")


def classify_port(port: int):
    """Return (risk_level, rationale) for a given port number."""
    return RISK_RULES.get(port, DEFAULT_RULE)
