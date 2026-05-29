import re
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup, Tag

from src.config import LOGIN_PATH

CONTENT_SELECTORS = (
    ".lite-block",
    ".builder",
    ".standard-page-content",
    ".lesson-content",
    "main",
)

EXCLUDED_ANCESTORS = {"nav", "header", "footer", "aside"}
STRIP_TAGS = ("script", "style", "noscript")

TITLE_SUFFIX_RE = re.compile(
    r"\s*[\|\-–—]\s*(?:GetCourse|Zerocoder|Университет|University).*$",
    re.IGNORECASE,
)


class ScrapeError(Exception):
    pass


def _is_login_page(url: str, html: str) -> bool:
    if LOGIN_PATH in url:
        return True
    if "state-login" in html and "loginUserForm" in html:
        return True
    return False


def _clean_title(raw: str) -> str:
    title = raw.strip()
    title = TITLE_SUFFIX_RE.sub("", title).strip()
    return title or "Untitled Lesson"


def _extract_title(soup: BeautifulSoup) -> str:
    for selector in (".lesson-title-value", ".lesson-title", "h1"):
        el = soup.select_one(selector)
        if el:
            text = el.get_text(" ", strip=True)
            if text:
                return _clean_title(text)

    og = soup.find("meta", property="og:title")
    if og and og.get("content"):
        return _clean_title(og["content"])

    if soup.title and soup.title.string:
        return _clean_title(soup.title.string)

    return "Untitled Lesson"


NOISE_SELECTORS = (
    ".breadcrumb",
    ".breadcrumbs",
    ".lesson-navigation",
    ".lesson-navigation-row",
    ".answer-form",
    ".lesson-send-answer-block",
    ".addfile-block",
    ".lesson-toolbar",
)


def _remove_noise(root: Tag) -> None:
    for selector in NOISE_SELECTORS:
        for el in root.select(selector):
            el.decompose()


def _element_text_length(el: Tag) -> int:
    return len(el.get_text(" ", strip=True))


def _is_inside_excluded(el: Tag) -> bool:
    for parent in el.parents:
        if isinstance(parent, Tag) and parent.name in EXCLUDED_ANCESTORS:
            return True
    return False


def _extract_content(soup: BeautifulSoup) -> Tag:
    best: Tag | None = None
    best_len = 0

    for selector in CONTENT_SELECTORS:
        for el in soup.select(selector):
            if not isinstance(el, Tag) or _is_inside_excluded(el):
                continue
            length = _element_text_length(el)
            if length > best_len:
                best = el
                best_len = length

    if best is not None and best_len > 0:
        return best

    body = soup.body
    if body and isinstance(body, Tag):
        return body

    raise ScrapeError("Could not find lesson content on page")


def _strip_unwanted_tags(root: Tag) -> None:
    for tag_name in STRIP_TAGS + tuple(EXCLUDED_ANCESTORS):
        for el in root.find_all(tag_name):
            el.decompose()


def fetch_lesson(session: requests.Session, lesson_url: str) -> tuple[str, str]:
    parsed = urlparse(lesson_url)
    if not parsed.scheme or not parsed.netloc:
        raise ScrapeError(f"Invalid lesson URL: {lesson_url}")

    try:
        response = session.get(lesson_url, timeout=30, allow_redirects=True)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise ScrapeError(f"Failed to fetch lesson: {exc}") from exc

    if _is_login_page(response.url, response.text):
        raise ScrapeError(
            "Not authenticated — redirected to login page. Check ZEROCODER_USER and ZEROCODER_PASSWORD."
        )

    soup = BeautifulSoup(response.text, "lxml")
    title = _extract_title(soup)
    content_root = _extract_content(soup)
    _remove_noise(content_root)
    _strip_unwanted_tags(content_root)

    return title, str(content_root)
