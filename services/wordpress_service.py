"""
WordPress Publishing Service
-----------------------------
Demonstrates how generated blog content would be pushed to a real
WordPress site as a draft post via the WordPress REST API
(/wp-json/wp/v2/posts), authenticating with a WordPress Application
Password.

No live WordPress site is required to run this prototype: network or
auth failures are caught and logged so the rest of the pipeline can
keep running during a local demo.
"""

import logging
import os
from typing import Dict

import requests
from requests.auth import HTTPBasicAuth

logger = logging.getLogger(__name__)


class WordPressServiceError(Exception):
    """Raised when required WordPress configuration is missing."""


def publish_to_wordpress(blog_title: str, blog_content: str) -> Dict:
    """
    Publish a blog post to WordPress as a draft using the REST API.

    Endpoint: POST {WORDPRESS_BASE_URL}/wp-json/wp/v2/posts
    Auth: HTTP Basic Auth with a WordPress Application Password
          (see: https://make.wordpress.org/core/2020/11/05/application-passwords-integration-guide/)

    Args:
        blog_title: Title of the blog post.
        blog_content: Body of the blog post (HTML or plain text).

    Returns:
        The parsed JSON response from WordPress on success, or a dict
        describing a simulated call when no live site is reachable.

    Raises:
        WordPressServiceError: If required configuration is missing.
    """
    base_url = os.getenv("WORDPRESS_BASE_URL")
    username = os.getenv("WORDPRESS_USERNAME")
    app_password = os.getenv("WORDPRESS_APPLICATION_PASSWORD")

    if not base_url or not username or not app_password:
        raise WordPressServiceError(
            "WordPress credentials are not fully configured. Check "
            "WORDPRESS_BASE_URL, WORDPRESS_USERNAME and "
            "WORDPRESS_APPLICATION_PASSWORD in your .env file."
        )

    endpoint = f"{base_url.rstrip('/')}/wp-json/wp/v2/posts"
    payload = {
        "title": blog_title,
        "content": blog_content,
        "status": "draft",  # Always created as a draft, pending manual review
    }

    try:
        response = requests.post(
            endpoint,
            json=payload,
            auth=HTTPBasicAuth(username, app_password),
            timeout=10,
        )
        response.raise_for_status()
        logger.info("Draft post created on WordPress: %s", endpoint)
        return response.json()

    except requests.exceptions.RequestException as exc:
        # This prototype has no live WordPress site configured by default,
        # so this branch is expected during local demos. We log the
        # attempted call instead of crashing the pipeline.
        logger.warning(
            "Could not reach WordPress site at %s (%s). This is expected "
            "in the demo environment; in production this call would "
            "create a real draft post.",
            endpoint,
            exc,
        )
        return {
            "status": "simulated",
            "endpoint": endpoint,
            "title": blog_title,
            "note": "No live WordPress site configured for this demo.",
        }
