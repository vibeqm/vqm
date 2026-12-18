# VibeQM records in a SOC 2 audit v0.4.12

Version 0.4.12, 2026-12-18. Part of the Vibe Quality Model: [vibeqm.com](https://vibeqm.com).

A SOC 2 report is an independent accountant's opinion on a company's controls over a
service: security always, and availability, processing integrity, confidentiality
and privacy when the company includes them. It covers the whole company: its people,
its offices, its vendors, its customers' data. VibeQM covers how the software is made
when an AI agent writes most of it. So VibeQM is **not a SOC 2 report, not a
substitute for one and not a way to be "SOC 2 ready"**: it is a source of records an
auditor can test, mostly for change management, monitoring and the engineering side
of security.

The criteria are the AICPA's Trust Services Criteria. They are described here in our
own words and named by their common labels only; read the AICPA's text for the
criteria themselves. VibeQM is not affiliated with the AICPA.

## 1. What VibeQM records answer

"Strong" means the VibeQM records at that level are the evidence an auditor samples
for the area. "Partial" means they answer the engineering part and the company must
answer the rest.

| Area (common label) | What the auditor looks for, in our words | VibeQM records | Level | Coverage |
|:--|:--|:--|:-:|:--|
| Change management (CC8) | Every change is authorized, designed, tested, approved and recorded before it reaches production | Requirements with acceptance criteria; peer-review records for every push or pull request; blocking checks and their failure records; the merge path that can refuse a change; change trailers (`Requirement:`, `Decision:`, `Origin:`); change requests with impact analysis for high-risk changes; verification and validation record per release; provenance (which model wrote, which reviewed) | 2–3 | Strong |
| Monitoring of controls (CC4) | The company checks that its controls work and fixes what doesn't | The monthly audit that can fail; gate proof records (each check seen catching a planted fault); the reviewer's planted-fault drill; `VibeQM/metrics/NUMBERS.md`; control charts and limits | 3–4 | Strong for engineering controls |
| Control activities (CC5) | Controls are chosen, written down and built into the technology | One written standard; critical rules each mapped to the hook, check or permission that enforces it; guardrail changes approved by a person | 3 | Partial: engineering only |
| Risk assessment (CC3) | Risks to the service are found, rated and answered, including changes that bring new risk | Risk register; risk classes for changes; threat models for high-risk changes; weighted decision matrices for high-risk design choices | 3 | Partial: no company-wide or fraud risk |
| Logical access (CC6) | Access is granted on need, authenticated, reviewed and removed; data is protected in transit and at rest | Agent deny rules; production credentials kept from the agent; secrets in a secret manager; the **access register** with quarterly reviews, a second factor for people, scoped and expiring agent and CI keys; encryption stated in the **data classification** | 2–3 | Partial: no physical access, no device management |
| System operations (CC7) | Vulnerabilities and anomalies are found; incidents are handled and learned from | Security review before every push; secret, dependency and container scanning; update windows for security patches; monitoring and alerting; incident response runbook; blameless postmortems; lessons log; security findings as a Level 4 number | 2–4 | Partial: the company's security monitoring is outside |
| Vendor risk (CC9) | Outside services that touch the system or its data are known and assessed | The **vendor register** (AI companies first, their security reports, whether they train on the data); the data boundary; software inventory (SBOM); agent plug-ins pinned and added as high-risk changes; license check on generated code | 3 | Partial: no contracts, no business-continuity plan |
| Communication (CC2) | People inside and customers outside know the commitments and how to report problems | Rules files and the standard for the team and the agent; the **security contact** and the customer incident notice | 2–3 | Partial: no system description for customers |
| Control environment (CC1) | Integrity, oversight, structure, competent people, accountability | An owner named for every change; the training record; decisions recorded with who decided | 2–3 | Gap: no code of conduct, background checks or oversight body |
| Availability (A1) | Capacity is planned; data is backed up; recovery is tested | Backups with tested restores; rollback drill; service-level objectives and time to restore service | 3–4 | Partial: no capacity plan, no disaster-recovery test |
| Processing integrity (PI1) | The system processes data completely, correctly and on time | Requirements with testable acceptance criteria; tests; acceptance in staging; escaped defects as a Level 4 number | 2–4 | Partial: no checks on live inputs and outputs |
| Confidentiality (C1) | Confidential information is identified, protected and disposed of | **Data classification and retention**; the data boundary | 3 | Partial |
| Privacy (P) | Personal information is collected, used, kept, disclosed and deleted as the notice promises | The data boundary keeps personal data from AI companies; the data classification names it and its retention | 3 | Gap: no privacy notice, consent or access requests |

## 2. What VibeQM leaves to the company

The people controls (hiring, background checks, a code of conduct, security awareness
training for everyone), management and board oversight, office and device security,
contracts with customers and vendors, business continuity and disaster recovery, the
privacy program, and the system description the auditor reports on. A SOC 2 audit
needs all of them; VibeQM asks for none of them, because none of them depends on
whether an AI writes the code.

## 3. How to use the records in an audit

- **Type 2 needs history.** A Type 2 report tests controls over a period, often three
  to twelve months. VibeQM's records accumulate from the first day (the Level 2 push
  reviews, the change trailers kept as a head start), so a team that starts early has
  the period's change-management evidence already written.
- **Give the auditor the records, not the level.** A VibeQM level is a summary; the
  auditor samples changes. Point them to the push-review records, the trailers, the
  audit reports and the access reviews.
- **Wording.** Say "VibeQM records our auditor tested", never "SOC 2 compliant" or
  "SOC 2 ready" because of VibeQM.
