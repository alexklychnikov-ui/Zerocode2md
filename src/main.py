import argparse
import sys
from pathlib import Path

from src.auth import AuthError, login
from src.config import load_settings
from src.converter import html_to_markdown, sanitize_filename
from src.scraper import ScrapeError, fetch_lesson
from src.urls import UrlError, normalize_lesson_url


def write_markdown(output_dir: str, title: str, markdown: str) -> Path:
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    safe_title = sanitize_filename(title)
    file_path = out_path / f"Zerocoder - {safe_title}.md"
    file_path.write_text(markdown, encoding="utf-8")
    return file_path


def run(lesson_url: str) -> Path:
    settings = load_settings()
    url = normalize_lesson_url(lesson_url, settings)
    session = login(settings)
    title, html = fetch_lesson(session, url)
    markdown = html_to_markdown(html, title)
    return write_markdown(settings.output_dir, title, markdown)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert a Zerocoder GetCourse lesson URL to Markdown."
    )
    parser.add_argument("lesson_url", help="Full URL of the lesson page")
    args = parser.parse_args(argv)

    try:
        saved = run(args.lesson_url)
    except (AuthError, ScrapeError, ValueError, UrlError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(saved)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
