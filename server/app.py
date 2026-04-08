"""FastAPI application for the Email Triage OpenEnv environment.

Implements all required OpenEnv endpoints with proper state management
for HTTP requests.
"""

import sys
import os
from typing import Any, Dict, Optional

# Ensure project root is on sys.path
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from fastapi import FastAPI
from pydantic import BaseModel

from email_triage.models import EmailTriageAction, EmailTriageObservation
from server.environment import EmailTriageEnvironment


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class ResetRequest(BaseModel):
    seed: Optional[int] = None
    episode_id: Optional[str] = None


class StepRequest(BaseModel):
    action: Dict[str, Any]
    timeout_s: Optional[float] = None
    request_id: Optional[str] = None


class HealthResponse(BaseModel):
    status: str = "healthy"


class MetadataResponse(BaseModel):
    name: str
    description: str
    readme_content: Optional[str] = None
    version: str = "1.0.0"
    author: Optional[str] = None
    documentation_url: Optional[str] = None


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Email Triage OpenEnv",
    description="An email triage environment where an AI agent classifies, prioritizes, and routes incoming emails.",
    version="1.0.0",
)

# Single shared environment instance for HTTP mode
_env = EmailTriageEnvironment()


def _serialize_observation(obs: EmailTriageObservation) -> Dict[str, Any]:
    """Serialize observation, separating reward/done from observation fields."""
    data = obs.model_dump()
    reward = data.pop("reward", None)
    done = data.pop("done", False)
    data.pop("metadata", None)
    return {"observation": data, "reward": reward, "done": done}


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
async def health() -> HealthResponse:
    return HealthResponse()


@app.get("/metadata")
async def metadata() -> MetadataResponse:
    return MetadataResponse(
        name="email_triage",
        description=(
            "An email triage environment where an AI agent classifies, "
            "prioritizes, and routes incoming emails."
        ),
        version="1.0.0",
    )


@app.get("/schema")
async def schema():
    return {
        "action": EmailTriageAction.model_json_schema(),
        "observation": EmailTriageObservation.model_json_schema(),
        "state": _env.state.model_json_schema()
        if hasattr(_env.state, "model_json_schema")
        else {"type": "object"},
    }


@app.post("/reset")
async def reset(request: ResetRequest):
    obs = _env.reset(seed=request.seed, episode_id=request.episode_id)
    return _serialize_observation(obs)


@app.post("/step")
async def step(request: StepRequest):
    action_data = request.action
    action = EmailTriageAction(**action_data)
    obs = _env.step(action, timeout_s=request.timeout_s)
    return _serialize_observation(obs)


@app.get("/state")
async def state():
    s = _env.state
    return s.model_dump() if hasattr(s, "model_dump") else {"episode_id": None, "step_count": 0}


@app.post("/mcp")
async def mcp(request: Dict[str, Any] = {}):
    """Minimal MCP endpoint for spec compliance."""
    return {
        "jsonrpc": "2.0",
        "id": request.get("id", 1),
        "result": {
            "tools": [
                {
                    "name": "reset",
                    "description": "Reset the environment",
                    "inputSchema": ResetRequest.model_json_schema(),
                },
                {
                    "name": "step",
                    "description": "Take a step in the environment",
                    "inputSchema": StepRequest.model_json_schema(),
                },
            ]
        },
    }


# ---------------------------------------------------------------------------
# Gradio UI — mounted at /ui, root redirects to it
# ---------------------------------------------------------------------------

try:
    import gradio as gr
    from server.ui import build_ui

    _gradio_app = build_ui()
    app = gr.mount_gradio_app(app, _gradio_app, path="/ui")

    from fastapi.responses import RedirectResponse

    @app.get("/", include_in_schema=False)
    async def root():
        return RedirectResponse(url="/ui")

except ImportError:
    pass  # Gradio not installed — API-only mode


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main(host: str = "0.0.0.0", port: int = 8000) -> None:
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    main()
