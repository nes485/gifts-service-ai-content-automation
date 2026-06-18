"""
Gifts Service - AI Content Automation Pipeline
=================================================

Prototype pipeline:
    1. Fetch content-request emails (mocked Gmail inbox).
    2. Generate structured marketing content with an LLM.
    3. Publish the blog post to WordPress as a draft.
    4. Notify the content manager by email that new content is ready
       for review.

Run as a one-off script:
    $ python main.py

Or run as a small Flask API to trigger the pipeline on demand:
    $ flask --app main run
    $ curl -X POST http://localhost:5000/run-pipeline
"""
import os
from dotenv import load_dotenv

load_dotenv()
import logging

from flask import Flask, jsonify

from services.ai_service import AIServiceError, generate_content
from services.email_service import fetch_emails
from services.notification_service import (
    NotificationServiceError,
    send_notification_email,
)
from services.wordpress_service import WordPressServiceError, publish_to_wordpress

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


def run_pipeline() -> list:
    """
    Run the full email -> AI content -> WordPress draft -> notification
    pipeline for every mock email, and return a summary of the results.
    """
    results = []
    emails = fetch_emails()

    for email in emails:
        email_id = email.get("id", "unknown")
        logger.info("Processing email %s: %s", email_id, email.get("subject"))

        try:
            content = generate_content(email["body"])
        except AIServiceError as exc:
            logger.error("Skipping email %s due to AI error: %s", email_id, exc)
            results.append(
                {
                    "email_id": email_id,
                    "status": "failed",
                    "stage": "ai_generation",
                    "error": str(exc),
                }
            )
            continue

        try:
            wp_result = publish_to_wordpress(
                content["blog_title"], content["blog_content"]
            )
        except WordPressServiceError as exc:
            logger.error("WordPress publish failed for email %s: %s", email_id, exc)
            wp_result = {"status": "error", "error": str(exc)}

        try:
            send_notification_email(
                subject=f"[Review needed] New content ready: {content['blog_title']}",
                body=(
                    f"A new piece of content was generated from email "
                    f"'{email.get('subject')}'.\n\n"
                    f"Blog title: {content['blog_title']}\n\n"
                    f"Blog content:\n{content['blog_content']}\n\n"
                    f"LinkedIn post:\n{content['linkedin_post']}\n\n"
                    f"Product description:\n{content['product_description']}\n\n"
                    f"WordPress draft status: {wp_result.get('status', 'unknown')}"
                ),
            )
            notification_status = "sent"
        except NotificationServiceError as exc:
            logger.error("Notification failed for email %s: %s", email_id, exc)
            notification_status = f"failed: {exc}"

        results.append(
            {
                "email_id": email_id,
                "status": "completed",
                "generated_content": content,
                "wordpress_result": wp_result,
                "notification_status": notification_status,
            }
        )

    return results


@app.route("/health", methods=["GET"])
def health():
    """Simple health check endpoint."""
    return jsonify({"status": "ok"})


@app.route("/run-pipeline", methods=["POST"])
def run_pipeline_endpoint():
    """Trigger the full content automation pipeline on demand."""
    try:
        results = run_pipeline()
        return jsonify({"results": results}), 200
    except Exception as exc:  # top-level safety net for the demo API
        logger.exception("Pipeline run failed")
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    # Running directly executes the pipeline once in the console,
    # which is useful for quick local testing without curl/Postman.
    output = run_pipeline()
    for item in output:
        print(item)
