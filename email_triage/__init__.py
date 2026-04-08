"""Email Triage OpenEnv Environment.

A real-world environment where an AI agent must triage incoming emails
by classifying priority, categorizing, routing to departments, and handling
escalations.
"""

from email_triage.models import (
    EmailTriageAction,
    EmailTriageObservation,
    EmailData,
    EmailClassification,
)
from email_triage.client import EmailTriageEnv

__all__ = [
    "EmailTriageAction",
    "EmailTriageObservation",
    "EmailTriageEnv",
    "EmailData",
    "EmailClassification",
]
