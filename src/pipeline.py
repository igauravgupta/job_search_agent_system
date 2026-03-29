from __future__ import annotations

from pathlib import Path

from helpers.logger import log_message
from helpers.resume_parser import extract_resume_text
from agents.job_search_agent import JobSearchAgent
from core.models import Preferences, DbState, UserProfile
from core.dto import Storage
from core.config import AppConfig
config = AppConfig.load()

def run_pipeline(
    resume_path: str,
    preferences: Preferences,
    storage: Storage,
) -> DbState:
    log_message(Path(__file__).name, "run_pipeline", "extracting resume text")
    resume_text = extract_resume_text(resume_path)
    user = UserProfile(resume_text=resume_text)

    log_message(Path(__file__).name, "run_pipeline", "loading stored state")
    state = storage.load()
    state.user = user
    state.preferences = preferences

    log_message(Path(__file__).name, "run_pipeline", "running job search agent")
    agent1 = JobSearchAgent(config, config.tavily_api_key)
    jobs = agent1.run(preferences)
    log_message(Path(__file__).name, "run_pipeline", f"updating storage with {len(jobs)} jobs")
    state = storage.update_jobs(state, jobs)
    log_message(Path(__file__).name, "run_pipeline", "saving state to db.json")
    storage.save(state)

    log_message(Path(__file__).name, "run_pipeline", "pipeline run complete")
    return state
