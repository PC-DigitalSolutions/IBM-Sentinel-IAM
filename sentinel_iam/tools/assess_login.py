"""
assess_login — Sentinel IAM tool (local prototype)

Scores a login event with the flag-based risk system defined in
tests/fixtures/iam_baselines.json and docs/knowledge/sentinel-response-playbook.md.

Flag weights
------------
  impossible_travel  +35
  ip_on_threat_list  +30
  new_device         +25
  off_hours          +10
  cap                100

Risk levels, tiers and the default first response (playbook section 3)
---------------------------------------------------------------------
  Critical (>=80) → APPROVAL_REQUIRED → revoke the active session and force a credential reset
  High     (>=50) → APPROVAL_REQUIRED → revoke the active session
  Medium   (>=25) → INVESTIGATE       → step-up MFA on the next sensitive action
  Low      (>=0)  → NORMAL            → no action, keep monitoring

Authentication-failure rule (playbook section 5)
-----------------------------------------------
  Failures for the account are counted in the 5 minutes up to and including the alert.
  2 or more failures flags the case. A flagged Low case ranks step-up MFA first.

Sentinel recommends. It never executes. Every response needs an analyst's approval,
and the bank's operations team carries it out.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from sentinel_iam.tools.get_live_threats import get_live_threats
from sentinel_iam.tools.analyze_signal import analyze_signal

# ---------------------------------------------------------------------------
# Tier labels
# ---------------------------------------------------------------------------
TIER_NORMAL = "NORMAL"
TIER_INVESTIGATE = "INVESTIGATE"
TIER_APPROVAL_REQUIRED = "APPROVAL_REQUIRED"

# ---------------------------------------------------------------------------
# Flag weights — mirror iam_baselines.json scoring block exactly
# ---------------------------------------------------------------------------
FLAG_WEIGHTS: dict[str, int] = {
    "impossible_travel":  35,
    "ip_on_threat_list":  30,
    "new_device":         25,
    "off_hours":          10,
}
MAX_SCORE: int = 100

# Risk-level thresholds (descending order)
RISK_LEVELS: list[tuple[int, str]] = [
    (80, "Critical"),
    (50, "High"),
    (25, "Medium"),
    (0,  "Low"),
]

# Business hours fallback when the user profile is unknown (UTC)
DEFAULT_HOURS_START: int = 9
DEFAULT_HOURS_END: int = 17

# Authentication-failure rule (playbook section 5). Settled Oct 15, 2026.
FAILURE_WINDOW_MINUTES: int = 5
FAILURE_FLAG_THRESHOLD: int = 2

# The four responses in the playbook (section 4)
ACTION_REVOKE_AND_RESET = "Revoke the active session and force a credential reset"
ACTION_REVOKE = "Revoke the active session"
ACTION_STEP_UP_MFA = "Step-up MFA on the next sensitive action"
ACTION_MONITOR = "No action, keep monitoring"

CANDIDATE_ACTIONS: list[str] = [
    ACTION_REVOKE_AND_RESET,
    ACTION_REVOKE,
    ACTION_STEP_UP_MFA,
    ACTION_MONITOR,
]

# Ranking per risk level: the playbook default first, then the rest.
_RANKING: dict[str, list[str]] = {
    "Critical": [ACTION_REVOKE_AND_RESET, ACTION_REVOKE, ACTION_STEP_UP_MFA, ACTION_MONITOR],
    "High":     [ACTION_REVOKE, ACTION_REVOKE_AND_RESET, ACTION_STEP_UP_MFA, ACTION_MONITOR],
    "Medium":   [ACTION_STEP_UP_MFA, ACTION_REVOKE, ACTION_MONITOR, ACTION_REVOKE_AND_RESET],
    "Low":      [ACTION_MONITOR, ACTION_STEP_UP_MFA, ACTION_REVOKE, ACTION_REVOKE_AND_RESET],
    "Low+flag": [ACTION_STEP_UP_MFA, ACTION_MONITOR, ACTION_REVOKE, ACTION_REVOKE_AND_RESET],
}

# What each response leaves open (playbook section 4)
_RISK_LEFT_OPEN: dict[str, str] = {
    ACTION_REVOKE_AND_RESET: "Lowest risk left open; the highest customer impact (sign-out plus a verified reset).",
    ACTION_REVOKE: "A stolen password still works for the next sign-in.",
    ACTION_STEP_UP_MFA: "If the password and the second factor are both compromised, the attacker passes.",
    ACTION_MONITOR: "If the signals are wrong, the session continues.",
}

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _parse_ts(ts: str) -> datetime | None:
    """Parse an ISO-8601 UTC timestamp; return None on failure."""
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None


def _score_flags(flags: list[str]) -> int:
    """Sum flag weights, capped at MAX_SCORE."""
    return min(sum(FLAG_WEIGHTS.get(f, 0) for f in flags), MAX_SCORE)


def _risk_level(score: int) -> str:
    for threshold, level in RISK_LEVELS:
        if score >= threshold:
            return level
    return "Low"


def _tier(level: str, failure_flag: bool) -> str:
    if level in ("Critical", "High"):
        return TIER_APPROVAL_REQUIRED
    if level == "Medium" or failure_flag:
        return TIER_INVESTIGATE
    return TIER_NORMAL


def _is_off_hours(timestamp: str, user_profile: dict[str, Any] | None) -> bool:
    """
    True when the login hour (UTC) falls outside the user's usual hours.
    usual_hours_utc is [start, end); end is exclusive.
    """
    dt = _parse_ts(timestamp)
    if dt is None:
        return False
    hours = (user_profile or {}).get("usual_hours_utc", [DEFAULT_HOURS_START, DEFAULT_HOURS_END])
    start, end = hours[0], hours[1]
    return not (start <= dt.hour < end)


def count_account_failures(
    records: list[dict[str, Any]],
    user_id: str,
    anchor_ts: datetime,
    window_minutes: int = FAILURE_WINDOW_MINUTES,
) -> int:
    """
    Count failed sign-ins for one account with
    anchor_ts - window_minutes <= failure_ts <= anchor_ts.
    Failures after the alert do not count.
    """
    count = 0
    for record in records:
        if str(record.get("outcome", "failure")).lower() == "success":
            continue
        if record.get("user_id") != user_id:
            continue
        ts = _parse_ts(record.get("timestamp", ""))
        if ts is None:
            continue
        delta_min = (anchor_ts - ts).total_seconds() / 60
        if 0 <= delta_min <= window_minutes:
            count += 1
    return count


def _rank_actions(level: str, flags: list[str], failure_flag: bool) -> list[dict[str, Any]]:
    """Rank the four playbook responses, default first, each with a reason."""
    key = "Low+flag" if (level == "Low" and failure_flag) else level
    order = _RANKING[key]
    signals = ", ".join(f.replace("_", " ") for f in flags) or "no risk signals"
    ranked: list[dict[str, Any]] = []
    for i, action in enumerate(order):
        if i == 0:
            if key == "Low+flag":
                reason = (f"Playbook 5: {FAILURE_FLAG_THRESHOLD} or more failed sign-ins in "
                          f"{FAILURE_WINDOW_MINUTES} minutes flag a Low case, so step-up MFA ranks first.")
            else:
                reason = f"Playbook 3: default response for {level} risk ({signals})."
        else:
            reason = f"Ranks below the {level} default. Risk left open: {_RISK_LEFT_OPEN[action]}"
        ranked.append({"rank": i + 1, "action": action, "reason": reason})
    return ranked


_HANDOFF_STEPS: dict[str, list[str]] = {
    ACTION_REVOKE_AND_RESET: [
        "Operations ends the active session for {user}.",
        "Operations invalidates the session tokens.",
        "Operations sends a credential reset through the registered out-of-band channel.",
        "Operations notifies the account holder and logs the incident in the SIEM.",
    ],
    ACTION_REVOKE: [
        "Operations ends the active session for {user}.",
        "Operations invalidates the session tokens.",
        "Operations logs the incident in the SIEM.",
    ],
    ACTION_STEP_UP_MFA: [
        "Operations sets a step-up MFA requirement on the next sensitive action for {user}.",
        "Operations logs the case in the SIEM.",
    ],
    ACTION_MONITOR: [
        "No change to the session for {user}; the case stays on record.",
    ],
}


def _build_approval_gate_output(
    user_id: str,
    risk_score: int | None,
    risk_level: str,
    ranked_actions: list[dict[str, Any]],
    flags: list[str],
) -> str:
    """Format the approval-gate block. Nothing in it is executed by Sentinel."""
    top_action = ranked_actions[0]["action"] if ranked_actions else "None: evidence incomplete"
    flag_str = ", ".join(flags) if flags else "none"
    score_str = "no score" if risk_score is None else f"score {risk_score}"
    steps = [s.format(user=user_id) for s in _HANDOFF_STEPS.get(top_action, [])]
    if not steps:
        steps = ["Analyst checks the alert input and re-runs the assessment."]
    lines = [
        f"CASE: {user_id} | {score_str} ({risk_level})",
        f"SENTINEL DECISION: recommend '{top_action}'",
        f"WHY: flags: {flag_str}.",
        "SOLUTION READY: carried out by the operations team only after approval. Sentinel executes nothing.",
        *[f"  {i}. {s}" for i, s in enumerate(steps, 1)],
        "STATUS: AWAITING ANALYST APPROVAL [Approve] [Override] [Reject]",
    ]
    return "\n".join(lines)


def _evidence_gap_result(user_id: str, error: str, missing: list[str], **extra: Any) -> dict[str, Any]:
    """
    A tool failed or the input is invalid. Assign no risk level (playbook 6:
    never decide without the evidence) and hand the case to the analyst.
    """
    result: dict[str, Any] = {
        "user_id": user_id,
        "tier": TIER_APPROVAL_REQUIRED,
        "risk_score": None,
        "risk_level": "Undetermined",
        "flags": ["tool_failure"],
        "escalation_signals": ["tool_failure"],
        "ranked_actions": [],
        "error": error,
        "missing_evidence": missing,
        **extra,
    }
    result["approval_gate_output"] = _build_approval_gate_output(
        user_id, None, "Undetermined", [], ["tool_failure"],
    )
    return result


# ---------------------------------------------------------------------------
# Public tool function
# ---------------------------------------------------------------------------

def assess_login(
    login_event: dict[str, Any],
    login_history: list[dict[str, Any]],
    auth_failure_log: list[dict[str, Any]],
    user_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Assess the risk of a login event.

    Parameters
    ----------
    login_event : dict with keys
        user_id, timestamp, source_ip, geolocation, device_id, auth_method, outcome
    login_history     : previous successful logins for this user
    auth_failure_log  : recent authentication events ({user_id, timestamp, outcome})
    user_profile      : optional user record from iam_baselines.json

    Returns
    -------
    dict with keys
        user_id, tier, risk_score (int or None), risk_level, flags, escalation_signals,
        auth_failures_in_window, auth_failure_window_minutes, failure_flag,
        ranked_actions [{rank, action, reason}], evidence,
        approval_gate_output (APPROVAL_REQUIRED only),
        error / missing_evidence (evidence gaps only)
    """
    required = ("user_id", "timestamp", "source_ip", "geolocation",
                "device_id", "auth_method", "outcome")
    missing_fields = [f for f in required if f not in login_event]
    if missing_fields:
        return _evidence_gap_result(
            login_event.get("user_id", "UNKNOWN"),
            f"missing required fields in login_event: {missing_fields}",
            missing_fields,
        )

    user_id: str = login_event["user_id"]
    timestamp: str = login_event["timestamp"]
    source_ip: str = login_event["source_ip"]

    anchor_ts = _parse_ts(timestamp)
    if anchor_ts is None:
        return _evidence_gap_result(user_id, f"unparseable timestamp: {timestamp!r}", ["timestamp"])

    # --- authentication-failure rule (playbook 5) --------------------------
    failures = count_account_failures(auth_failure_log, user_id, anchor_ts)
    failure_flag = failures >= FAILURE_FLAG_THRESHOLD
    failure_fields = {
        "auth_failures_in_window": failures,
        "auth_failure_window_minutes": FAILURE_WINDOW_MINUTES,
        "failure_flag": failure_flag,
    }

    # --- call tools ---------------------------------------------------------
    tool_errors: list[str] = []
    missing_evidence: list[str] = []
    threat_result: dict[str, Any] = {}
    signal_result: dict[str, Any] = {}

    try:
        threat_result = get_live_threats(source_ip)
        if "error" in threat_result:
            tool_errors.append(f"get_live_threats: {threat_result['error']}")
            missing_evidence.append("live_threat_data")
    except Exception as exc:  # noqa: BLE001
        tool_errors.append(f"get_live_threats raised: {exc}")
        missing_evidence.append("live_threat_data")

    try:
        signal_result = analyze_signal(
            user_id=user_id,
            source_ip=source_ip,
            geolocation=login_event["geolocation"],
            device_id=login_event["device_id"],
            timestamp=timestamp,
            login_history=login_history,
        )
        if "error" in signal_result:
            tool_errors.append(f"analyze_signal: {signal_result['error']}")
            missing_evidence.append("signal_analysis")
    except Exception as exc:  # noqa: BLE001
        tool_errors.append(f"analyze_signal raised: {exc}")
        missing_evidence.append("signal_analysis")

    if tool_errors:
        log.warning("assess_login: tool failure(s) for %s: %s", user_id, tool_errors)
        return _evidence_gap_result(
            user_id,
            "Tool failure: evidence incomplete, so no risk level is assigned. "
            f"The analyst decides. Details: {'; '.join(tool_errors)}",
            missing_evidence,
            **failure_fields,
        )

    # --- build flags --------------------------------------------------------
    flags: list[str] = []
    if signal_result.get("impossible_travel"):
        flags.append("impossible_travel")
    if threat_result.get("match_found"):
        flags.append("ip_on_threat_list")
    if signal_result.get("new_device"):
        flags.append("new_device")
    if _is_off_hours(timestamp, user_profile):
        flags.append("off_hours")

    # --- score, tier, ranking ----------------------------------------------
    risk_score = _score_flags(flags)
    risk_level = _risk_level(risk_score)
    tier = _tier(risk_level, failure_flag)
    ranked_actions = _rank_actions(risk_level, flags, failure_flag)

    result: dict[str, Any] = {
        "user_id": user_id,
        "tier": tier,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "flags": flags,
        "escalation_signals": flags,   # alias kept for compatibility
        **failure_fields,
        "ranked_actions": ranked_actions,
        "evidence": {
            "login_event": login_event,
            "threat_intelligence": threat_result,
            "signal_analysis": signal_result,
        },
    }

    if tier == TIER_APPROVAL_REQUIRED:
        result["approval_gate_output"] = _build_approval_gate_output(
            user_id, risk_score, risk_level, ranked_actions, flags,
        )

    log.info("assess_login: user=%s score=%d level=%s tier=%s flags=%s failures=%d",
             user_id, risk_score, risk_level, tier, flags, failures)
    return result
