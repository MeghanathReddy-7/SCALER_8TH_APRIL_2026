"""Gradio UI for the Email Triage OpenEnv environment.

Provides a visual dashboard to interact with the email triage environment,
view emails, take actions, and see scores in real time.
"""

import sys
import os

_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import json
import gradio as gr

from email_triage.models import EmailTriageAction
from server.environment import EmailTriageEnvironment

# Shared environment instance for the UI
_ui_env = EmailTriageEnvironment()


def _format_email_html(email: dict, classification: dict) -> str:
    """Render a single email card as HTML."""
    eid = email["id"]
    sender = f"{email['sender_name']} &lt;{email['sender_email']}&gt;"
    subject = email["subject"]
    body = email["body"].replace("\n", "<br>")
    ts = email["timestamp"]
    thread = f" | Thread #{email['thread_id']}" if email.get("thread_id") else ""
    reply_badge = ' <span style="background:#e0e7ff;color:#3730a3;padding:2px 6px;border-radius:4px;font-size:0.75em;">REPLY</span>' if email.get("is_reply") else ""
    attachments = ""
    if email.get("attachments"):
        att_list = ", ".join(email["attachments"])
        attachments = f'<div style="color:#6b7280;font-size:0.85em;margin-top:4px;">Attachments: {att_list}</div>'

    # Classification badges
    badges = []
    if classification.get("priority"):
        colors = {"urgent": "#dc2626", "high": "#ea580c", "normal": "#2563eb", "low": "#16a34a"}
        c = colors.get(classification["priority"], "#6b7280")
        badges.append(f'<span style="background:{c};color:white;padding:2px 8px;border-radius:4px;font-size:0.8em;">{classification["priority"].upper()}</span>')
    if classification.get("category"):
        badges.append(f'<span style="background:#7c3aed;color:white;padding:2px 8px;border-radius:4px;font-size:0.8em;">{classification["category"]}</span>')
    if classification.get("department"):
        badges.append(f'<span style="background:#0891b2;color:white;padding:2px 8px;border-radius:4px;font-size:0.8em;">{classification["department"]}</span>')
    if classification.get("is_spam"):
        badges.append('<span style="background:#b91c1c;color:white;padding:2px 8px;border-radius:4px;font-size:0.8em;">SPAM</span>')
    if classification.get("needs_escalation"):
        badges.append('<span style="background:#c2410c;color:white;padding:2px 8px;border-radius:4px;font-size:0.8em;">ESCALATED</span>')
    if classification.get("draft_reply"):
        badges.append('<span style="background:#059669;color:white;padding:2px 8px;border-radius:4px;font-size:0.8em;">REPLY DRAFTED</span>')

    badge_html = " ".join(badges)
    if badge_html:
        badge_html = f'<div style="margin-top:6px;">{badge_html}</div>'

    return f"""
    <div style="border:1px solid #e5e7eb;border-radius:8px;padding:14px;margin-bottom:10px;background:white;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <strong style="font-size:1.05em;">#{eid} — {subject}</strong>
            <span style="color:#9ca3af;font-size:0.85em;">{ts}{thread}</span>
        </div>
        <div style="color:#4b5563;font-size:0.9em;margin-top:2px;">From: {sender}{reply_badge}</div>
        <div style="margin-top:8px;color:#374151;font-size:0.92em;line-height:1.5;max-height:150px;overflow-y:auto;">{body}</div>
        {attachments}
        {badge_html}
    </div>
    """


def _render_inbox(obs) -> str:
    """Build the full inbox HTML from an observation."""
    emails = obs.emails
    classifications = obs.classifications
    if not emails:
        return "<p>No emails loaded. Select a task and click Reset.</p>"
    cards = []
    for email in emails:
        eid = str(email["id"])
        cls = classifications.get(eid, {})
        cards.append(_format_email_html(email, cls))
    return "".join(cards)


def _render_status(obs) -> str:
    """Build the status bar HTML."""
    score_color = "#16a34a" if obs.score >= 0.7 else "#ea580c" if obs.score >= 0.4 else "#dc2626"
    if obs.score == 0.0:
        score_color = "#6b7280"
    done_badge = '<span style="background:#dc2626;color:white;padding:2px 8px;border-radius:4px;">DONE</span>' if obs.done else '<span style="background:#16a34a;color:white;padding:2px 8px;border-radius:4px;">ACTIVE</span>'

    return f"""
    <div style="display:flex;gap:20px;align-items:center;padding:10px 14px;background:#f9fafb;border-radius:8px;border:1px solid #e5e7eb;">
        <div><strong>Task:</strong> {obs.task_name}</div>
        <div><strong>Step:</strong> {obs.step_number} / {obs.max_steps}</div>
        <div><strong>Score:</strong> <span style="color:{score_color};font-weight:bold;font-size:1.1em;">{obs.score:.2f}</span></div>
        <div>{done_badge}</div>
    </div>
    """


def reset_env(task_name):
    """Reset the environment with the selected task."""
    obs = _ui_env.reset(episode_id=task_name)
    inbox_html = _render_inbox(obs)
    status_html = _render_status(obs)
    feedback = obs.feedback
    actions_str = ", ".join(obs.available_actions)
    email_ids = [e["id"] for e in obs.emails]
    return (
        inbox_html,
        status_html,
        feedback,
        actions_str,
        gr.update(choices=[str(eid) for eid in email_ids], value=str(email_ids[0]) if email_ids else None),
        "",  # clear last reward
    )


def take_action(action_type, email_id_str, value):
    """Execute one action in the environment."""
    email_id = int(email_id_str) if email_id_str else None

    if action_type == "flag_spam" or action_type == "escalate":
        value = None
    if action_type == "submit":
        email_id = None
        value = None

    action = EmailTriageAction(
        action_type=action_type,
        email_id=email_id,
        value=value if value else None,
    )
    obs = _ui_env.step(action)

    inbox_html = _render_inbox(obs)
    status_html = _render_status(obs)
    feedback = obs.feedback
    reward_str = f"{'+'if obs.reward>=0 else ''}{obs.reward:.2f}"

    return inbox_html, status_html, feedback, reward_str


def build_ui():
    """Construct the Gradio Blocks UI."""
    with gr.Blocks(
        title="Email Triage — OpenEnv",
        theme=gr.themes.Soft(),
        css="""
        .inbox-panel { max-height: 600px; overflow-y: auto; }
        footer { display: none !important; }
        """,
    ) as demo:
        gr.Markdown("# Email Triage — OpenEnv Environment")
        gr.Markdown(
            "Triage incoming emails by classifying priority, category, department, "
            "flagging spam, escalating issues, and drafting replies."
        )

        # --- Status bar ---
        status_html = gr.HTML(value="<p>Select a task and click <b>Reset</b> to start.</p>", label="Status")

        with gr.Row():
            # --- Left: Inbox ---
            with gr.Column(scale=3):
                gr.Markdown("### Inbox")
                inbox_html = gr.HTML(
                    value="<p style='color:#9ca3af;'>No emails loaded.</p>",
                    elem_classes=["inbox-panel"],
                )

            # --- Right: Controls ---
            with gr.Column(scale=2):
                gr.Markdown("### Controls")

                with gr.Group():
                    gr.Markdown("**1. Select Task & Reset**")
                    task_dropdown = gr.Dropdown(
                        choices=["priority_classification", "full_triage", "inbox_management"],
                        value="priority_classification",
                        label="Task",
                    )
                    reset_btn = gr.Button("Reset Environment", variant="primary")

                with gr.Group():
                    gr.Markdown("**2. Take Actions**")
                    action_dropdown = gr.Dropdown(
                        choices=[
                            "classify_priority",
                            "classify_category",
                            "assign_department",
                            "flag_spam",
                            "escalate",
                            "draft_reply",
                            "submit",
                        ],
                        value="classify_priority",
                        label="Action Type",
                    )
                    email_id_dropdown = gr.Dropdown(
                        choices=[],
                        label="Email ID",
                        interactive=True,
                    )
                    value_input = gr.Textbox(
                        label="Value",
                        placeholder="e.g. urgent, bug_report, engineering, or reply text...",
                    )
                    step_btn = gr.Button("Execute Action", variant="secondary")

                with gr.Group():
                    gr.Markdown("**Feedback**")
                    feedback_box = gr.Textbox(label="Last Feedback", interactive=False, lines=3)
                    reward_box = gr.Textbox(label="Last Reward", interactive=False)
                    available_box = gr.Textbox(label="Available Actions", interactive=False)

                gr.Markdown(
                    "---\n"
                    "**Priority:** urgent / high / normal / low\n\n"
                    "**Category:** bug_report / feature_request / support / billing / general / spam\n\n"
                    "**Department:** engineering / support / sales / marketing / finance / management / hr"
                )

        # --- Wiring ---
        reset_btn.click(
            fn=reset_env,
            inputs=[task_dropdown],
            outputs=[inbox_html, status_html, feedback_box, available_box, email_id_dropdown, reward_box],
        )
        step_btn.click(
            fn=take_action,
            inputs=[action_dropdown, email_id_dropdown, value_input],
            outputs=[inbox_html, status_html, feedback_box, reward_box],
        )

    return demo
