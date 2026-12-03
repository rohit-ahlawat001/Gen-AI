from pathlib import Path
from dotenv import load_dotenv

def load_documents():
    documents = {}
    folder = Path("assistant-knowledge")
    for file_path in folder.glob("*.txt"):
        documents[file_path.name] = file_path.read_text(encoding="utf-8")
    return documents