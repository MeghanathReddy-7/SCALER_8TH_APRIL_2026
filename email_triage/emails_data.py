"""Realistic email datasets for each task difficulty level."""

from typing import Any, Dict, List


def _email(
    id: int,
    sender_name: str,
    sender_email: str,
    subject: str,
    body: str,
    timestamp: str,
    thread_id: int = None,
    is_reply: bool = False,
    attachments: List[str] = None,
) -> Dict[str, Any]:
    return {
        "id": id,
        "sender_name": sender_name,
        "sender_email": sender_email,
        "subject": subject,
        "body": body,
        "timestamp": timestamp,
        "thread_id": thread_id,
        "is_reply": is_reply,
        "attachments": attachments or [],
    }


# ---------------------------------------------------------------------------
# Ground truth per email: keyed by email ID
# Fields: priority, category, department, is_spam, needs_escalation, needs_reply
# ---------------------------------------------------------------------------

GROUND_TRUTH: Dict[int, Dict[str, Any]] = {
    # --- Task 1 & 2 & 3: emails 1-5 ---
    1: {
        "priority": "urgent",
        "category": "bug_report",
        "department": "engineering",
        "is_spam": False,
        "needs_escalation": False,
        "needs_reply": False,
    },
    2: {
        "priority": "low",
        "category": "general",
        "department": "hr",
        "is_spam": False,
        "needs_escalation": False,
        "needs_reply": False,
    },
    3: {
        "priority": "high",
        "category": "support",
        "department": "support",
        "is_spam": False,
        "needs_escalation": False,
        "needs_reply": False,
    },
    4: {
        "priority": "low",
        "category": "spam",
        "department": "marketing",
        "is_spam": True,
        "needs_escalation": False,
        "needs_reply": False,
    },
    5: {
        "priority": "normal",
        "category": "billing",
        "department": "finance",
        "is_spam": False,
        "needs_escalation": False,
        "needs_reply": False,
    },
    # --- Task 2 & 3: emails 6-8 ---
    6: {
        "priority": "low",
        "category": "spam",
        "department": "support",
        "is_spam": True,
        "needs_escalation": False,
        "needs_reply": False,
    },
    7: {
        "priority": "high",
        "category": "bug_report",
        "department": "engineering",
        "is_spam": False,
        "needs_escalation": False,
        "needs_reply": False,
    },
    8: {
        "priority": "normal",
        "category": "general",
        "department": "sales",
        "is_spam": False,
        "needs_escalation": False,
        "needs_reply": False,
    },
    # --- Task 3 only: emails 9-12 ---
    9: {
        "priority": "urgent",
        "category": "support",
        "department": "support",
        "is_spam": False,
        "needs_escalation": True,
        "needs_reply": True,
    },
    10: {
        "priority": "normal",
        "category": "general",
        "department": "engineering",
        "is_spam": False,
        "needs_escalation": False,
        "needs_reply": False,
    },
    11: {
        "priority": "high",
        "category": "feature_request",
        "department": "engineering",
        "is_spam": False,
        "needs_escalation": False,
        "needs_reply": False,
    },
    12: {
        "priority": "urgent",
        "category": "support",
        "department": "engineering",
        "is_spam": False,
        "needs_escalation": True,
        "needs_reply": True,
    },
}


# ---------------------------------------------------------------------------
# Email content
# ---------------------------------------------------------------------------

EMAILS: Dict[int, Dict[str, Any]] = {}

EMAILS[1] = _email(
    id=1,
    sender_name="IT Monitoring System",
    sender_email="alerts@company.com",
    subject="CRITICAL: Production database server unresponsive",
    body=(
        "Alert: The primary production database server (db-prod-01) has been "
        "unresponsive for the last 15 minutes. All customer-facing services are "
        "affected. Automatic failover did NOT trigger. Immediate manual intervention "
        "required.\n\n"
        "Server: db-prod-01\n"
        "Last heartbeat: 2025-03-15 14:32:00 UTC\n"
        "Affected services: API Gateway, User Auth, Payment Processing\n"
        "Severity: P0"
    ),
    timestamp="2025-03-15T14:47:00Z",
)

EMAILS[2] = _email(
    id=2,
    sender_name="HR Department",
    sender_email="hr@company.com",
    subject="Reminder: Annual company picnic on April 15th",
    body=(
        "Hi team,\n\n"
        "Just a friendly reminder that our annual company picnic is scheduled for "
        "April 15th at Riverside Park. Please RSVP by the end of this week so we "
        "can finalize catering. Families are welcome!\n\n"
        "Food and drinks will be provided. We'll have volleyball, frisbee, and a "
        "BBQ cook-off competition.\n\n"
        "Best,\nHR Team"
    ),
    timestamp="2025-03-15T09:00:00Z",
)

EMAILS[3] = _email(
    id=3,
    sender_name="Sarah Chen",
    sender_email="sarah.chen@bigclient.com",
    subject="Cannot access account dashboard - blocking our team",
    body=(
        "Hi Support Team,\n\n"
        "We've been unable to access our account dashboard since this morning. "
        "When we try to log in, we get a 503 Service Unavailable error. This is "
        "blocking our entire team of 25 people from completing quarterly reports.\n\n"
        "We have a board meeting on Thursday and need this resolved urgently.\n\n"
        "Account ID: ENT-4521\n"
        "Company: BigClient Corp\n"
        "Users affected: 25\n\n"
        "Please advise on timeline for resolution.\n\n"
        "Best regards,\nSarah Chen\nVP Operations, BigClient Corp"
    ),
    timestamp="2025-03-15T10:15:00Z",
)

EMAILS[4] = _email(
    id=4,
    sender_name="Marketing Weekly",
    sender_email="newsletter@marketingtools.io",
    subject="🚀 10 Tips for Better Email Marketing in 2025",
    body=(
        "This week's top marketing tips:\n\n"
        "1. Personalize your subject lines for 26% higher open rates\n"
        "2. Segment your audience based on behavior, not just demographics\n"
        "3. A/B test your CTA buttons — color matters more than you think\n"
        "4. Send emails on Tuesday and Thursday mornings for best engagement\n"
        "5. Use dynamic content blocks for returning customers\n\n"
        "... and 5 more tips inside! Click here to read the full article.\n\n"
        "Unsubscribe | Update preferences"
    ),
    timestamp="2025-03-15T07:00:00Z",
)

EMAILS[5] = _email(
    id=5,
    sender_name="David Park",
    sender_email="david.park@company.com",
    subject="Q3 Budget Review - Need department spending reports by Friday",
    body=(
        "Hi team,\n\n"
        "I'm putting together the Q3 budget review for the finance committee. "
        "I need all department heads to submit their spending reports by end of "
        "day Friday.\n\n"
        "Please include:\n"
        "- Actual vs. budgeted spend by category\n"
        "- Variance explanations for items over 10% of budget\n"
        "- Projected spending for Q4\n\n"
        "Let me know if you have any questions.\n\n"
        "Thanks,\nDavid Park\nFinance Department"
    ),
    timestamp="2025-03-15T11:30:00Z",
)

EMAILS[6] = _email(
    id=6,
    sender_name="Prince Abubakar",
    sender_email="princewealthfund@gmail.com",
    subject="CONGRATULATIONS!! You Have Been Selected for $5,000,000 Grant",
    body=(
        "Dear Beloved,\n\n"
        "I am Prince Abubakar from the Royal Family of Nigeria. I am writing to "
        "inform you that you have been selected as the beneficiary of a "
        "$5,000,000 charitable grant from the Royal Foundation.\n\n"
        "To claim your grant, please provide:\n"
        "- Full legal name\n"
        "- Bank account number and routing number\n"
        "- Copy of government-issued ID\n"
        "- Processing fee of $500 via Western Union\n\n"
        "This is a LIMITED TIME OFFER. Reply within 48 hours or your grant will "
        "be reassigned.\n\n"
        "God bless,\nPrince Abubakar"
    ),
    timestamp="2025-03-15T03:22:00Z",
)

EMAILS[7] = _email(
    id=7,
    sender_name="QA Team",
    sender_email="qa@company.com",
    subject="Bug #4521: Login page crashes on mobile Safari iOS 17",
    body=(
        "Bug Report #4521\n"
        "Priority: High\n"
        "Environment: Production\n\n"
        "Steps to reproduce:\n"
        "1. Open the login page on Safari iOS 17.3+\n"
        "2. Enter valid credentials\n"
        "3. Tap 'Sign In' button\n"
        "4. App crashes with white screen\n\n"
        "Expected: User is logged in and redirected to dashboard\n"
        "Actual: App crashes, requires force quit and restart\n\n"
        "Impact: Affects approximately 15% of our mobile users (based on "
        "analytics). Crash rate increased 340% since last deployment.\n\n"
        "Stack trace attached.\n\n"
        "- QA Team"
    ),
    timestamp="2025-03-15T13:45:00Z",
    attachments=["crash_stacktrace_4521.log"],
)

EMAILS[8] = _email(
    id=8,
    sender_name="Jane Smith",
    sender_email="jane.smith@partnerco.com",
    subject="Partnership proposal - Co-marketing opportunity for Q4",
    body=(
        "Hi team,\n\n"
        "I represent PartnerCo and we'd like to explore a co-marketing "
        "opportunity for Q4. Our user bases have significant overlap and we "
        "believe a joint campaign could benefit both companies.\n\n"
        "Proposed collaboration:\n"
        "- Joint webinar series (3 sessions)\n"
        "- Cross-promotional email campaign\n"
        "- Shared blog content\n\n"
        "We've done similar partnerships with CompanyX and CompanyY with great "
        "results (30% lift in qualified leads).\n\n"
        "Would love to schedule a call to discuss further. Are you available "
        "next week?\n\n"
        "Best,\nJane Smith\nHead of Partnerships, PartnerCo"
    ),
    timestamp="2025-03-15T12:00:00Z",
)

EMAILS[9] = _email(
    id=9,
    sender_name="John Doe",
    sender_email="john.doe@customer.com",
    subject="RE: RE: RE: Still waiting for refund #REF-7832 - THIRD TIME ASKING",
    body=(
        "This is the THIRD time I'm writing about my refund request #REF-7832.\n\n"
        "I was promised by your support agent (ticket #SUP-11234) that the refund "
        "of $459.99 would be processed within 5 business days. It has now been "
        "THREE WEEKS and I still haven't received it.\n\n"
        "I have:\n"
        "- Called your support line twice (45 min wait each time)\n"
        "- Sent two previous emails (no response to either)\n"
        "- Filed a dispute with my credit card company\n\n"
        "If this is not resolved within 24 hours, I will:\n"
        "1. File a complaint with the Better Business Bureau\n"
        "2. Leave negative reviews on every platform\n"
        "3. Consult with my attorney about small claims court\n\n"
        "I am EXTREMELY disappointed with your customer service.\n\n"
        "John Doe\n"
        "Customer since 2019"
    ),
    timestamp="2025-03-15T14:20:00Z",
    is_reply=True,
)

EMAILS[10] = _email(
    id=10,
    sender_name="Tom Wilson",
    sender_email="tom.w@company.com",
    subject="RE: Project Alpha timeline update",
    body=(
        "Hi Alex,\n\n"
        "Design reviews are done. I've uploaded the final mockups to the shared "
        "drive. The client approved the revised color scheme yesterday.\n\n"
        "Given that designs are ahead of schedule, I think we can move the backend "
        "development deadline up by two weeks. What do you think?\n\n"
        "Key milestones:\n"
        "- Design: COMPLETE\n"
        "- Frontend prototype: 60% done\n"
        "- Backend API: Not started\n"
        "- QA: Scheduled for July\n\n"
        "- Tom"
    ),
    timestamp="2025-03-15T11:00:00Z",
    thread_id=100,
    is_reply=True,
)

EMAILS[11] = _email(
    id=11,
    sender_name="Maria Garcia",
    sender_email="maria.garcia@customer.com",
    subject="Dashboard loading times are terrible - need batch export feature",
    body=(
        "Hi,\n\n"
        "I've been a customer for 2 years and the dashboard performance has "
        "degraded significantly. Pages that used to load in 2 seconds now take "
        "15-20 seconds. This is especially bad when viewing reports with more "
        "than 1000 rows.\n\n"
        "What I really need is a batch export feature so I don't have to wait "
        "for the dashboard to render every time I need data. An API endpoint or "
        "scheduled CSV export would solve 90% of my workflow issues.\n\n"
        "I know this might be a feature request, but the current performance "
        "makes the product nearly unusable for my use case.\n\n"
        "Happy to provide more details or join a user research call.\n\n"
        "Maria Garcia\n"
        "Data Analyst, MidSize Corp"
    ),
    timestamp="2025-03-15T13:15:00Z",
)

EMAILS[12] = _email(
    id=12,
    sender_name="Lisa Wong",
    sender_email="lisa.wong@vipclient.com",
    subject="URGENT: API rate limit errors blocking our product launch THIS WEEK",
    body=(
        "Hi team,\n\n"
        "Our engineering team is integrating your API for a major product launch "
        "happening THIS FRIDAY. We're consistently hitting rate limit errors "
        "(HTTP 429) that are blocking our QA process.\n\n"
        "Details:\n"
        "- Enterprise plan: ENT-PREMIUM-0089\n"
        "- Current rate limit: 1000 req/min\n"
        "- Needed: 5000 req/min (at minimum during launch)\n"
        "- Errors started: 2 days ago\n"
        "- Endpoint: /api/v2/batch-process\n\n"
        "Our contract includes priority support and we were told rate limits "
        "could be adjusted for enterprise customers. Can someone from your "
        "engineering team get on a call with us TODAY?\n\n"
        "This is a $2M deal that depends on a successful launch.\n\n"
        "Lisa Wong\n"
        "CTO, VIPClient Inc"
    ),
    timestamp="2025-03-15T14:50:00Z",
)


# ---------------------------------------------------------------------------
# Task definitions
# ---------------------------------------------------------------------------

TASKS: Dict[str, Dict[str, Any]] = {
    "priority_classification": {
        "description": (
            "You are an email triage assistant. Your job is to classify the "
            "priority of each email in the inbox.\n\n"
            "Priority levels:\n"
            "- urgent: Requires immediate action, system outages or critical issues\n"
            "- high: Important issues that need attention soon\n"
            "- normal: Standard requests with reasonable deadlines\n"
            "- low: Informational, newsletters, social, non-time-sensitive\n\n"
            "For each email, use classify_priority to set its priority level.\n"
            "When you have classified ALL emails, use submit to finish."
        ),
        "email_ids": [1, 2, 3, 4, 5],
        "required_actions": ["classify_priority"],
        "available_actions": ["classify_priority", "submit"],
        "max_steps": 15,
    },
    "full_triage": {
        "description": (
            "You are an email triage assistant. Your job is to fully triage "
            "each email in the inbox by:\n"
            "1. Classifying priority (urgent/high/normal/low)\n"
            "2. Classifying category (bug_report/feature_request/support/"
            "billing/general/spam)\n"
            "3. Assigning to the correct department (engineering/support/sales/"
            "marketing/finance/management/hr)\n"
            "4. Flagging spam emails using flag_spam\n\n"
            "For each email, perform ALL applicable actions.\n"
            "When you have fully triaged ALL emails, use submit to finish."
        ),
        "email_ids": [1, 2, 3, 4, 5, 6, 7, 8],
        "required_actions": [
            "classify_priority",
            "classify_category",
            "assign_department",
            "flag_spam",
        ],
        "available_actions": [
            "classify_priority",
            "classify_category",
            "assign_department",
            "flag_spam",
            "submit",
        ],
        "max_steps": 30,
    },
    "inbox_management": {
        "description": (
            "You are a senior email triage assistant handling a complex inbox. "
            "Your job is to:\n"
            "1. Classify priority (urgent/high/normal/low)\n"
            "2. Classify category (bug_report/feature_request/support/"
            "billing/general/spam)\n"
            "3. Assign to department (engineering/support/sales/marketing/"
            "finance/management/hr)\n"
            "4. Flag spam emails\n"
            "5. Escalate emails that show customer frustration, threats of "
            "legal action, or VIP/enterprise customers with blocking issues\n"
            "6. Draft brief professional replies for emails that need "
            "escalation (acknowledge the issue, apologize, promise follow-up)\n\n"
            "Pay attention to:\n"
            "- Email threads (thread_id) — related emails should have "
            "consistent handling\n"
            "- Subtle cues about urgency and customer sentiment\n"
            "- Emails that combine complaints with feature requests\n\n"
            "When done, use submit to finish."
        ),
        "email_ids": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        "required_actions": [
            "classify_priority",
            "classify_category",
            "assign_department",
            "flag_spam",
            "escalate",
            "draft_reply",
        ],
        "available_actions": [
            "classify_priority",
            "classify_category",
            "assign_department",
            "flag_spam",
            "escalate",
            "draft_reply",
            "submit",
        ],
        "max_steps": 50,
    },
}


def get_task_emails(task_name: str) -> List[Dict[str, Any]]:
    """Return the list of emails for a given task."""
    task = TASKS.get(task_name)
    if not task:
        raise ValueError(f"Unknown task: {task_name}")
    return [EMAILS[eid] for eid in task["email_ids"]]


def get_task_ground_truth(task_name: str) -> Dict[int, Dict[str, Any]]:
    """Return ground truth for emails in a given task."""
    task = TASKS.get(task_name)
    if not task:
        raise ValueError(f"Unknown task: {task_name}")
    return {eid: GROUND_TRUTH[eid] for eid in task["email_ids"]}
