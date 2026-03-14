# src/pipeline/interview.py
import json

from langchain_core.output_parsers import PydanticOutputParser

from src.config import llm
from src.schemas import MatchResult, EvaluationResult
from src.prompts import (
    INTERVIEW_QUESTIONS_PROMPT_TEMPLATE,
    EVALUATION_PROMPT_TEMPLATE,
)


_evaluation_parser = PydanticOutputParser(pydantic_object=EvaluationResult)


def generate_interview_questions(
    ats_score: int,
    match_result: MatchResult,
    skill_gap_analysis: dict,
    num_questions: int = 3,
) -> list[str]:
    prompt = INTERVIEW_QUESTIONS_PROMPT_TEMPLATE.format(
        ats_score=ats_score,
        matched_skills=json.dumps(match_result.matched_skills, indent=2),
        missing_skills=json.dumps(match_result.missing_skills, indent=2),
        skill_gap_analysis=json.dumps(skill_gap_analysis, indent=2),
    )

    response = llm.invoke(prompt)
    lines = [line.strip() for line in response.content.split("\n") if line.strip()]

    # Keep only first `num_questions` lines
    return lines[:num_questions]


def evaluate_single_answer(question: str, answer: str) -> EvaluationResult:
    prompt = EVALUATION_PROMPT_TEMPLATE.format(
        question=question,
        answer=answer,
        format_instructions=_evaluation_parser.get_format_instructions()
    )

    response = llm.invoke(prompt)
    structured = _evaluation_parser.parse(response.content)
    return structured