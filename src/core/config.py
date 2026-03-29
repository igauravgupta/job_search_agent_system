from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class AppConfig:
    litellm_model: str
    litellm_api_key: str | None
    tavily_api_key: str | None

    @staticmethod
    def load() -> "AppConfig":
        load_dotenv()
        return AppConfig(
            litellm_model=os.getenv("LITELLM_MODEL", "gpt-4o-mini"),
            litellm_api_key=os.getenv("LITELLM_API_KEY"),
            tavily_api_key=os.getenv("TAVILY_API_KEY"),
        )

