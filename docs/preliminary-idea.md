Sentinel IAM: an AI agent on IBM watsonx Orchestrate that helps a bank's security analyst handle a suspicious login in about a minute instead of about an hour. A human approves every action.

Problem: When a bank flags a suspicious login, an analyst checks location, device, IP reputation and active attack campaigns by hand. Alerts wait 55 minutes on average before pickup, and an investigation takes about 75 minutes (Prophet Security 2026). Attackers using stolen credentials can break out in 29 minutes (CrowdStrike 2026). About 28% of alerts are never investigated, and a financial-services breach costs $6.3M on average (IBM 2026).

Target user: A SOC analyst at a bank or credit union who handles identity and access alerts.

Solution: Sentinel is a single agent. Given a login alert, it:
1. Gathers evidence by choosing among three tools: assess_login (location, device and failed-login checks against the user's baseline), get_live_threats (banking threat feed) and analyze_signal (IP analysis).
2. Rates the risk as Low, Medium, High or Critical, citing the evidence.
3. Ranks possible responses best to worst, each with a reason, using a bank response playbook.
4. Waits for the analyst to approve or reject. It recommends and never acts on its own.

Why it's different: Sentinel sits between raw alert noise and full automation that banks won't accept. It gathers evidence in seconds and hands the analyst a ranked decision ready for approval, matching how teams adopt AI today: 44% use AI that recommends while a human acts.

IBM technology: The agent, tools and knowledge base run on watsonx Orchestrate, built with IBM Bob. The backend is a FastAPI service. All data is fictional.

Status: Research and design are done. The assess_login tool is live, and a local prototype passes 21 of 21 tests. Next: the threat feed, loading into Orchestrate, and a 12-scenario test pass.
