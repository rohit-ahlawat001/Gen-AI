from pathlib import Path
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from docx import Document
from pypdf import PdfReader


PDF_PATH = Path(__file__).resolve().parent / "documents" / "rag-pipeline.pdf"
DOCUMENT_DIRECTORY = PDF_PATH.parent
SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".docx"}
CHUNK_SIZE = 800
CHUNK_OVERLAP = 200
EMBEDDING_MODEL = "gemini-embedding-2"
CHROMA_DIRECTORY = Path(__file__).resolve().parent / "chroma_db"
CHROMA_COLLECTION = "calling_agent_documents"


@dataclass
class DocumentChunk:
    """A small piece of document text together with useful information."""

    file_name: str
    chunk_number: int
    text: str


def load_pdf(file_path: Path) -> str:
    """Load a PDF and return all extracted text."""
    if not file_path.is_file():
        raise FileNotFoundError(f"The PDF file does not exist: {file_path}")

    reader = PdfReader(file_path)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def load_text(file_path: Path) -> str:
    """Load text from a plain-text file."""
    if not file_path.is_file():
        raise FileNotFoundError(f"The text file does not exist: {file_path}")

    return file_path.read_text(encoding="utf-8")


def load_docx(file_path: Path) -> str:
    """Load text from a Word .docx document."""
    if not file_path.is_file():
        raise FileNotFoundError(f"The Word document does not exist: {file_path}")

    document = Document(file_path)
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    return "\n".join(paragraphs)


DOCUMENT_LOADERS = {
    ".pdf": load_pdf,
    ".txt": load_text,
    ".md": load_text,
    ".docx": load_docx,
}


def load_document(file_path: Path) -> str:
    """Load a supported document using a format-specific loader."""
    file_path = file_path.resolve()
    loader = DOCUMENT_LOADERS.get(file_path.suffix.lower())

    if loader is None:
        supported = ", ".join(sorted(DOCUMENT_LOADERS))
        raise ValueError(
            f"Unsupported document format '{file_path.suffix}'. "
            f"Supported formats: {supported}"
        )

    return loader(file_path)


def load_documents(directory: Path) -> dict[str, str]:
    """Load all supported documents in a directory."""
    if not directory.is_dir():
        raise NotADirectoryError(f"The document directory does not exist: {directory}")

    return {
        file_path.name: load_document(file_path)
        for file_path in sorted(directory.iterdir())
        if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
    }


def create_chunks(
    loaded_documents: dict[str, str],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[DocumentChunk]:
    """Split every document into smaller overlapping pieces."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    chunks = []
    for file_name, document_text in loaded_documents.items():
        clean_text = " ".join(document_text.split())
        if not clean_text:
            continue

        piece_texts = text_splitter.split_text(clean_text)
        for chunk_number, piece_text in enumerate(piece_texts, start=1):
            chunks.append(
                DocumentChunk(
                    file_name=file_name,
                    chunk_number=chunk_number,
                    text=piece_text,
                )
            )

    return chunks


def create_embeddings(chunks: list[DocumentChunk]) -> tuple[GoogleGenerativeAIEmbeddings, list[list[float]]]:
    """Convert chunk text into number lists using Google's embedding model."""
    if not chunks:
        raise ValueError("There are no document chunks to embed.")

    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
    chunk_texts = [chunk.text for chunk in chunks]
    vectors = embeddings.embed_documents(chunk_texts)
    return embeddings, vectors


def store_embeddings_in_chroma(
    chunks: list[DocumentChunk],
    embedding_model: GoogleGenerativeAIEmbeddings,
    vectors: list[list[float]],
) -> Chroma:
    """Store chunk text and Google embeddings in a persistent Chroma database."""
    if len(chunks) != len(vectors):
        raise ValueError("Each chunk must have one matching embedding.")

    text_and_vector_pairs = [
        (chunk.text, vector)
        for chunk, vector in zip(chunks, vectors)
    ]
    metadata = [
        {
            "file_name": chunk.file_name,
            "chunk_number": chunk.chunk_number,
        }
        for chunk in chunks
    ]

    vector_database = Chroma(
        collection_name=CHROMA_COLLECTION,
        embedding_function=embedding_model,
        persist_directory=str(CHROMA_DIRECTORY),
    )
    vector_database.delete_collection()

    vector_database = Chroma.from_embeddings(
        text_embeddings=text_and_vector_pairs,
        embedding=embedding_model,
        metadatas=metadata,
        collection_name=CHROMA_COLLECTION,
        persist_directory=str(CHROMA_DIRECTORY),
    )
    return vector_database


if __name__ == "__main__":
    loaded_documents = load_documents(DOCUMENT_DIRECTORY)
    chunks = create_chunks(loaded_documents)

    print(f"Loaded {len(loaded_documents)} document(s).")
    print(f"Created {len(chunks)} chunk(s).")

    for chunk in chunks:
        preview = chunk.text[:120].replace("\n", " ")
        print(f"{chunk.file_name} - chunk {chunk.chunk_number}: {preview}")

    load_dotenv()
    embeddings, vectors = create_embeddings(chunks)
    print(
        f"Created {len(vectors)} embedding(s) with "
        f"{len(vectors[0])} numbers in each embedding."
    )

    vector_database = store_embeddings_in_chroma(chunks, embeddings, vectors)
    stored_ids = vector_database.get()["ids"]
    print(
        f"Stored {len(stored_ids)} chunks in "
        f"ChromaDB at {CHROMA_DIRECTORY}"
    )