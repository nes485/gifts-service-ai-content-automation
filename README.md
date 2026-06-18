# Gifts Service – AI Content Automation Pipeline (Prototype)

A working prototype of an **AI-powered content automation system**, built to
demonstrate the core architecture described in Gifts Service's internship
job description: turning incoming content requests into ready-to-review
blog posts, LinkedIn updates, and product descriptions — automatically.

> **Status:** Functional prototype with mocked external integrations
> (Gmail, WordPress) so it can be cloned and run in minutes without any
> production credentials. Built to show what could realistically be
> delivered and hardened during a 1-month remote internship.

## How it works

```
Incoming email (mocked Gmail inbox)
        │
        ▼
fetch_emails()              services/email_service.py
        │
        ▼
generate_content()          services/ai_service.py        (OpenAI, Structured Outputs / JSON mode)
        │
        ├──► publish_to_wordpress()   services/wordpress_service.py   (POST /wp-json/wp/v2/posts, status: draft)
        │
        └──► send_notification_email() services/notification_service.py (SMTP, notifies the content manager)
```

1. **Email ingestion** – `fetch_emails()` reads sample content-request
   emails. In production this will use **Google OAuth 2.0** against the
   real Gmail API; the mock keeps the same data shape so swapping it in
   later is a drop-in change.
2. **AI content generation** – `generate_content()` sends the email body
   to an LLM (OpenAI, easily swappable for Gemini) and gets back a
   **strict JSON-schema response** containing a blog title, blog body,
   LinkedIn post, and product description — no fragile text parsing.
3. **Publishing** – `publish_to_wordpress()` shows exactly how the
   generated blog post would be pushed to a live WordPress site as a
   **draft**, via the standard `/wp-json/wp/v2/posts` REST endpoint and
   an Application Password.
4. **Human-in-the-loop review** – `send_notification_email()` emails the
   content manager (e.g. Jan) with the generated content so nothing goes
   live without sign-off.

The whole pipeline is also exposed as a tiny Flask API, so it can be
triggered with a single request instead of only running as a script.

## Project structure

```
gifts-service-ai-content-automation/
├── main.py                        # Flask app + pipeline orchestration
├── config.py                      # Centralized environment configuration
├── requirements.txt
├── .env.example
├── .gitignore
├── mock_data/
│   └── mock_emails.json           # Sample content-request emails
├── services/
│   ├── email_service.py           # Gmail simulation (fetch_emails)
│   ├── ai_service.py              # LLM content generation (generate_content)
│   ├── wordpress_service.py       # WordPress REST API draft publishing
│   └── notification_service.py    # SMTP approval notification
└── tests/
    └── test_email_service.py
```

## Getting started

```bash
git clone <this-repo-url>
cd gifts-service-ai-content-automation
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # then fill in your own API keys / SMTP credentials
```

Run the pipeline once as a script:

```bash
python main.py
```

Or run it as an API and trigger it on demand:

```bash
flask --app main run
curl -X POST http://localhost:5000/run-pipeline
```

Run the test suite:

```bash
pytest
```

## What's mocked vs. real in this prototype

| Component             | This prototype                          | Production version                              |
|------------------------|------------------------------------------|---------------------------------------------------|
| Email ingestion         | Reads `mock_data/mock_emails.json`        | Gmail API with Google OAuth 2.0                   |
| AI content generation   | **Real** OpenAI API call, JSON-schema mode| Same, possibly with Gemini fallback / A/B testing |
| WordPress publishing    | **Real** REST call, gracefully handles no live site configured | Same call against the live site                   |
| Approval notification   | **Real** SMTP call                        | Same, possibly Slack/Teams integration added       |

## Roadmap for the 1-month internship

- Replace the mock email reader with real Gmail OAuth 2.0 + label-based filtering.
- Add a lightweight approval UI (approve/edit/reject) instead of email-only review.
- Add content versioning and a simple admin dashboard for past generations.
- Add automated tests for the AI and WordPress services (currently only the email service is covered).
- Add Gemini as a secondary AI provider for cost/quality comparison.

## Why this matters

This prototype isn't meant to be feature-complete — it's meant to prove
that the core architecture for the role (email ingestion → AI generation →
publishing → review) can be designed, implemented, and documented cleanly
within a short timeframe, and that it can keep growing safely during a
remote internship.
