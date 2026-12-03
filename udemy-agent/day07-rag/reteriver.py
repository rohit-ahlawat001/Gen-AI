from pathlib import Path
from dotenv import load_dotenv

def load_documents():
    documents = {}
    folder = Path("assistant-knowledge")
    for file_path in folder.glob("*.txt"):
        documents[file_path.name] = file_path.read_text(encoding="utf-8")
    return documents

def reteriever_question(question):
    documents = load_documents()
    question = question.lower()
    for filename, content in documents.items():
        if question in content.lower():
            return f"Found in {filename}: {content}"
    return f"Question not found in any documents."