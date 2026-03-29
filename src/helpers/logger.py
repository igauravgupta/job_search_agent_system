from __future__ import annotations

from datetime import datetime


def log_message(file_name: str, function_name: str, message: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}]: ({file_name}.{function_name}):{message}")
