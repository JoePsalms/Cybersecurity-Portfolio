# CompTIA Security+ (SY0-801 / V8) — Study Tracker

**Status:** 🟡 In progress
**Target:** Pass before graduation (flexible date)
**Exam objectives version:** 2.0 (2025)

A running checklist of the official SY0-801 exam objectives, broken into
study sessions. Checked off as each sub-objective is studied and understood
— not just read once, but to a level I could explain it (Socratic-style,
elementary-explanation-first where helpful).

## Domain 1.0 — General Security Concepts (16%)

- [ ] 1.1 Security concepts and controls (CIA, AAA, Zero Trust, control types)
- [ ] 1.2 Change management processes and their security impact
- [ ] 1.3 Cryptographic solutions (PKI, certificates, encryption, hashing)

## Domain 2.0 — Threats, Vulnerabilities, and Attacks (24%)

- [ ] 2.1 Characteristics of threats and vulnerabilities
- [ ] 2.2 Threat actors and motivations
- [ ] 2.3 Threat vectors and sources
- [ ] 2.4 Types of vulnerabilities and attack surfaces
- [ ] 2.5a Indicators of malicious activity — malware, physical, network attacks
- [ ] 2.5b Indicators of malicious activity — social engineering, application & credential attacks
- [ ] 2.6 AI-related threats and vulnerabilities

## Domain 3.0 — Security Architecture (19%)

- [ ] 3.1 Security implications of different architecture models
- [ ] 3.2 Managing security architecture to protect infrastructure
- [ ] 3.3 Concepts and strategies to protect data
- [ ] 3.4 Resilience and recovery in security architecture

## Domain 4.0 — Security Operations (27%)

- [ ] 4.1a Mitigating controls/techniques — segmentation, hardening, deception, IDS/IPS, firewalls
- [ ] 4.1b Mitigating controls/techniques — content filtering, endpoint security, NAC, app/email security, OS security
- [ ] 4.2 Security implications of hardware/software/data asset management
- [ ] 4.3 Vulnerability management tasks
- [ ] 4.4 Security alerting and monitoring concepts/tools
- [ ] 4.5a Identity and access management — provisioning, accounts, MFA, SSO
- [ ] 4.5b Identity and access management — access control models, password concepts
- [ ] 4.6 Automation and orchestration for secure operations
- [ ] 4.7 Incident response activity concepts
- [ ] 4.8 Using data/artifacts/sources for security investigations

## Domain 5.0 — Security Program Management and Oversight (14%)

- [ ] 5.1 Governance, risk, and compliance artifacts
- [ ] 5.2 Risk management processes and their organizational impact
- [ ] 5.3 Third-party risk assessment and management
- [ ] 5.4 Elements of effective security compliance
- [ ] 5.5 Audit and assessment activity concepts
- [ ] 5.6 Security awareness concepts

## Review & Practice

- [ ] Domain 1 consolidation/practice quiz
- [ ] Domain 2 consolidation/practice quiz
- [ ] Domain 3 consolidation/practice quiz
- [ ] Domain 4 consolidation/practice quiz
- [ ] Domain 5 consolidation/practice quiz
- [ ] Full-length practice exam #1
- [ ] Full-length practice exam #2
- [ ] Final weak-spot review
- [ ] **Sit the exam**

## Notes on prior experience overlap

Some sub-objectives build directly on work already documented elsewhere in
this portfolio, which should make those sessions faster:

- **1.1** (CIA, AAA, least privilege) — used constantly across the Google
  Cybersecurity Certificate and PortSwigger labs.
- **2.3 / 2.5** (injection attacks, scanning/enumeration indicators) — direct
  overlap with the [SQL injection labs](../../Labs/PortSwigger-Web-Security-Academy)
  and [HTB SQL Injection module](../../Labs/Hack-The-Box/SQL-Injection-Module).
- **4.7 / 4.8** (incident response, log/trace data, log parsing) — this is
  essentially what the
  [Log File Security Analyzer](../../Projects/Log-File-Security-Analyzer)
  project already does.
- **4.4** (SIEM concepts, log aggregation/alerting) — conceptually adjacent
  to the log analyzer project, just at enterprise scale.

Genuinely new areas to budget extra time for: PKI/certificates (1.3), cloud
architecture (3.1), IAM protocols like SAML/OAuth (4.5), and governance/risk/
compliance (5.1–5.4, 5.5).
