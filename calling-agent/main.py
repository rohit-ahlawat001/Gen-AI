from pathlib import Path
from pypdf import PdfReader


def read_pdf(file_path: Path) -> str:
    """
    Reads a PDF file and returns its text content.

    Args:
        file_path (Path): The path to the PDF file.

    Returns:
        str: The text content of the PDF file.
    """
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
        print(f"Extracted text from page {reader.pages.index(page) + 1}: {text}")
    return text