# Job Agent System

A Python-based, multi-agent pipeline that discovers jobs, enriches contacts, and drafts personalized outreach emails from your resume and preferences.

## Problem statement

Job search workflows are fragmented: opportunities are scattered across platforms, contact details are hard to find, and outreach requires personalization to be effective. This project aims to automate the repetitive parts of the process while keeping you in control of targeting and messaging.

## What this builds

This system chains three agents into a single run:

- Agent 1 discovers jobs based on role and location preferences.
- Agent 2 enriches contacts for discovered jobs using a provider (Hunter by default).
- Agent 3 generates personalized outreach drafts and optionally sends emails via SMTP.

All outputs are persisted to a local JSON database so you can review, edit, or integrate with other tooling.

## Key features

- Multi-agent pipeline with a single CLI entry point.
- Tavily-powered web search across job platforms.
- Contact enrichment via Hunter (pluggable provider interface).
- LLM-based outreach generation via LiteLLM.
- Dry-run mode for safe testing.
- JSON persistence with strict DTO models via Pydantic.

## How it works

1. Resume PDF text is extracted.
2. Preferences JSON is loaded and validated.
3. Job search runs across platforms and dedupes results.
4. Contact enrichment runs per job posting.
5. Outreach drafts are generated and optionally sent.
6. State is saved to data/db.json.

## Project structure

- [src/main.py](src/main.py) CLI entry point.
- [src/core/](src/core/) Configuration, models, storage, pipeline orchestration.
- [src/agents/](src/agents/) Agent definitions for search, contacts, and outreach.
- [src/providers/](src/providers/) External integrations (Tavily, Hunter, SMTP, LLM).
- [data/input.example.json](data/input.example.json) Sample preferences input.
- [data/db.json](data/db.json) Persisted run output.

## Requirements

- Python 3.10+
- API keys for Tavily and LiteLLM-compatible provider
- Optional: Hunter API key for contact enrichment
- Optional: SMTP credentials for sending emails

## Setup

1. Create and activate a virtual environment.
2. Install dependencies.
3. Configure environment variables.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copy the example env file and fill in keys:

```bash
copy .env.example .env
```

Update your preferences in [data/input.example.json](data/input.example.json) or provide your own JSON file.

## Environment variables

Defined in [.env.example](.env.example):

| Variable         | Required | Description                                |
| ---------------- | -------- | ------------------------------------------ |
| TAVILY_API_KEY   | Yes      | Tavily API key for search.                 |
| LITELLM_MODEL    | Yes      | LiteLLM model name (default: gpt-4o-mini). |
| LITELLM_API_KEY  | Yes      | API key for the LLM provider.              |
| LITELLM_BASE_URL | No       | Custom base URL for the LLM provider.      |
| HUNTER_API_KEY   | No       | Hunter API key for contact enrichment.     |
| SMTP_HOST        | No       | SMTP host for sending emails.              |
| SMTP_PORT        | No       | SMTP port (default 587).                   |
| SMTP_USERNAME    | No       | SMTP username.                             |
| SMTP_PASSWORD    | No       | SMTP password or app password.             |
| SMTP_FROM        | No       | Optional from address override.            |

## Usage

Run the pipeline with a resume PDF and preferences JSON:

```bash
python -m src.main --resume data/resume.pdf --prefs data/input.example.json --dry-run
```

Arguments:

- --resume: Path to resume PDF (default: data/resume.pdf)
- --prefs: Path to preferences JSON (required)
- --db: Path to db.json output (default: data/db.json)
- --dry-run: Skip sending emails and only generate drafts

## Output format

All pipeline output is stored in [data/db.json](data/db.json), including:

- user profile data and extracted resume text
- preferences used for the run
- job postings (deduped)
- enriched contacts
- outreach messages
- send log entries

## Customization

- Add more job sources in [src/providers/job_sources.py](src/providers/job_sources.py).
- Implement additional contact enrichment providers by extending ContactEnricher.
- Adjust outreach prompt logic in [src/agents/agent3_outreach.py](src/agents/agent3_outreach.py).

## Contributing

Contributions are welcome. Please:

1. Fork the repo and create a feature branch.
2. Keep changes focused and add tests if you introduce new behavior.
3. Run a dry-run pipeline before opening a PR.
4. Include a short description of the change and expected behavior.

If you are unsure about a change, open an issue first to discuss the approach.

## Safety and compliance notes

- Respect platform terms of service and robots.txt.
- Avoid sending unsolicited email without consent.
- Use dry-run mode for local testing.

## License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE).
