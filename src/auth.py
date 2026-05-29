import re
import time

import requests

from src.config import Settings

XDGET_ID_RE = re.compile(
    r'<form[^>]+\bclass="[^"]*\bstate-login[^"]*"[^>]+\bdata-xdget-id="([^"]+)"',
    re.IGNORECASE | re.DOTALL,
)
SIMPLE_SIGN_RE = re.compile(
    r'window\.requestSimpleSign\s*=\s*"([\da-f]+)"',
    re.IGNORECASE,
)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)


class AuthError(Exception):
    pass


def _extract_login_fields(html: str) -> tuple[str, str]:
    xdget_match = XDGET_ID_RE.search(html)
    if not xdget_match:
        raise AuthError("Could not find login form (state-login xdgetId) on login page")

    sign_match = SIMPLE_SIGN_RE.search(html)
    if not sign_match:
        raise AuthError("Could not find window.requestSimpleSign on login page")

    return xdget_match.group(1), sign_match.group(1)


def login(settings: Settings, session: requests.Session | None = None) -> requests.Session:
    sess = session or requests.Session()
    sess.headers["User-Agent"] = USER_AGENT

    login_url = settings.login_url
    try:
        response = sess.get(login_url, timeout=30)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise AuthError(f"Failed to load login page: {exc}") from exc

    try:
        xdget_id, simple_sign = _extract_login_fields(response.text)
    except AuthError:
        raise
    except Exception as exc:
        raise AuthError(f"Failed to parse login page: {exc}") from exc

    payload = {
        "action": "processXdget",
        "xdgetId": xdget_id,
        "params[action]": "login",
        "params[url]": login_url,
        "params[object_type]": "cms_page",
        "params[object_id]": -1,
        "params[email]": settings.user,
        "params[password]": settings.password,
        "requestTime": int(time.time()),
        "requestSimpleSign": simple_sign,
    }

    try:
        post_response = sess.post(login_url, data=payload, timeout=30)
        post_response.raise_for_status()
    except requests.RequestException as exc:
        raise AuthError(f"Login request failed: {exc}") from exc

    body = post_response.text.lower()
    if "wrong" in body and "password" in body:
        raise AuthError("Login failed: invalid email or password")
    if '"success":false' in body.replace(" ", ""):
        raise AuthError("Login failed: server rejected credentials")

    return sess
