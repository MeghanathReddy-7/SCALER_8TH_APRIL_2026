"""
Inference Script — Email Triage OpenEnv
========================================

Runs an LLM agent against the Email Triage environment for all 3 tasks
(priority_classification, full_triage, inbox_management) and prints
structured stdout logs in [START]/[STEP]/[END] format.

Environment variables:
    API_BASE_URL   LLM API endpoint (default: HuggingFace router)
    MODEL_NAME     Model identifier (default: Qwen/Qwen2.5-72B-Instruct)
    HF_TOKEN       API key
    LOCAL_IMAGE_NAME  Docker image name for the environment
"""

import asyncio
import json
import os
import re
import textwrap
from typing import Any, Dict, List, Optional

from openai import OpenAI

from email_triage import EmailTriageAction, EmailTriageEnv

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IMAGE_NAME = os.getenv("LOCAL_IMAGE_NAME") or os.getenv("IMAGE_NAME")
API_KEY = os.getenv("HF_TOKEN") or os.getenv("API_KEY")
API_BASE_URL = os.getenv("API_BASE_URL") or "https://router.huggingface.co/v1"
MODEL_NAME = os.getenv("MODEL_NAME") or "Qwen/Qwen2.5-72B-Instruct"
BENCHMARK = "email_triage"
TEMPERATURE = 0.3
MAX_TOKENS = 512

TASKS = [
    {"name": "priority_classification", "max_steps": 15},
    {"name": "full_triage", "max_steps": 30},
    {"name": "inbox_management", "max_steps": 50},
]


# ---------------------------------------------------------------------------
# Logging helpers (mandatory format)
# ---------------------------------------------------------------------------
def log_start(task: str, env: str, model: str) -> None:
    print(f"[START] task={task} env={env} model={model}", flush=True)


def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]) -> None:
    error_val = error if error else "null"
    done_val = str(done).lower()
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={done_val} error={error_val}",
        flush=True,
    )


def log_end(success: bool, steps: int, score: float, rewards: List[float]) -> None:
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(
        f"[END] success={str(success).lower()} steps={steps} score={score:.2f} rewards={rewards_str}",
        flush=True,
    )


# ---------------------------------------------------------------------------
# Prompt templates
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = textwrap.dedent("""\
    You are an AI email triage assistant. You interact with an email triage
    environment by sending one action per turn as a JSON object.

    Action format (JSON):
    {
        "action_type": "<type>",
        "email_id": <int or null>,
        "value": "<string or null>"
    }

    Available action types depend on the task. Common ones:
    - classify_priority: Set priority. value must be one of: urgent, high, normal, low
    - classify_category: Set category. value must be one of: bug_report, feature_request, support, billing, general, spam
    - assign_department: Set department. value must be one of: engineering, support, sales, marketing, finance, management, hr
    - flag_spam: Flag an email as spam (no value needed)
    - escalate: Mark for escalation (no value needed)
    - draft_reply: Draft a reply. value is the reply text (20+ chars)
    - submit: Submit all classifications and end the episode (no email_id or value needed)

    Rules:
    - Send exactly ONE action per turn as a valid JSON object.
    - Process ALL emails before submitting.
    - For flag_spam and escalate, email_id is required but value is not needed.
    - For submit, neither email_id nor value is needed.
    - Read the task description and email contents carefully.
    - Respond ONLY with the JSON action object, nothing else.
""")


def build_user_prompt(
    task_description: str,
    emails: List[Dict],
    classifications: Dict[str, Dict],
    available_actions: List[str],
    feedback: str,
    step_number: int,
    max_steps: int,
    score: float,
) -> str:
    """Build the user prompt from the current observation."""
    email_summaries = []
    for e in emails:
        email_summaries.append(
            f"  Email {e['id']}: From: {e['sender_name']} <{e['sender_email']}>\n"
            f"    Subject: {e['subject']}\n"
            f"    Body: {e['body'][:300]}{'...' if len(e['body']) > 300 else ''}\n"
            f"    Timestamp: {e['timestamp']}"
            + (f"\n    Thread ID: {e['thread_id']}" if e.get('thread_id') else "")
            + (f"\n    Is Reply: {e['is_reply']}" if e.get('is_reply') else "")
        )
    emails_block = "\n\n".join(email_summaries)

    cls_lines = []
    for eid, cls in sorted(classifications.items(), key=lambda x: int(x[0])):
        if cls:
            cls_lines.append(f"  Email {eid}: {json.dumps(cls)}")
        else:
            cls_lines.append(f"  Email {eid}: (not yet classified)")
    cls_block = "\n".join(cls_lines)

    return textwrap.dedent(f"""\
        Task: {task_description}

        Step: {step_number}/{max_steps}
        Current score: {score:.2f}
        Last feedback: {feedback}
        Available actions: {', '.join(available_actions)}

        === INBOX ===
        {emails_block}

        === CURRENT CLASSIFICATIONS ===
        {cls_block}

        Respond with your next action as a JSON object.
    """)


def parse_action(text: str) -> Optional[Dict[str, Any]]:
    """Parse the model's response into an action dict."""
    text = text.strip()
    # Try to extract JSON from the response
    # First try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Try to find JSON in code blocks
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
    # Try to find any JSON object
    match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    return None


def get_model_action(
    client: OpenAI,
    task_description: str,
    emails: List[Dict],
    classifications: Dict[str, Dict],
    available_actions: List[str],
    feedback: str,
    step_number: int,
    max_steps: int,
    score: float,
) -> Dict[str, Any]:
    """Call the LLM and parse its response into an action."""
    user_prompt = build_user_prompt(
        task_description=task_description,
        emails=emails,
        classifications=classifications,
        available_actions=available_actions,
        feedback=feedback,
        step_number=step_number,
        max_steps=max_steps,
        score=score,
    )

    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
            stream=False,
        )
        response_text = (completion.choices[0].message.content or "").strip()
    except Exception as exc:
        print(f"[DEBUG] Model request failed: {exc}", flush=True)
        response_text = ""

    action = parse_action(response_text)
    if action is None:
        # Fallback: submit if we can't parse
        print(f"[DEBUG] Could not parse action from: {response_text[:200]}", flush=True)
        return {"action_type": "submit"}

    return action


async def run_task(client: OpenAI, task_name: str, max_steps: int) -> float:
    """Run a single task and return the score."""
    rewards: List[float] = []
    steps_taken = 0
    score = 0.0
    success = False

    log_start(task=task_name, env=BENCHMARK, model=MODEL_NAME)

    env = None
    try:
        if IMAGE_NAME:
            env = await EmailTriageEnv.from_docker_image(IMAGE_NAME)
        else:
            # Connect directly to local server
            base_url = os.getenv("ENV_BASE_URL", "http://localhost:8000")
            env = EmailTriageEnv(base_url=base_url)

        result = await env.reset(episode_id=task_name)
        obs = result.observation

        for step in range(1, max_steps + 1):
            if result.done:
                break

            action_dict = get_model_action(
                client=client,
                task_description=obs.task_description,
                emails=obs.emails,
                classifications=obs.classifications,
                available_actions=obs.available_actions,
                feedback=obs.feedback,
                step_number=obs.step_number,
                max_steps=obs.max_steps,
                score=obs.score,
            )

            # Build the action
            action = EmailTriageAction(
                action_type=action_dict.get("action_type", "submit"),
                email_id=action_dict.get("email_id"),
                value=action_dict.get("value"),
            )

            action_str = (
                f"{action.action_type}"
                f"(email_id={action.email_id}, value={action.value!r})"
            )

            result = await env.step(action)
            obs = result.observation
            reward = result.reward or 0.0
            done = result.done
            error = None

            rewards.append(reward)
            steps_taken = step

            log_step(step=step, action=action_str, reward=reward, done=done, error=error)

            if done:
                break

        # Use the observation's score as the final score (grader output)
        score = obs.score
        score = max(0.0, min(1.0, score))
        success = score > 0.0

    except Exception as exc:
        print(f"[DEBUG] Task {task_name} error: {exc}", flush=True)
        import traceback
        traceback.print_exc()
    finally:
        if env is not None:
            try:
                await env.close()
            except Exception as e:
                print(f"[DEBUG] env.close() error: {e}", flush=True)
        log_end(success=success, steps=steps_taken, score=score, rewards=rewards)

    return score


async def main() -> None:
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)

    print("=" * 60, flush=True)
    print("Email Triage OpenEnv — Baseline Inference", flush=True)
    print(f"Model: {MODEL_NAME}", flush=True)
    print(f"API: {API_BASE_URL}", flush=True)
    print("=" * 60, flush=True)

    scores = {}
    for task in TASKS:
        print(f"\n{'─' * 40}", flush=True)
        print(f"Running task: {task['name']}", flush=True)
        print(f"{'─' * 40}", flush=True)

        score = await run_task(client, task["name"], task["max_steps"])
        scores[task["name"]] = score
        print(f"Task {task['name']} score: {score:.2f}", flush=True)

    print(f"\n{'=' * 60}", flush=True)
    print("Final Scores:", flush=True)
    for task_name, score in scores.items():
        print(f"  {task_name}: {score:.2f}", flush=True)
    avg = sum(scores.values()) / len(scores) if scores else 0.0
    print(f"  Average: {avg:.2f}", flush=True)
    print("=" * 60, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
