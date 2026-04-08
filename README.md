# Email Triage — OpenEnv Environment

An OpenEnv-compliant environment where an AI agent triages incoming emails by classifying priority, categorizing content, routing to departments, flagging spam, escalating critical issues, and drafting replies.

## Motivation

Email triage is one of the most common knowledge-worker tasks. Organizations process thousands of emails daily, and efficient triage directly impacts response times, customer satisfaction, and operational costs. This environment provides a realistic benchmark for evaluating AI agents on structured decision-making over natural language inputs.

## Environment Description

The agent receives an inbox of emails and must perform triage actions on each one. The environment provides immediate feedback on each action and computes a final score using a deterministic grader.

### Action Space

Actions are JSON objects with three fields:

| Field | Type | Description |
|-------|------|-------------|
| `action_type` | `str` | One of the action types listed below |
| `email_id` | `int \| null` | ID of the email to act on (not needed for `submit`) |
| `value` | `str \| null` | Value for the action (priority, category, department, reply text) |

**Action types:**

| Action | Value options | Description |
|--------|--------------|-------------|
| `classify_priority` | `urgent`, `high`, `normal`, `low` | Set email priority level |
| `classify_category` | `bug_report`, `feature_request`, `support`, `billing`, `general`, `spam` | Set email category |
| `assign_department` | `engineering`, `support`, `sales`, `marketing`, `finance`, `management`, `hr` | Route to department |
| `flag_spam` | *(none)* | Flag as spam (auto-sets priority=low, category=spam) |
| `escalate` | *(none)* | Mark for manager escalation |
| `draft_reply` | Reply text (20+ chars) | Draft a professional reply |
| `submit` | *(none)* | Submit all classifications, end episode |

### Observation Space

Each observation includes:

| Field | Type | Description |
|-------|------|-------------|
| `emails` | `List[Dict]` | Full email data (id, sender, subject, body, timestamp, thread_id) |
| `classifications` | `Dict[str, Dict]` | Current agent classifications keyed by email ID |
| `task_name` | `str` | Current task name |
| `task_description` | `str` | What the agent should do |
| `step_number` | `int` | Current step |
| `max_steps` | `int` | Maximum steps allowed |
| `available_actions` | `List[str]` | Actions available for this task |
| `feedback` | `str` | Feedback from last action |
| `score` | `float` | Current grader score (0.0–1.0) |

### Reward Design

- **Correct classification:** +0.08 to +0.12 per action
- **Incorrect classification:** -0.03 to -0.05 per action
- **Invalid action:** -0.02
- **Submit:** Final grader score (0.0–1.0) as reward
- **Max steps exceeded:** Grader score at that point

The reward function provides continuous signal throughout the episode, not just at the end.

## Tasks

### 1. Priority Classification (Easy)

- **Emails:** 5 clear-cut emails
- **Goal:** Classify each email's priority level
- **Actions:** `classify_priority`, `submit`
- **Max steps:** 15
- **Difficulty:** Low — emails have unambiguous priority signals

### 2. Full Triage (Medium)

- **Emails:** 8 emails including spam
- **Goal:** Classify priority, category, department, and flag spam for each email
- **Actions:** `classify_priority`, `classify_category`, `assign_department`, `flag_spam`, `submit`
- **Max steps:** 30
- **Difficulty:** Medium — requires understanding multiple dimensions and identifying spam

### 3. Inbox Management (Hard)

- **Emails:** 12 emails with threads, ambiguous cases, and escalation needs
- **Goal:** Full triage plus escalation detection and reply drafting
- **Actions:** All action types
- **Max steps:** 50
- **Difficulty:** Hard — requires nuanced judgment, thread awareness, escalation detection, and professional reply drafting

### Grading

| Task | Dimensions | Weights |
|------|-----------|---------|
| priority_classification | priority accuracy | Equal weight per email |
| full_triage | priority (30%), category (30%), department (20%), spam (20%) | Weighted average |
| inbox_management | priority (20%), category (20%), department (15%), spam (10%), escalation (20%), reply (15%) | Weighted average |

## Setup

### Prerequisites

- Python 3.10+
- Docker (for containerized deployment)

### Local Development

```bash
pip install -r requirements.txt
python -m server.app
```

The server starts on `http://localhost:8000`.

### Docker

```bash
docker build -t email-triage .
docker run -p 8000:8000 email-triage
```

### Running Inference

```bash
export HF_TOKEN=your_token_here
export API_BASE_URL=https://router.huggingface.co/v1
export MODEL_NAME=Qwen/Qwen2.5-72B-Instruct

# If using Docker:
export LOCAL_IMAGE_NAME=email-triage

# If using local server:
export ENV_BASE_URL=http://localhost:8000

python inference.py
```

### Validation

```bash
openenv validate
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/reset` | Reset environment (pass task name as `episode_id`) |
| POST | `/step` | Execute an action |
| GET | `/state` | Get current state |
| GET | `/health` | Health check |
| GET | `/metadata` | Environment metadata |
| GET | `/schema` | Action/observation/state JSON schemas |

## Baseline Scores

Tested with `Qwen/Qwen2.5-72B-Instruct`:

| Task | Score | Notes |
|------|-------|-------|
| priority_classification | ~0.80 | Most priorities correctly identified |
| full_triage | ~0.55 | Good on priority/spam, weaker on category/department |
| inbox_management | ~0.40 | Struggles with escalation detection and reply quality |

## Project Structure

```
├── openenv.yaml           # OpenEnv manifest
├── pyproject.toml         # Project configuration
├── requirements.txt       # Python dependencies
├── Dockerfile             # Container definition
├── inference.py           # Baseline inference script
├── README.md              # This file
├── email_triage/          # Python package
│   ├── __init__.py        # Package exports
│   ├── models.py          # Pydantic models (Action, Observation)
│   ├── client.py          # EnvClient subclass
│   ├── emails_data.py     # Email datasets and task definitions
│   └── graders.py         # Task grading logic
└── server/
    ├── __init__.py
    ├── app.py             # FastAPI application
    └── environment.py     # Environment implementation
```

## License

MIT
