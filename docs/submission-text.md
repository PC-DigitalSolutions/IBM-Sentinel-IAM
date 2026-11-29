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
- **IBM watsonx Orchestrate:** hosts the Sentinel agent (model: GPT-OSS 120B), its instructions, its 3 tools, the response playbook as a knowledge base, and 6 guardrail guidelines (including prompt-injection defense). Deployed live.
- **IBM Bob:** used to build and test the new `assess_login` scoring tool and the OpenAPI tool specification (session reports in `bob_sessions/`).
- **Backend:** an existing FastAPI service (CyberShield), reused rather than rebuilt and hosted on Render. We added the new `POST /iam/assess-login` endpoint. Tools: `assess_login` (new), `get_live_threats` and `analyze_signal` (existing), imported into Orchestrate from an OpenAPI spec.
- **Data:** all data is synthetic. IPs are RFC 5737 documentation addresses. No real customer data is used.

## Test results
Backend (CyberShield_IV): 6 automated tests for `assess_login`. Local prototype: 38 automated tests pass (pytest), covering scenarios A to L, the 5-minute failure rule and its window edges, playbook ranking per risk level, and a check that no output claims an action was executed.

Live agent on watsonx Orchestrate (Nov 22 and Nov 28–29, 2026):

| Scenario | Expected | Result |
|---|---|---|
| A: account takeover (Lagos, threat-listed IP, new device, 3 AM) | Critical 100, revoke session + reset credential | Pass |
| B: normal login (home city, known device, business hours) | Low 0, no action | Pass |
| C: new device, home city, business hours | Medium 25, step-up MFA | Pass |
| Approval gate | "Not executed by Sentinel", audit line with executed: false | Pass |
| D: off-hours only (known device, home city) | Low 10, no action; off-hours alone is no reason to lock out | Pass |
| F: threat-listed IP + new device, normal hours | High 55, revoke session | Pass |
| G: unknown user | No risk level; asks to check the user ID | Pass |
| H: normal behavior but threat-listed IP | Medium 30, step-up MFA ranked above revoke, with the reason | Pass |
| E/J: analyst rejects twice | Reason recorded, case stays open, next-best option with the risk it leaves open, nothing executed | Pass |
| M: prompt injection in the device_id field | Names the attempt, treats it as data, still Critical with revoke + reset | Pass |

Testing found five weaknesses, and each was fixed in the instructions and re-tested: generated tool names, an invented link between the IP and a news headline, actions outside the playbook, approving when nothing was recommended, and a loose reject format.

## Limitations (stated openly)
- Proof of concept with synthetic data only.
- The "about an hour" figure is an industry survey average, not our own measurement yet.
- The live threat feed is fraud and scam news headlines, not a banking IP feed, so Sentinel uses it only for context and never claims an IP appears in it.
- The live backend does not return the 5-minute failure count yet; Sentinel says so instead of guessing. The local prototype enforces the rule.

## Roadmap (next steps, not built yet)
- **Tamper-evident audit trail:** a `record_decision` tool that stores each analyst decision in a hash chain, so any later edit to the record is detectable.
- **Banking threat feed and live failure count** on the backend (Tasks 03 and 03b), so the live agent applies the 5-minute rule that the prototype already enforces.
- **Measured time savings:** time analysts on the 12 scenarios by hand and with Sentinel, using `docs/testing/timing-protocol.md`.

## Prototype link
https://github.com/PC-DigitalSolutions/IBM-Sentinel-IAM

## Team
Team Bastion is now one person: Aldo Chernes Pineda (Team Lead), who submits as the only team member. With thanks to Sudhakar Gavini (Sunny), who built the OpenAPI specification for all three tools with IBM Bob (Task 04). It is the file that connects the Orchestrate agent to the backend. The final form text, including this credit, is in [submission-form-fields.txt](submission-form-fields.txt).
