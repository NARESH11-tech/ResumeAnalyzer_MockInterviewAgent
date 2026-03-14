# src/pipeline/matcher.py
import json

from src.config import llm
from src.schemas import MatchResult
from src.prompts import MATCH_SUMMARY_PROMPT_TEMPLATE


def compute_match_score(resume_structured: dict, jd_requirements: dict):
    # Normalize resume skills
    resume_skills = set(
        skill.strip().lower()
        for skill in resume_structured.get("tech_stack", [])
        if skill
    )
    resume_skills.update(
        skill.strip().lower()
        for skill in resume_structured.get("technical_skills", [])
        if skill
    )

    # Normalize JD required skills
    jd_required_skills = set(
        skill.strip().lower()
        for skill in jd_requirements.get("required_skills", [])
        if skill
    )

    matched_skills = list(resume_skills & jd_required_skills)
    missing_skills = list(jd_required_skills - resume_skills)

    if not jd_required_skills:
        match_score = 100
    else:
        match_score = int(len(matched_skills) / len(jd_required_skills) * 100)

    return matched_skills, missing_skills, match_score


def match_resume_to_jd(resume_structured: dict, jd_requirements: dict) -> MatchResult:
    matched_skills, missing_skills, match_score = compute_match_score(
        resume_structured,
        jd_requirements,
    )

    prompt = MATCH_SUMMARY_PROMPT_TEMPLATE.format(
        matched_skills=json.dumps(matched_skills, indent=2),
        missing_skills=json.dumps(missing_skills, indent=2),
        match_score=match_score,
    )

    response = llm.invoke(prompt)
    summary_text = response.content.strip()

    return MatchResult(
        match_score=match_score,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        summary=summary_text,
    )