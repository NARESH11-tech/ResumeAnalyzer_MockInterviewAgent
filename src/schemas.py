# src/schemas.py
from typing import List, Optional
from pydantic import BaseModel, Field


class ResumeSchema(BaseModel):
    # Basic Info
    name: Optional[str] = None
    total_experience_years: Optional[int] = None

    # Skills
    tech_stack: List[str] = Field(default_factory=list)
    technical_skills: List[str] = Field(default_factory=list)
    domains: List[str] = Field(default_factory=list)

    # Projects
    projects: List[str] = Field(default_factory=list)

    # Education
    education: List[str] = Field(default_factory=list)


class JDRequirements(BaseModel):
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    experience_required: Optional[int] = None
    education_required: Optional[str] = None
    responsibilities: List[str] = Field(default_factory=list)
    domain: Optional[str] = None


class MatchResult(BaseModel):
    match_score: int
    matched_skills: List[str]
    missing_skills: List[str]
    summary: str


class SkillGapResult(BaseModel):
    missing_skills: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)


class EvaluationResult(BaseModel):
    score: int = Field(description="Strict score from 0 to 10")
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    improvement_tips: List[str] = Field(default_factory=list)