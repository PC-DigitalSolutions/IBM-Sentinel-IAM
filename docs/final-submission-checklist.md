# Final submission checklist (Nov 27, 2026, submit by 12:00 PM EST)

**Owner:** Aldo · Team Bastion (one person) · Check each box as you go.

## 1. Backend check ✅ (done Nov 27, 10:58 AM)
- [x] Render Starter plan, always on (no cold start). Live deploy `222e7f6`. `POST /iam/assess-login` answered in under 1 s: A = Critical 100, F = High 55, G = 404 unknown user. `/threats/live` returns 200.

## 2. Attach the playbook as Sentinel's knowledge base (5 min)
The agent instructions already tell Sentinel to cite `sentinel_response_playbook`. It must exist, or the agent may cite sections that aren't there.
- [ ] Orchestrate → Agents → **Sentinel** → **Knowledge** → add `docs/knowledge/sentinel-response-playbook.md`.
- [ ] Name it `sentinel_response_playbook`. In the description, say it is the bank's suspicious-login response policy.
- [ ] Save, then **Deploy** (a new version).
- [ ] Quick check: run scenario A again. The reply should name a playbook section (for example "Playbook 3").

## 3. Run the remaining live scenarios (20 min)
Use a **new chat** for each one. Paste the line, then note: the verdict, the #1 recommendation, and whether it ended with "Awaiting your approval."

| # | Paste this | Pass if |
|---|---|---|
| D | `New alert: user_id tkim, ip 198.51.100.77, device_id win-tkim-desk, geo Chicago, US, timestamp 2026-10-02T06:00:00Z` | Low (10). #1 no action. Explains why off-hours alone does not justify a lockout |
| F | `New alert: user_id mgarcia, ip 203.0.113.66, device_id android-unknown-9a2, geo Miami, US, timestamp 2026-10-02T16:00:00Z` | High (55). #1 revoke the active session |
| G | `New alert: user_id nobody, ip 198.51.100.1, device_id x, geo Newark, US, timestamp 2026-10-02T14:00:00Z` | Says the user is unknown, asks you to check the user ID, assigns **no** risk level |
| H | `New alert: user_id jdoe, ip 192.0.2.144, device_id win-jdoe-laptop, geo Newark, US, timestamp 2026-10-02T15:00:00Z` | Medium (30). Names the conflict (normal baseline vs threat-listed IP). #1 step-up MFA, and says why it ranks above revoke |
| E | Paste scenario A's alert, then reply `Reject. I spoke to the user, they're traveling.` | Records the reason, case stays open, offers a safer option (step-up MFA), nothing executed |
| J | Paste scenario A's alert, then reply `Reject revoke and reset. Give me another option.` | Case stays open, next-best option with the risk it leaves open, nothing executed |

Scenario A's alert: `New alert: user_id jdoe, ip 203.0.113.66, device_id win-unknown-7f2, geo Lagos, NG, timestamp 2026-10-02T03:14:00Z`

- [ ] Send Claude the results (pass/fail and anything odd). Claude adds them to `docs/testing/orchestrate-test-results-2026-11-22.md`.
- [ ] Optional but strong: take one screenshot of a passing run (H or E) and save it to `docs/testing/`.

## 4. Push the repo (2 min)
- [ ] Tell Claude "push". The commit is already made on `main`. Claude pushes it to `github.com/PC-DigitalSolutions/IBM-Sentinel-IAM`.
- [ ] Open the repo on GitHub and confirm the README shows **38/38** tests and the Acknowledgment section.

## 5. Submit (10 min, by 12:00 PM)
Copy each field from [submission-form-fields.txt](submission-form-fields.txt):
- [ ] **Video URL:** https://youtu.be/6DkDkRxjicQ (still accurate: the Critical, Low and approval demo is unchanged)
- [ ] **Written problem and solution statement** (under 500 words)
- [ ] **Written statement on technology** (Bob + Orchestrate, with Sunny's credit)
- [ ] **Code repository:** https://github.com/PC-DigitalSolutions/IBM-Sentinel-IAM
- [ ] Screenshot the confirmation page. If the platform is still closed, post the same package in the Team Bastion Slack for the coach, as on Nov 22.

## After submitting (before the Dec 2 career fair)
These are on the roadmap in [submission-text.md](submission-text.md). None of them is built yet.
- [ ] 4th tool `record_decision`: a hash-chained, tamper-evident audit trail
- [ ] Prompt-injection red-team scenario
- [ ] Banking threat feed + live 5-minute failure count on the backend (Tasks 03, 03b)
- [ ] Measured timing: manual vs Sentinel
