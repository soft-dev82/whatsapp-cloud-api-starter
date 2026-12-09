import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

# Load .env before reading any settings
load_dotenv()


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default)


@dataclass
class Settings:
    """Application settings loaded from environment variables."""

    WHATSAPP_TOKEN: str = field(default_factory=lambda: _env("WHATSAPP_TOKEN"))
    WHATSAPP_PHONE_NUMBER_ID: str = field(default_factory=lambda: _env("WHATSAPP_PHONE_NUMBER_ID"))
    WHATSAPP_SECRET: str = field(default_factory=lambda: _env("WHATSAPP_SECRET"))
    VERIFY_TOKEN: str = field(default_factory=lambda: _env("VERIFY_TOKEN"))
    GRAPH_API_VERSION: str = field(default_factory=lambda: _env("GRAPH_API_VERSION", "v21.0"))

    @property
    def BASE_URL(self) -> str:
        return f"https://graph.facebook.com/{self.GRAPH_API_VERSION}/{self.WHATSAPP_PHONE_NUMBER_ID}"


settings = Settings()
