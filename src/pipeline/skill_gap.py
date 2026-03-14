# src/pipeline/skill_gap.py
import json

from langchain_core.output_parsers import PydanticOutputParser

from src.config import llm
from src.schemas import SkillGapResult
from src.prompts import SKILL_GAP_PROMPT_TEMPLATE


_skillgap_parser = PydanticOutputParser(pydantic_object=SkillGapResult)


def analyze_skill_gaps(match_result: dict, jd_requirements: dict) -> dict:
    """
    Returns SkillGapResult as a dict.
    """
    match_result_json = json.dumps(match_result, indent=2)
    jd_requirements_json = json.dumps(jd_requirements, indent=2)

    prompt = SKILL_GAP_PROMPT_TEMPLATE.format(
        match_result=match_result_json,
        jd_requirements=jd_requirements_json,
        format_instructions=_skillgap_parser.get_format_instructions()
    )

    response = llm.invoke(prompt)

    try:
        structured_output = _skillgap_parser.parse(response.content)
    except Exception as e:
        print("Skill Gap Parsing Error:", e)
        print("RAW LLM OUTPUT:", response.content)
        raise e

    return structured_output.model_dump()