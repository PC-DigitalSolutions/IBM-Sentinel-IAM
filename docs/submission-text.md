# Sentinel IAM — Submission text (Team Bastion)

Copy each section into the matching field of the submission form.

---

## Project name
Sentinel IAM

## One-line summary
Sentinel is an AI agent on IBM watsonx Orchestrate that triages suspicious bank logins in under a minute and recommends ranked responses that a human analyst approves.

## Problem
A Tier-2 analyst in a bank's Security Operations Center (SOC) needs about an hour to investigate one suspicious login by hand: checking the user's normal location, device and hours, looking up the IP, and deciding what to do. Industry surveys put this at 55 to 75 minutes per alert. Credential abuse appears in 39% of breaches (Verizon DBIR 2026). Slow triage gives attackers time to use a stolen account, and over-reacting locks real customers out.

## Solution
Sentinel is one AI agent built on IBM watsonx Orchestrate. Given a login alert (user, IP, device, location, time), it:
1. Chooses which tools to call to gather evidence. The core tool scores the login against the user's normal behavior and flags impossible travel, a threat-listed IP, a new device and off-hours access.
2. Assigns a risk level (Low, Medium, High or Critical) and explains why in plain language.
3. Presents ranked recommendations, best first, with a reason for each, following the bank's response policy (Low: monitor; Medium: step-up MFA; High: revoke session; Critical: revoke session and reset credential).
4. Waits for the analyst's approval. Sentinel never executes an action. Every decision ends with an audit line marked "executed: false".

## Technology statement
- **IBM watsonx Orchestrate:** hosts the Sentinel agent (model: GPT-OSS 120B), its instructions, and its 3 tools. Deployed live.
- **IBM Bob:** used to build and test the new `assess_login` scoring tool and the OpenAPI tool specification (session reports in `bob_sessions/`).
- **Backend:** an existing FastAPI service (CyberShield), reused rather than rebuilt and hosted on Render. We added the new `POST /iam/assess-login` endpoint. Tools: `assess_login` (new), `get_live_threats` and `analyze_signal` (existing), imported into Orchestrate from an OpenAPI spec.
- **Data:** all data is synthetic. IPs are RFC 5737 documentation addresses. No real customer data is used.

## Test results
Backend: 21 automated tests pass (pytest) against scenarios A to J.

Live agent on watsonx Orchestrate (Nov 22, 2026):

| Scenario | Expected | Result |
|---|---|---|
| A: account takeover (Lagos, threat-listed IP, new device, 3 AM) | Critical 100, revoke session + reset credential | Pass |
| B: normal login (home city, known device, business hours) | Low 0, no action | Pass |
| C: new device, home city, business hours | Medium 25, step-up MFA | Pass |
| Approval gate | "Not executed by Sentinel", audit line with executed: false | Pass |

## Limitations (stated openly)
- Proof of concept with synthetic data only.
- The "about an hour" figure is an industry survey average, not our own measurement yet.
- The response playbook is written into the agent's instructions; it is not yet attached as a separate knowledge base.
- In our tests the agent relied on `assess_login`, which already checks the threat list, and did not need the other two tools.

## Prototype link
https://github.com/PC-DigitalSolutions/IBM-Sentinel-IAM

## Team
Submitted by Aldo Chernes Pineda (Team Lead), the only team member. Sudhakar Gavini (Sunny) contributed the OpenAPI tool specification (Task 04). The final form text, including this credit, is in [submission-form-fields.txt](submission-form-fields.txt).
