"""Task graders for the Email Triage environment.

Each grader computes a score in [0.0, 1.0] based on the agent's
classifications vs. ground truth.
"""

from typing import Any, Dict, Optional

from email_triage.emails_data import GROUND_TRUTH, TASKS


def _str_match(predicted: Optional[str], expected: str) -> bool:
    if predicted is None:
        return False
    return predicted.strip().lower() == expected.strip().lower()


def _bool_match(predicted: Optional[bool], expected: bool) -> bool:
    if predicted is None:
        # Treat None as False — agent silence means "no" (e.g., not spam)
        return expected is False
    return predicted == expected


def grade_priority_classification(
    classifications: Dict[int, Dict[str, Any]],
) -> Dict[str, Any]:
    """Grade the easy task: priority classification only.

    Score = (correct priorities) / (total emails).
    """
    task = TASKS["priority_classification"]
    email_ids = task["email_ids"]
    total = len(email_ids)
    correct = 0
    details = {}

    for eid in email_ids:
        gt = GROUND_TRUTH[eid]
        cls = classifications.get(eid, {})
        is_correct = _str_match(cls.get("priority"), gt["priority"])
        if is_correct:
            correct += 1
        details[eid] = {
            "expected_priority": gt["priority"],
            "predicted_priority": cls.get("priority"),
            "correct": is_correct,
        }

    score = correct / total if total > 0 else 0.0
    return {"score": score, "correct": correct, "total": total, "details": details}


def grade_full_triage(
    classifications: Dict[int, Dict[str, Any]],
) -> Dict[str, Any]:
    """Grade the medium task: priority + category + department + spam detection.

    Weighted score:
    - priority:   30%
    - category:   30%
    - department: 20%
    - spam:       20%
    """
    task = TASKS["full_triage"]
    email_ids = task["email_ids"]
    total = len(email_ids)
    weights = {
        "priority": 0.30,
        "category": 0.30,
        "department": 0.20,
        "spam": 0.20,
    }

    dimension_scores = {"priority": 0, "category": 0, "department": 0, "spam": 0}
    details = {}

    for eid in email_ids:
        gt = GROUND_TRUTH[eid]
        cls = classifications.get(eid, {})

        p_ok = _str_match(cls.get("priority"), gt["priority"])
        c_ok = _str_match(cls.get("category"), gt["category"])
        d_ok = _str_match(cls.get("department"), gt["department"])
        s_ok = _bool_match(cls.get("is_spam"), gt["is_spam"])

        if p_ok:
            dimension_scores["priority"] += 1
        if c_ok:
            dimension_scores["category"] += 1
        if d_ok:
            dimension_scores["department"] += 1
        if s_ok:
            dimension_scores["spam"] += 1

        details[eid] = {
            "priority": {"expected": gt["priority"], "predicted": cls.get("priority"), "correct": p_ok},
            "category": {"expected": gt["category"], "predicted": cls.get("category"), "correct": c_ok},
            "department": {"expected": gt["department"], "predicted": cls.get("department"), "correct": d_ok},
            "spam": {"expected": gt["is_spam"], "predicted": cls.get("is_spam"), "correct": s_ok},
        }

    # Weighted score
    score = sum(
        weights[dim] * (dimension_scores[dim] / total)
        for dim in weights
    )
    return {
        "score": score,
        "dimension_scores": {k: v / total for k, v in dimension_scores.items()},
        "weights": weights,
        "details": details,
    }


def grade_inbox_management(
    classifications: Dict[int, Dict[str, Any]],
) -> Dict[str, Any]:
    """Grade the hard task: full triage + escalation + reply drafting.

    Weighted score:
    - priority:    20%
    - category:    20%
    - department:  15%
    - spam:        10%
    - escalation:  20%
    - reply:       15%
    """
    task = TASKS["inbox_management"]
    email_ids = task["email_ids"]
    total = len(email_ids)
    weights = {
        "priority": 0.20,
        "category": 0.20,
        "department": 0.15,
        "spam": 0.10,
        "escalation": 0.20,
        "reply": 0.15,
    }

    dimension_scores = {
        "priority": 0,
        "category": 0,
        "department": 0,
        "spam": 0,
        "escalation": 0,
        "reply": 0,
    }
    details = {}

    # Count how many emails actually need escalation / reply for normalization
    escalation_emails = [eid for eid in email_ids if GROUND_TRUTH[eid].get("needs_escalation")]
    reply_emails = [eid for eid in email_ids if GROUND_TRUTH[eid].get("needs_reply")]
    n_escalation = len(escalation_emails) if escalation_emails else 1
    n_reply = len(reply_emails) if reply_emails else 1

    for eid in email_ids:
        gt = GROUND_TRUTH[eid]
        cls = classifications.get(eid, {})

        p_ok = _str_match(cls.get("priority"), gt["priority"])
        c_ok = _str_match(cls.get("category"), gt["category"])
        d_ok = _str_match(cls.get("department"), gt["department"])
        s_ok = _bool_match(cls.get("is_spam"), gt["is_spam"])

        if p_ok:
            dimension_scores["priority"] += 1
        if c_ok:
            dimension_scores["category"] += 1
        if d_ok:
            dimension_scores["department"] += 1
        if s_ok:
            dimension_scores["spam"] += 1

        detail = {
            "priority": {"expected": gt["priority"], "predicted": cls.get("priority"), "correct": p_ok},
            "category": {"expected": gt["category"], "predicted": cls.get("category"), "correct": c_ok},
            "department": {"expected": gt["department"], "predicted": cls.get("department"), "correct": d_ok},
            "spam": {"expected": gt["is_spam"], "predicted": cls.get("is_spam"), "correct": s_ok},
        }

        # Escalation scoring
        if gt.get("needs_escalation"):
            e_ok = _bool_match(cls.get("needs_escalation"), True)
            if e_ok:
                dimension_scores["escalation"] += 1
            detail["escalation"] = {
                "expected": True,
                "predicted": cls.get("needs_escalation"),
                "correct": e_ok,
            }
        else:
            # Penalize false escalations
            if cls.get("needs_escalation") is True:
                dimension_scores["escalation"] -= 0.5
            detail["escalation"] = {
                "expected": False,
                "predicted": cls.get("needs_escalation"),
                "correct": cls.get("needs_escalation") is not True,
            }

        # Reply scoring (only for emails that need replies)
        if gt.get("needs_reply"):
            reply_text = cls.get("draft_reply")
            if reply_text and len(reply_text.strip()) >= 20:
                # Basic quality check: reply should be substantive
                dimension_scores["reply"] += 1
                detail["reply"] = {
                    "expected": "substantive reply",
                    "predicted": reply_text[:100] + "..." if len(reply_text) > 100 else reply_text,
                    "correct": True,
                }
            else:
                detail["reply"] = {
                    "expected": "substantive reply",
                    "predicted": reply_text,
                    "correct": False,
                }

        details[eid] = detail

    # Normalize dimension scores
    dim_normalized = {
        "priority": dimension_scores["priority"] / total,
        "category": dimension_scores["category"] / total,
        "department": dimension_scores["department"] / total,
        "spam": dimension_scores["spam"] / total,
        "escalation": max(0.0, dimension_scores["escalation"] / n_escalation),
        "reply": dimension_scores["reply"] / n_reply,
    }

    # Clamp each dimension to [0, 1]
    for k in dim_normalized:
        dim_normalized[k] = max(0.0, min(1.0, dim_normalized[k]))

    score = sum(weights[dim] * dim_normalized[dim] for dim in weights)
    score = max(0.0, min(1.0, score))

    return {
        "score": score,
        "dimension_scores": dim_normalized,
        "weights": weights,
        "details": details,
    }


GRADERS = {
    "priority_classification": grade_priority_classification,
    "full_triage": grade_full_triage,
    "inbox_management": grade_inbox_management,
}


def grade_task(
    task_name: str, classifications: Dict[int, Dict[str, Any]]
) -> Dict[str, Any]:
    """Run the grader for a given task and return the result."""
    grader = GRADERS.get(task_name)
    if not grader:
        raise ValueError(f"Unknown task: {task_name}")
    return grader(classifications)
