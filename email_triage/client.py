"""Client for the Email Triage environment."""

from typing import Any, Dict

from openenv.core import EnvClient
from openenv.core.client_types import StepResult
from openenv.core.env_server.types import State

from email_triage.models import EmailTriageAction, EmailTriageObservation


class EmailTriageEnv(EnvClient[EmailTriageAction, EmailTriageObservation, State]):
    """Typed client for the Email Triage environment."""

    def _step_payload(self, action: EmailTriageAction) -> dict:
        """Convert action to JSON dict for the server."""
        payload = {"action_type": action.action_type}
        if action.email_id is not None:
            payload["email_id"] = action.email_id
        if action.value is not None:
            payload["value"] = action.value
        return payload

    def _parse_result(self, payload: Dict[str, Any]) -> StepResult[EmailTriageObservation]:
        """Parse server JSON response into StepResult."""
        obs_data = payload.get("observation", {})
        done = payload.get("done", False)
        reward = payload.get("reward")

        observation = EmailTriageObservation(
            emails=obs_data.get("emails", []),
            classifications=obs_data.get("classifications", {}),
            task_name=obs_data.get("task_name", ""),
            task_description=obs_data.get("task_description", ""),
            step_number=obs_data.get("step_number", 0),
            max_steps=obs_data.get("max_steps", 0),
            available_actions=obs_data.get("available_actions", []),
            feedback=obs_data.get("feedback", ""),
            score=obs_data.get("score", 0.0),
            done=done,
            reward=reward,
        )

        return StepResult(
            observation=observation,
            reward=reward,
            done=done,
        )

    def _parse_state(self, payload: Dict[str, Any]) -> State:
        """Parse state response."""
        return State(
            episode_id=payload.get("episode_id"),
            step_count=payload.get("step_count", 0),
        )
