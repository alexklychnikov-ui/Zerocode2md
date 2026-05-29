import unittest

from src.converter import html_to_markdown, sanitize_filename


SAMPLE_HTML = """
<div class="lesson-content">
  <h2>Section One</h2>
  <p>This is <strong>bold</strong> text.</p>
  <ul>
    <li>First item</li>
    <li>Second item</li>
  </ul>
  <script>alert('x')</script>
  <style>.hidden { display: none; }</style>
</div>
"""


class TestConverter(unittest.TestCase):
    def test_html_to_markdown_prepends_h1(self):
        result = html_to_markdown(SAMPLE_HTML, "Test Lesson")
        self.assertTrue(result.startswith("# Test Lesson"))
        self.assertIn("**bold**", result)
        self.assertIn("- First item", result)
        self.assertNotIn("alert", result)
        self.assertNotIn(".hidden", result)

    def test_html_to_markdown_uses_provided_title(self):
        html = "<h1>Already There</h1><p>Body</p>"
        result = html_to_markdown(html, "Lesson Title")
        self.assertTrue(result.startswith("# Lesson Title"))
        self.assertIn("Body", result)

    def test_clean_excessive_blank_lines(self):
        html = "<p>Line one</p><p>Line two</p>"
        result = html_to_markdown(html, "Title")
        self.assertNotIn("\n\n\n", result)

    def test_sanitize_filename_windows(self):
        raw = 'OV05. Резюме: СП/КП <>:"/\\|?*'
        safe = sanitize_filename(raw)
        for ch in '<>:"/\\|?*':
            self.assertNotIn(ch, safe)
        self.assertIn("OV05", safe)


if __name__ == "__main__":
    unittest.main()
