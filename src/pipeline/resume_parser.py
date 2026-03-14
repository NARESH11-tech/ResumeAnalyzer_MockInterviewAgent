# src/pipeline/resume_parser.py
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate

from src.config import llm
from src.schemas import ResumeSchema
from src.prompts import RESUME_PROMPT_TEMPLATE


# Parser + prompt created once at import
_resume_parser = PydanticOutputParser(pydantic_object=ResumeSchema)
_resume_format_instructions = _resume_parser.get_format_instructions()

_resume_prompt = PromptTemplate(
    template=RESUME_PROMPT_TEMPLATE,
    input_variables=["resume_text"],
    partial_variables={
        "format_instructions": _resume_format_instructions
    },
)


def parse_resume_text(resume_text: str) -> dict:
    """
    Runs the LLM resume parser and returns a dict
    compatible with ResumeSchema.
    """
    chain = _resume_prompt | llm | _resume_parser
    structured_resume = chain.invoke({"resume_text": resume_text})
    return structured_resume.model_dump()