import os
from dataclasses import dataclass

from dotenv import load_dotenv

DEFAULT_BASE_URL = "https://university.zerocoder.ru"
DEFAULT_OUTPUT_DIR = "output"
LOGIN_PATH = "/cms/system/login"


@dataclass(frozen=True)
class Settings:
    user: str
    password: str
    base_url: str
    output_dir: str

    @property
    def login_url(self) -> str:
        return f"{self.base_url.rstrip('/')}{LOGIN_PATH}"


def load_settings() -> Settings:
    load_dotenv()

    user = os.getenv("ZEROCODER_USER", "").strip()
    password = os.getenv("ZEROCODER_PASSWORD", "").strip()
    base_url = os.getenv("ZEROCODER_BASE_URL", DEFAULT_BASE_URL).strip().rstrip("/")
    output_dir = os.getenv("ZEROCODER_OUTPUT_DIR", DEFAULT_OUTPUT_DIR).strip()

    if not user:
        raise ValueError("ZEROCODER_USER is not set in environment or .env")
    if not password:
        raise ValueError("ZEROCODER_PASSWORD is not set in environment or .env")

    return Settings(
        user=user,
        password=password,
        base_url=base_url,
        output_dir=output_dir,
    )
