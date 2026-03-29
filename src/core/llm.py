from __future__ import annotations

from typing import List, Dict, Any
import litellm
from core.config import AppConfig


def generate_text(config: AppConfig, messages: List[Dict[str, Any]]) -> str:
    response = litellm.completion(
        model=config.litellm_model,
        messages=messages,
        api_key=config.litellm_api_key,
        base_url=config.litellm_base_url,
        temperature=0.3,
    )
    return response["choices"][0]["message"]["content"].strip()
