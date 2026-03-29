from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class SalaryRange(BaseModel):
    min: Optional[float] = None
    max: Optional[float] = None
    currency: Optional[str] = None

class BasicInfo(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None


class Preferences(BaseModel):
    preferred_locations: List[str] = Field(default_factory=list)
    preferred_roles: List[str] = Field(default_factory=list)
    platforms: List[str] = Field(default_factory=list)
    salary_range: SalaryRange = Field(default_factory=SalaryRange)
    brand_values: List[str] = Field(default_factory=list)
    tech_knowledge: List[str] = Field(default_factory=list)
    basic_info: BasicInfo = Field(default_factory=BasicInfo)


class UserProfile(BaseModel):
    resume_text: str
    extracted_skills: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class JobPosting(BaseModel):
    id: str
    title: str
    company: str
    location: Optional[str] = None
    salary: Optional[str] = None
    url: Optional[str] = None
    source: Optional[str] = None
    description_snippet: Optional[str] = None


class Contact(BaseModel):
    job_id: str
    name: Optional[str] = None
    role: Optional[str] = None
    email: Optional[str] = None
    source: Optional[str] = None
    confidence: Optional[float] = None


class OutreachMessage(BaseModel):
    job_id: str
    contact_email: str
    subject: str
    body: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SendLog(BaseModel):
    contact_email: str
    job_id: str
    status: str
    error: Optional[str] = None
    sent_at: datetime = Field(default_factory=datetime.utcnow)


class DbState(BaseModel):
    user: Optional[UserProfile] = None
    preferences: Optional[Preferences] = None
    jobs: List[JobPosting] = Field(default_factory=list)
    contacts: List[Contact] = Field(default_factory=list)
    messages: List[OutreachMessage] = Field(default_factory=list)
    send_log: List[SendLog] = Field(default_factory=list)
