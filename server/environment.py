"""Email Triage Environment implementation."""

import sys
import os
from typing import Any, Dict, Optional
from uuid import uuid4

# Ensure project root is on sys.path so email_triage is importable
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from openenv.core.env_server.interfaces import Environment
from openenv.core.env_server.types import State

from email_triage.models import (
    EmailTriageAction,
    EmailTriageObservation,
    VALID_PRIORITIES,
    VALID_CATEGORIES,
    VALID_DEPARTMENTS,
    VALID_ACTION_TYPES,
)
from email_triage.emails_data import TASKS, get_task_emails, get_task_ground_truth
from email_triage.graders import grade_task


class EmailTriageEnvironment(Environment):
    """OpenEnv-compliant Email Triage environment.

    The agent triages an inbox of emails by classifying priority, category,
    department, flagging spam, escalating issues, and drafting replies.
    """

    SUPPORTS_CONCURRENT_SESSIONS: bool = True

    def __init__(self) -> None:
        self._state = State(episode_id=str(uuid4()), step_count=0)
        # Initialize with default task so the env is usable before reset()
        default_task = "priority_classification"
        self._task_name: str = default_task
        task = TASKS[default_task]
        self._emails: list = get_task_emails(default_task)
        self._email_ids: set = {e["id"] for e in self._emails}
        self._ground_truth: Dict[int, Dict[str, Any]] = get_task_ground_truth(default_task)
        self._classifications: Dict[int, Dict[str, Any]] = {eid: {} for eid in self._email_ids}
        self._max_steps: int = task["max_steps"]
        self._available_actions: list = task["available_actions"]
        self._task_description: str = task["description"]
        self._feedback: str = "Environment ready. Use reset() or start triaging."
        self._done: bool = False
        self._current_score: float = 0.0

    def reset(
        self,
        seed: Optional[int] = None,
        episode_id: Optional[str] = None,
        **kwargs,
    ) -> EmailTriageObservation:
        """Reset the environment for a new episode.

        Pass a task name as episode_id to select the task:
        - 'priority_classification' (easy)
        - 'full_triage' (medium)
        - 'inbox_management' (hard)
        """
        # Use episode_id as task selector if it matches a known task
        task_name = episode_id if episode_id in TASKS else "priority_classification"
        self._task_name = task_name

        task = TASKS[task_name]
        self._emails = get_task_emails(task_name)
        self._email_ids = {e["id"] for e in self._emails}
        self._ground_truth = get_task_ground_truth(task_name)
        self._classifications = {eid: {} for eid in self._email_ids}
        self._max_steps = task["max_steps"]
        self._available_actions = task["available_actions"]
        self._task_description = task["description"]
        self._feedback = "Environment reset. Read the emails and begin triaging."
        self._done = False
        self._current_score = 0.0

        self._state = State(
            episode_id=episode_id or str(uuid4()),
            step_count=0,
        )

        return self._build_observation(reward=0.0)

    def step(
        self,
        action: EmailTriageAction,
        timeout_s: Optional[float] = None,
        **kwargs,
    ) -> EmailTriageObservation:
        """Execute one action and return the new observation."""
        if self._done:
            return self._build_observation(
                reward=0.0,
                feedback="Episode is already done. Call reset() to start a new episode.",
                done=True,
            )

        self._state.step_count += 1

        # Check if max steps reached
        if self._state.step_count >= self._max_steps:
            self._done = True
            grade_result = grade_task(self._task_name, self._classifications)
            self._current_score = grade_result["score"]
            return self._build_observation(
                reward=self._current_score,
                feedback=f"Maximum steps reached. Final score: {self._current_score:.2f}",
                done=True,
            )

        # Validate action type
        action_type = action.action_type
        if action_type not in VALID_ACTION_TYPES:
            return self._build_observation(
                reward=-0.02,
                feedback=f"Invalid action_type '{action_type}'. Valid types: {VALID_ACTION_TYPES}",
            )

        if action_type not in self._available_actions:
            return self._build_observation(
                reward=-0.02,
                feedback=(
                    f"Action '{action_type}' is not available for task "
                    f"'{self._task_name}'. Available: {self._available_actions}"
                ),
            )

        # Handle submit action
        if action_type == "submit":
            return self._handle_submit()

        # All other actions require a valid email_id
        email_id = action.email_id
        if email_id is None or email_id not in self._email_ids:
            return self._build_observation(
                reward=-0.02,
                feedback=f"Invalid email_id {email_id}. Valid IDs: {sorted(self._email_ids)}",
            )

        # Dispatch action
        if action_type == "classify_priority":
            return self._handle_classify_priority(email_id, action.value)
        elif action_type == "classify_category":
            return self._handle_classify_category(email_id, action.value)
        elif action_type == "assign_department":
            return self._handle_assign_department(email_id, action.value)
        elif action_type == "flag_spam":
            return self._handle_flag_spam(email_id)
        elif action_type == "escalate":
            return self._handle_escalate(email_id)
        elif action_type == "draft_reply":
            return self._handle_draft_reply(email_id, action.value)
        else:
            return self._build_observation(
                reward=-0.02,
                feedback=f"Unhandled action type: {action_type}",
            )

    @property
    def state(self) -> State:
        return self._state

    def get_metadata(self):
        from openenv.core.env_server.types import EnvironmentMetadata

        return EnvironmentMetadata(
            name="email_triage",
            description=(
                "An email triage environment where an AI agent classifies, "
                "prioritizes, and routes incoming emails."
            ),
            version="1.0.0",
        )

    def close(self) -> None:
        pass

    # ------------------------------------------------------------------
    # Action handlers
    # ------------------------------------------------------------------

    def _handle_classify_priority(
        self, email_id: int, value: Optional[str]
    ) -> EmailTriageObservation:
        if value is None or value.strip().lower() not in VALID_PRIORITIES:
            return self._build_observation(
                reward=-0.02,
                feedback=(
                    f"Invalid priority value '{value}'. "
                    f"Valid: {VALID_PRIORITIES}"
                ),
            )
        priority = value.strip().lower()
        self._classifications[email_id]["priority"] = priority

        gt = self._ground_truth[email_id]["priority"]
        is_correct = priority == gt
        reward = 0.10 if is_correct else -0.03

        self._update_score()
        return self._build_observation(
            reward=reward,
            feedback=f"Set priority of email {email_id} to '{priority}'.",
        )

    def _handle_classify_category(
        self, email_id: int, value: Optional[str]
    ) -> EmailTriageObservation:
        if value is None or value.strip().lower() not in VALID_CATEGORIES:
            return self._build_observation(
                reward=-0.02,
                feedback=(
                    f"Invalid category value '{value}'. "
                    f"Valid: {VALID_CATEGORIES}"
                ),
            )
        category = value.strip().lower()
        self._classifications[email_id]["category"] = category

        gt = self._ground_truth[email_id]["category"]
        is_correct = category == gt
        reward = 0.10 if is_correct else -0.03

        self._update_score()
        return self._build_observation(
            reward=reward,
            feedback=f"Set category of email {email_id} to '{category}'.",
        )

    def _handle_assign_department(
        self, email_id: int, value: Optional[str]
    ) -> EmailTriageObservation:
        if value is None or value.strip().lower() not in VALID_DEPARTMENTS:
            return self._build_observation(
                reward=-0.02,
                feedback=(
                    f"Invalid department value '{value}'. "
                    f"Valid: {VALID_DEPARTMENTS}"
                ),
            )
        department = value.strip().lower()
        self._classifications[email_id]["department"] = department

        gt = self._ground_truth[email_id]["department"]
        is_correct = department == gt
        reward = 0.08 if is_correct else -0.03

        self._update_score()
        return self._build_observation(
            reward=reward,
            feedback=f"Assigned email {email_id} to department '{department}'.",
        )

    def _handle_flag_spam(self, email_id: int) -> EmailTriageObservation:
        self._classifications[email_id]["is_spam"] = True
        # Also auto-set category to spam and priority to low
        self._classifications[email_id]["category"] = "spam"
        self._classifications[email_id]["priority"] = "low"

        gt = self._ground_truth[email_id]
        is_correct = gt["is_spam"] is True
        reward = 0.12 if is_correct else -0.05

        self._update_score()
        return self._build_observation(
            reward=reward,
            feedback=(
                f"Flagged email {email_id} as spam"
                + (" (also set priority=low, category=spam)." if is_correct else ".")
            ),
        )

    def _handle_escalate(self, email_id: int) -> EmailTriageObservation:
        self._classifications[email_id]["needs_escalation"] = True

        gt = self._ground_truth[email_id]
        is_correct = gt.get("needs_escalation", False) is True
        reward = 0.12 if is_correct else -0.04

        self._update_score()
        return self._build_observation(
            reward=reward,
            feedback=f"Marked email {email_id} for escalation.",
        )

    def _handle_draft_reply(
        self, email_id: int, value: Optional[str]
    ) -> EmailTriageObservation:
        if not value or len(value.strip()) < 10:
            return self._build_observation(
                reward=-0.02,
                feedback="Reply text must be at least 10 characters long.",
            )

        reply_text = value.strip()
        self._classifications[email_id]["draft_reply"] = reply_text

        gt = self._ground_truth[email_id]
        needs_reply = gt.get("needs_reply", False)

        if needs_reply:
            # Basic quality: must be substantive (20+ chars)
            if len(reply_text) >= 20:
                reward = 0.12
                feedback = f"Drafted reply for email {email_id} ({len(reply_text)} chars)."
            else:
                reward = 0.04
                feedback = f"Reply for email {email_id} is short. Consider being more detailed."
        else:
            # Unnecessary reply — small penalty
            reward = -0.01
            feedback = f"Email {email_id} doesn't require a reply, but draft saved."

        self._update_score()
        return self._build_observation(reward=reward, feedback=feedback)

    def _handle_submit(self) -> EmailTriageObservation:
        """Agent submits their triage. Grade and end the episode."""
        self._done = True
        grade_result = grade_task(self._task_name, self._classifications)
        self._current_score = grade_result["score"]

        # Build a summary of the grading
        details_summary = []
        if "dimension_scores" in grade_result:
            for dim, val in grade_result["dimension_scores"].items():
                details_summary.append(f"  {dim}: {val:.2f}")
            dim_str = "\n".join(details_summary)
            feedback = (
                f"Submitted! Final score: {self._current_score:.3f}\n"
                f"Dimension scores:\n{dim_str}"
            )
        else:
            feedback = (
                f"Submitted! Final score: {self._current_score:.3f} "
                f"({grade_result.get('correct', 0)}/{grade_result.get('total', 0)} correct)"
            )

        return self._build_observation(
            reward=self._current_score,
            feedback=feedback,
            done=True,
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _update_score(self) -> None:
        """Recompute the running score after each action."""
        try:
            result = grade_task(self._task_name, self._classifications)
            self._current_score = result["score"]
        except Exception:
            pass

    def _build_observation(
        self,
        reward: float = 0.0,
        feedback: str = "",
        done: Optional[bool] = None,
    ) -> EmailTriageObservation:
        if feedback:
            self._feedback = feedback

        return EmailTriageObservation(
            emails=self._emails,
            classifications={
                str(k): v for k, v in self._classifications.items()
            },
            task_name=self._task_name,
            task_description=self._task_description,
            step_number=self._state.step_count,
            max_steps=self._max_steps,
            available_actions=self._available_actions,
            feedback=self._feedback,
            score=self._current_score,
            reward=reward,
            done=done if done is not None else self._done,
        )
