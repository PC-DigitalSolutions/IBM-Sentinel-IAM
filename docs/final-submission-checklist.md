# Final submission checklist (updated Nov 29, 2026)

**Owner:** Aldo · Team Bastion (one person) · Submit only when every box above "Submit" is checked.

## 1. Backend ✅
- [x] Render Starter plan, always on. Live deploy `222e7f6`. `POST /iam/assess-login` answers in under 1 s.

## 2. Orchestrate agent (eu-de, "watsonx-Hackathon Orchestrate" → Sentinel) ✅
- [x] Knowledge: `sentinel_response_playbook` ([.txt](knowledge/sentinel-response-playbook.txt); .md is rejected)
- [x] Behavior → Instructions: the latest [sentinel.orchestrate-full.txt](../agents/sentinel.orchestrate-full.txt) (Nov 29: tool names, 4-action ranking, threat-feed rule, no-recommendation rule, 4-line reject)
- [x] Behavior → Guidelines: the 6 in [sentinel.guidelines.md](../agents/sentinel.guidelines.md) (guidelines 2 and 5 updated Nov 29)
- [ ] **Deploy** so the live version matches the draft you tested

## 3. Live scenarios ✅ (Nov 28–29)
- [x] A, D, F, G, H, E/J and M pass. Results: [orchestrate-test-results-2026-11-22.md](testing/orchestrate-test-results-2026-11-22.md)
- [ ] Optional: screenshot M (prompt injection) and E/J (reject format) into `docs/testing/`

## 4. Push the repo
- [ ] Tell Claude "push", then check the README on GitHub

## 5. Video
- [ ] Decide: keep https://youtu.be/6DkDkRxjicQ, or re-record to show the prompt-injection catch (M) and the reject flow (E/J). Those are the new features a judge won't see in the old video.

## 6. Submit
Copy each field from [submission-form-fields.txt](submission-form-fields.txt): video URL, problem/solution statement (465 words), technology statement, repo URL https://github.com/PC-DigitalSolutions/IBM-Sentinel-IAM. Screenshot the confirmation page.

## After submitting (before the Dec 2 career fair)
- [ ] 4th tool `record_decision`: a hash-chained, tamper-evident audit trail
- [ ] Banking threat feed + live 5-minute failure count on the backend (Tasks 03, 03b)
- [ ] Measured timing: manual vs Sentinel
