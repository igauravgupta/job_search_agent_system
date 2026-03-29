from __future__ import annotations

import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Iterable, List, Tuple
from urllib.parse import urlparse

from core.config import AppConfig
from core.llm import generate_text
from core.models import JobPosting, Preferences
from helpers.logger import log_message
from tavily import TavilyClient


def search_web(api_key: str, query: str, max_results: int = 10) -> list[dict]:
    client = TavilyClient(api_key=api_key)
    response = client.search(query=query, max_results=max_results)
    if isinstance(response, dict):
        return response.get("results", [])
    return response


def stable_id(parts: Iterable[str]) -> str:
    raw = "|".join([p.strip().lower() for p in parts if p])
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()


class JobSearchAgent:
    def __init__(self, config: AppConfig, tavily_api_key: str) -> None:
        self.config = config
        self.tavily_api_key = tavily_api_key

    def run(self, preferences: Preferences) -> List[JobPosting]:
        return collect_jobs(self.config, self.tavily_api_key, preferences)


def collect_jobs(
    config: AppConfig,
    api_key: str,
    preferences: Preferences,
    max_results: int = 10,
) -> List[JobPosting]:
    log_message(Path(__file__).name, "collect_jobs", "building search tasks")
    jobs: list[JobPosting] = []
    roles = preferences.preferred_roles or ["software engineer"]
    locations = preferences.preferred_locations or ["remote"]
    platforms = preferences.platforms or []
    if not platforms:
        log_message(Path(__file__).name, "collect_jobs", "no platforms provided; skipping search")
        return []

    log_message(
        Path(__file__).name,
        "collect_jobs",
        f"building single query for {len(roles)} roles and {len(locations)} locations",
    )
    base_query = _build_advanced_query(config, preferences, roles, locations)

    tasks: list[Tuple[str, str]] = [(base_query, platform) for platform in platforms]
    log_message(Path(__file__).name, "collect_jobs", f"executing {len(tasks)} search tasks")

    with ThreadPoolExecutor(max_workers=min(12, max(1, len(tasks)))) as executor:
        futures = [
            executor.submit(
                _query_platform,
                api_key,
                base_query,
                platform,
                max_results,
            )
            for base_query, platform in tasks
        ]
        for future in as_completed(futures):
            jobs.extend(future.result())
    log_message(Path(__file__).name, "collect_jobs", f"collected {len(jobs)} raw jobs")
    return _dedupe_jobs(jobs)


def _query_platform(
    api_key: str,
    base_query: str,
    platform: str,
    max_results: int,
) -> List[JobPosting]:
    domain = _platform_domain(platform)
    query = f"{base_query} site:{domain}"
    log_message(Path(__file__).name, "_query_platform", f"searching {domain}")
    results = search_web(api_key, query, max_results=max_results)
    log_message(Path(__file__).name, "_query_platform", f"received {len(results)} results from {domain}")
    return _normalize_results(results, platform, domain)


def _normalize_results(results: list[dict], platform: str, domain: str) -> List[JobPosting]:
    normalized: list[JobPosting] = []
    for item in results:
        title = item.get("title") or ""
        url = item.get("url")
        snippet = item.get("content") or item.get("snippet") or ""
        company = _extract_company(item.get("title") or "", item.get("url") or "")
        job_id = stable_id([title, company, url or "", platform, domain])
        normalized.append(
            JobPosting(
                id=job_id,
                title=title,
                company=company or "Unknown",
                location=None,
                salary=None,
                url=url,
                source=platform,
                description_snippet=snippet[:500],
            )
        )
    return normalized


def _build_advanced_query(
    config: AppConfig,
    preferences: Preferences,
    roles: List[str],
    locations: List[str],
) -> str:
    salary_min = preferences.salary_range.min
    salary_max = preferences.salary_range.max
    salary_text = ""
    if salary_min or salary_max:
        salary_text = f"Salary range {salary_min or ''}-{salary_max or ''} {preferences.salary_range.currency or ''}".strip()

    messages = [
        {
            "role": "system",
            "content": (
                "You craft concise, advanced web search queries for job postings. "
                "Return a single-line query only, no quotes or commentary. "
                "Keep the query under 350 characters."
            ),
        },
        {
            "role": "user",
            "content": (
                "Create a search query for job postings with these details:\n"
                f"Roles: {', '.join(roles)}\n"
                f"Locations: {', '.join(locations)}\n"
                f"Tech: {', '.join(preferences.tech_knowledge) or 'N/A'}\n"
                f"Values: {', '.join(preferences.brand_values) or 'N/A'}\n"
                f"{salary_text}"
            ),
        },
    ]
    return generate_text(config, messages)


def _platform_domain(platform: str) -> str:
    value = (platform or "").strip().lower()
    if value.startswith("http://") or value.startswith("https://"):
        parsed = urlparse(value)
        return parsed.netloc.replace("www.", "")
    if "." in value:
        return value
    return f"{value}.com"


def _extract_company(title: str, url: str) -> str:
    if " - " in title:
        return title.split(" - ")[-1].strip()
    if url:
        parsed = urlparse(url)
        host = parsed.netloc.replace("www.", "")
        return host.split(".")[0].title()
    return ""


def _dedupe_jobs(jobs: List[JobPosting]) -> List[JobPosting]:
    seen: set[str] = set()
    unique: list[JobPosting] = []
    for job in jobs:
        if job.id in seen:
            continue
        seen.add(job.id)
        unique.append(job)
    return unique
