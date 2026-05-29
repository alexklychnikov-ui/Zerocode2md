import unittest

from src.config import Settings
from src.urls import UrlError, normalize_lesson_url

SETTINGS = Settings(
    user="u",
    password="p",
    base_url="https://university.zerocoder.ru",
    output_dir="output",
)


class TestUrls(unittest.TestCase):
    def test_accepts_query_id_format(self):
        url = "https://university.zerocoder.ru/pl/teach/control/lesson/view?id=343667586"
        self.assertEqual(normalize_lesson_url(url, SETTINGS), url)

    def test_accepts_path_id_format(self):
        url = "https://university.zerocoder.ru/teach/control/lesson/view/id/343667586"
        self.assertEqual(normalize_lesson_url(url, SETTINGS), url)

    def test_accepts_extra_query_params(self):
        url = "https://university.zerocoder.ru/pl/teach/control/lesson/view?id=1&editMode=0"
        self.assertEqual(normalize_lesson_url(url, SETTINGS), url)

    def test_rejects_wrong_host(self):
        with self.assertRaises(UrlError):
            normalize_lesson_url(
                "https://other.example.com/pl/teach/control/lesson/view?id=1",
                SETTINGS,
            )

    def test_rejects_non_lesson_path(self):
        with self.assertRaises(UrlError):
            normalize_lesson_url(
                "https://university.zerocoder.ru/pl/teach/control/stream/view?id=1",
                SETTINGS,
            )


if __name__ == "__main__":
    unittest.main()
