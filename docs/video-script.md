# Sentinel IAM: 3-minute video script

**Setup before recording (5 min):**
- Open Orchestrate → Sentinel → **Live** chat (or Draft Preview), and start a fresh chat.
- Open the architecture image: `docs/guides/img/architecture.png`
- Open the GitHub repo page in another tab.
- Record with **Win+Alt+R** (stop with Win+Alt+R again). The file saves to `Videos\Captures`.
- Upload to YouTube as **Unlisted**, then paste that link in the form.

---

**0:00–0:30 · Problem** (show the GitHub README)
"Hi, I'm Aldo from Team Bastion. When a bank sees a suspicious login, a security analyst checks the location, device, IP and threat activity by hand. That takes 55 to 75 minutes per alert, and credential abuse appears in 39% of breaches. Too slow, and an attacker gets in. Too harsh, and a real customer is locked out of their money."

**0:30–0:50 · Solution** (show architecture.png)
"Sentinel is one AI agent on IBM watsonx Orchestrate. It gathers evidence with its tools, explains the risk, ranks the responses with a reason for each, and a human approves every action. Sentinel never executes anything itself."

**0:50–1:50 · Demo: Critical** (Orchestrate chat), paste:
`New alert: user_id jdoe, ip 203.0.113.66, device_id win-unknown-7f2, geo Lagos, NG, timestamp 2026-10-02T03:14:00Z`
"3 AM, from Lagos, on an unknown device and a threat-listed IP. This user normally signs in from Newark during the day."
→ Point at: **Critical 100/100**, the reasons, **#1 revoke session + reset credential**, "Awaiting your approval."
Type `Approve` → point at **"Not executed by Sentinel"** and **executed: false**: "The human decides, and there's an audit record."

**1:50–2:20 · Demo: Low** (reset chat), paste:
`New alert: user_id jdoe, ip 198.51.100.20, device_id win-jdoe-laptop, geo Newark, US, timestamp 2026-10-02T14:00:00Z`
"Same user, home city, own laptop, daytime: Low, no action. Analysts only spend time on real threats."

**2:20–2:45 · How we built it** (GitHub: bob_sessions folder or test results file)
"We built the scoring tool and tests with IBM Bob, reused our existing FastAPI backend, and imported the tools into Orchestrate from an OpenAPI spec. Critical, Low, Medium and the approval step all pass. All data is synthetic."

**2:45–3:00 · Close**
"Sentinel: from an hour to under a minute, with a human always in control. Thank you."

Keep it **under 3:00**. If you go over, shorten the Low demo.
