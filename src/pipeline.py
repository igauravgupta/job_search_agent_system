from __future__ import annotations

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
    resume_text = extract_resume_text(resume_path)
    user = UserProfile(resume_text=resume_text)

    state = storage.load()
    state.user = user
    state.preferences = preferences

    agent1 = JobSearchAgent(config, config.tavily_api_key)
    jobs = agent1.run(preferences)
    state = storage.update_jobs(state, jobs)

    return state
