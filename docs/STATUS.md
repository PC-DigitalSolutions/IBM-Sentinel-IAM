# Project status

**Last updated:** Nov 27, 2026 · **Updated by:** Aldo

This is the one place to check what's done and what's next. **When you finish, start or get blocked on something, update this file in the same commit.** Older status docs in `docs/team/` are history; this file replaces them.

---

## Team

**Team Bastion is now one person:** Aldo Chernes Pineda, Team Lead and the only team member on the competition platform. Sudhakar Gavini (Sunny) is credited as a contributor for Task 04. The other members did not contribute to the build.

| Person | Contribution |
|---|---|
| Aldo Chernes Pineda | Design, research, Task 02, prototype, agent instructions, Task 05 (Orchestrate agent built, tested, deployed), written deliverables, video |
| Sudhakar Gavini (Sunny), contributor | Task 04: OpenAPI spec for the three tools (Nov 6) |

---

## Build tasks

Each task has a prompt file in [bob-tasks/](bob-tasks/). Do them in order: later tasks depend on earlier ones.

| # | Task | Repo | Owner | Target | Status | Evidence |
|---|---|---|---|---|---|---|
| 01 | Repo scaffold + `AGENTS.md` | this | Aldo | Sep 30 | ✅ Done | Commit history |
| 02 | `POST /iam/assess-login` + tests | CyberShield_IV | Aldo | Oct 3 | ✅ Done (6/6 tests, live on Render) | `bob_sessions/aldo-task-02-2026-10-03.png` |
| — | Local prototype `sentinel_iam/` | this | Aldo | Oct 4 | ✅ Done; aligned Nov 27 to the 5-minute rule and recommend-only approvals (38/38 tests) | `bob_sessions/aldo-task-02-prototype-2026-10-04.png` |
| 03 | Re-point threat feed to banking | CyberShield_IV | QA | Oct 21 | ⬜ To do | |
| 03b | 5-minute failure flag in `assess_login` (backend **and** prototype) | both | QA | Oct 22 | ⬜ To do | |
| 04 | OpenAPI spec + import 3 tools into Orchestrate | this | QA (Sunny); import by Aldo | Oct 23 | ✅ Done Nov 6 (spec), Nov 22 (import) | `bob_sessions/sudhakar-task-04-2026-11-06.png` |
| 05 | Sentinel agent in Orchestrate | this | Aldo | Oct 27 | ✅ Deployed live Nov 22 | `agents/sentinel.orchestrate-full.txt`, `docs/testing/orchestrate-test-results-2026-11-22.md` |
| — | Audit log record format | this | Tech Lead | Oct 29 | ⬜ To do | |
| 05b | Attach response playbook as knowledge base | this | Aldo | Oct 29 | ✅ Done Nov 28 | `docs/knowledge/sentinel-response-playbook.txt` |
| — | 6 guardrail guidelines + prompt-injection defense (scenario M) | this | Aldo | Nov 28 | ✅ Done Nov 29 | `agents/sentinel.guidelines.md` |
| 06 | Run scenarios live, fix, re-test | this | Aldo | **Nov 1** | ✅ Done Nov 29: A–H, E/J, M pass live | `docs/testing/orchestrate-test-results-2026-11-22.md` |
| — | Baseline timing: manual vs Sentinel | — | QA | Nov 4 | ⬜ To do | `docs/testing/timing-protocol.md` |

Status key: ⬜ To do · 🟦 In progress · ⛔ Blocked · ✅ Done

---

## Deliverables

| Deliverable | Owner | Draft | Final | Status |
|---|---|---|---|---|
| Demo script | Aldo | Nov 22 | Nov 22 | ✅ [video-script.md](video-script.md) |
| Oct 25 checkpoint deck | Comms | Oct 24 | Oct 25 | ⬜ Not delivered by the team |
| 3–5 analyst interviews | Research | Oct 21 start | Nov 1 | ⬜ |
| Persona + as-is journey (updated with interviews) | Research | | Nov 3 | ⬜ |
| White paper / procedure manual | Research | Nov 8 | Nov 20 | ⬜ |
| Technology statement | Aldo | Nov 22 | Nov 27 | ✅ [submission-form-fields.txt](submission-form-fields.txt) |
| Written problem + solution + prototype link | Aldo | Nov 22 | Nov 27 | ✅ [submission-form-fields.txt](submission-form-fields.txt) |
| 3-minute video | Aldo | Nov 22 | Nov 29 | ✅ https://youtu.be/qkgOH36p7Dc (2:58; adds the live prompt-injection test on v1.1.1. Earlier cut: https://youtu.be/6DkDkRxjicQ) |
| `bob_sessions/` screenshots from **every** member | Everyone (QA checks) | ongoing | Nov 21 | ✅ Aldo's and Sunny's sessions exported |

---

## Everyone's program requirements

| Member | 6 SkillsBuild courses + W6 deliverable (due Oct 25) | At least 1 Bob session exported |
|---|---|---|
| Aldo | ✅ (learning path 100%) | ✅ |
| Sunny (contributor) | — | ✅ |

---

## Timeline

| Date | Milestone |
|---|---|
| Oct 20 | Roles claimed |
| Oct 23 | 3 tools live in Orchestrate (Task 04) |
| **Oct 25** | **Mid-program checkpoint**: demo the Orchestrate agent if ready, otherwise the prototype (labeled as such). All courses + W6 deliverable due |
| Oct 27 | Agent handles scenario A end to end (Task 05) |
| **Nov 1** | All scenarios pass, tag `v1-tested`. Interviews done |
| Nov 4 | Timing numbers in. Career Fair (TBC) |
| **Nov 8** | **Agent frozen.** All drafts done |
| Nov 21 | Final checklist review, Aldo signs off |
| **Nov 22** | **Submission** |

---

## Known issues

| Issue | Where | Fix in |
|---|---|---|
| Plain `pytest` fails if a stray nested copy of the repo exists locally; use `pytest tests` | local folders | Delete the stray copy |
| Older team docs mention 4 agents, 3 members, 15-minute window | `docs/sentinel-iam-knowledge.md`, `docs/team/*` | Marked historical in [docs/README.md](README.md) |
| No primary research yet (no analyst interviews) | — | Research Lead |
| "60 min → under 1 min" not yet measured by us | — | Baseline timing |

---

## Open decisions

None right now. Add a row when something needs Aldo's sign-off (thresholds, actions, tool contracts, guardrails).

| Date raised | Question | Raised by | Decision | Decided on |
|---|---|---|---|---|
