import re
from urllib.parse import urlparse

from src.config import Settings

LESSON_PATH_RE = re.compile(
    r"/teach/control/lesson/view(?:/id/\d+|\?.*\bid=\d+)",
    re.IGNORECASE,
)


class UrlError(ValueError):
    pass


def normalize_lesson_url(raw_url: str, settings: Settings) -> str:
    url = raw_url.strip()
    if not url:
        raise UrlError("URL is empty")

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise UrlError(f"Unsupported scheme: {parsed.scheme or '(none)'}")
    if not parsed.netloc:
        raise UrlError(f"Invalid URL: {url}")

    expected = urlparse(settings.base_url)
    if parsed.netloc.lower() != expected.netloc.lower():
        raise UrlError(
            f"URL host '{parsed.netloc}' does not match platform "
            f"'{expected.netloc}'. Set ZEROCODER_BASE_URL if using another domain."
        )

    if not LESSON_PATH_RE.search(parsed.path + ("?" + parsed.query if parsed.query else "")):
        raise UrlError(
            "URL does not look like a GetCourse lesson page. "
            "Expected path like /pl/teach/control/lesson/view?id=123 "
            "or /teach/control/lesson/view/id/123"
        )

    return url
