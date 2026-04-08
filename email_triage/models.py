"""Pydantic models for the Email Triage environment."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from openenv.core.env_server.types import Action, Observation


class EmailData(BaseModel):
    """Represents a single email in the inbox."""

    id: int
    sender_name: str
    sender_email: str
    subject: str
    body: str
    timestamp: str
    thread_id: Optional[int] = None
    is_reply: bool = False
    attachments: List[str] = Field(default_factory=list)


class EmailClassification(BaseModel):
    """Agent's classification for a single email."""

    priority: Optional[str] = None
    category: Optional[str] = None
    department: Optional[str] = None
    is_spam: Optional[bool] = None
    needs_escalation: Optional[bool] = None
    draft_reply: Optional[str] = None


# Valid values for classification fields
VALID_PRIORITIES = ["urgent", "high", "normal", "low"]
VALID_CATEGORIES = [
    "bug_report",
    "feature_request",
    "support",
    "billing",
    "general",
    "spam",
]
VALID_DEPARTMENTS = [
    "engineering",
    "support",
    "sales",
    "marketing",
    "finance",
    "management",
    "hr",
]
VALID_ACTION_TYPES = [
    "classify_priority",
    "classify_category",
    "assign_department",
    "flag_spam",
    "escalate",
    "draft_reply",
    "submit",
]


class EmailTriageAction(Action):
    """Action the agent can take in the email triage environment.

    action_type: one of classify_priority, classify_category, assign_department,
                 flag_spam, escalate, draft_reply, submit
    email_id: ID of the email to act on (not needed for submit)
    value: value for the action (priority level, category name, department, reply text)
    """

    action_type: str = Field(
        ...,
        description=(
            "Type of action: classify_priority, classify_category, "
            "assign_department, flag_spam, escalate, draft_reply, submit"
        ),
    )
    email_id: Optional[int] = Field(
        default=None,
        description="ID of the email to act on (not required for submit)",
    )
    value: Optional[str] = Field(
        default=None,
        description="Value for the action (priority level, category, department, reply text)",
    )


class EmailTriageObservation(Observation):
    """Observation returned by the email triage environment."""

    emails: List[Dict[str, Any]] = Field(
        default_factory=list, description="List of emails in the inbox"
    )
    classifications: Dict[str, Dict[str, Any]] = Field(
        default_factory=dict,
        description="Current classifications keyed by email ID",
    )
    task_name: str = Field(default="", description="Current task name")
    task_description: str = Field(
        default="", description="Description of what the agent should do"
    )
    step_number: int = Field(default=0, description="Current step number")
    max_steps: int = Field(default=0, description="Maximum steps allowed")
    available_actions: List[str] = Field(
        default_factory=list, description="Available action types for this task"
    )
    feedback: str = Field(default="", description="Feedback from last action")
    score: float = Field(
        default=0.0, description="Current grader score (0.0 to 1.0)"
    )
