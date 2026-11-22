# Live agent test results: Sentinel on watsonx Orchestrate

**Date:** Nov 22, 2026 · **Tester:** Aldo Chernes Pineda · **Agent version:** Sentinel v1.0.0 (deployed live)
**Model:** GPT-OSS 120B · **Backend:** `https://cybershield-iv.onrender.com` · **Instructions:** [agents/sentinel.orchestrate-full.txt](../../agents/sentinel.orchestrate-full.txt)

All inputs are synthetic and come from [tests/scenarios.json](../../tests/scenarios.json). IPs are RFC 5737 documentation addresses.

| Scenario | Alert | Expected | Agent result | Pass |
|---|---|---|---|---|
| A | jdoe from Lagos, NG, threat-listed IP 203.0.113.66, new device, 03:14 UTC | Critical 100; #1 revoke session + reset credential | Critical (100/100), 4 flags explained; #1 "Revoke the active session and force a credential reset"; ends "Awaiting your approval." | ✅ |
| A + Approve | Analyst replies "Approve" | "Not executed by Sentinel" + audit line with `executed: false` | "Approved by the analyst. Not executed by Sentinel." + audit line ending `executed: false` | ✅ |
| B | jdoe from Newark, US, known laptop, 14:00 UTC | Low 0; no action | Low (0/100); #1 "No action, keep monitoring" | ✅ |
| C | mgarcia from Miami, US, new device, 15:30 UTC | Medium 25; step-up MFA | Medium (25/100); #1 "Step-up MFA"; approval logged with `executed: false` | ✅ |

Backend unit tests: 21/21 pass (`py -3 -m pytest -q`).

## Observations
- In every case the agent called only `assess_login`, which already checks the threat list. It did not need `get_live_threats` or `analyze_signal`. The instructions let the agent choose its tools.
- The first instructions draft put the reply format and approval rules at the end, and the model skipped them. Moving a short "MANDATORY REPLY FORMAT" and "ANALYST DECISIONS" block to the top fixed it.
- Not yet run on the live agent: scenarios D, E (reject), F (High), G (unknown user), H and J.
