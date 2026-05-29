import re

from bs4 import BeautifulSoup
from markdownify import markdownify as md

BLANK_LINES_RE = re.compile(r"\n{3,}")
STRIP_TAGS = ("script", "style", "noscript")


def html_to_markdown(html: str, title: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in STRIP_TAGS:
        for el in soup.find_all(tag):
            el.decompose()
    cleaned_html = str(soup)

    body = md(
        cleaned_html,
        heading_style="ATX",
        bullets="-",
        strip=["script", "style"],
    ).strip()

    body = BLANK_LINES_RE.sub("\n\n", body)
    body = re.sub(r"^#\s+.+\n+", "", body, count=1).strip()
    body = f"# {title}\n\n{body}" if body else f"# {title}"

    return body.strip() + "\n"


def sanitize_filename(title: str) -> str:
    invalid = '<>:"/\\|?*'
    cleaned = "".join("_" if ch in invalid else ch for ch in title)
    cleaned = cleaned.strip(" .")
    return cleaned or "Untitled Lesson"
