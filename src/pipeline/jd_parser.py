# src/pipeline/jd_parser.py
import json

from langchain_core.output_parsers import PydanticOutputParser

from langchain_community.vectorstores import FAISS

from src.config import llm, embeddings, text_splitter
from src.schemas import JDRequirements
from src.prompts import JD_REQUIREMENTS_PROMPT_TEMPLATE


_jd_parser = PydanticOutputParser(pydantic_object=JDRequirements)


def parse_jd_text(jd_text: str) -> dict:
    """
    Extracts structured JD requirements.
    Uses a simple RAG over the JD text (as in your notebook).
    """

    # Split JD into chunks
    chunks = text_splitter.split_text(jd_text)

    # Vector store + retriever
    vectorstore = FAISS.from_texts(chunks, embeddings)
    retriever = vectorstore.as_retriever()

    # Retrieve most relevant chunks
    docs = retriever.invoke("Extract core technical requirements of this job")
    combined_text = " ".join(doc.page_content for doc in docs)

    prompt = JD_REQUIREMENTS_PROMPT_TEMPLATE.format(
        jd_text=combined_text,
        format_instructions=_jd_parser.get_format_instructions()
    )

    response = llm.invoke(prompt)
    try:
        structured_output = _jd_parser.parse(response.content)
    except Exception as e:
        print("JD Parsing Error:", e)
        print("RAW LLM OUTPUT:", response.content)
        raise e

    return structured_output.model_dump()