from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable
from .models import DbState, JobPosting, Contact, OutreachMessage, SendLog


class Storage:
    def __init__(self, file_path: str) -> None:
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> DbState:
        if not self.file_path.exists():
            return DbState()
        raw = json.loads(self.file_path.read_text(encoding="utf-8"))
        return DbState.model_validate(raw)

    def save(self, state: DbState) -> None:
        payload = state.model_dump(mode="json")
        self.file_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def update_jobs(self, state: DbState, jobs: Iterable[JobPosting]) -> DbState:
        state.jobs = list(jobs)
        return state

    def update_contacts(self, state: DbState, contacts: Iterable[Contact]) -> DbState:
        state.contacts = list(contacts)
        return state

    def update_messages(self, state: DbState, messages: Iterable[OutreachMessage]) -> DbState:
        state.messages = list(messages)
        return state

    def update_send_log(self, state: DbState, logs: Iterable[SendLog]) -> DbState:
        state.send_log = list(logs)
        return state
