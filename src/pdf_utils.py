# src/pdf_utils.py
import os
from tempfile import NamedTemporaryFile
from typing import BinaryIO

from langchain_community.document_loaders import PyPDFLoader


def pdf_file_to_text(uploaded_file: BinaryIO) -> str:
    """
    Streamlit's uploaded_file is a file-like object.
    We save it to a temporary file and load with PyPDFLoader.
    """
    with NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    try:
        loader = PyPDFLoader(tmp_path)
        docs = loader.load()
        text = " ".join(doc.page_content for doc in docs)
    finally:
        # Clean up temp file
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    return text