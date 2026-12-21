# Calling Agent Document Reader

This project reads documents, divides their text into small sections, and converts
those sections into embeddings using Google Gemini. Embeddings are number lists that
represent the meaning of text. They can later be stored in a vector database and used
for retrieval.

## Supported files

Place documents inside the `documents` folder:

- PDF: `.pdf`
- Text: `.txt`
- Markdown: `.md`
- Word: `.docx`

Legacy `.doc` files are not supported directly. Convert them to `.docx` first.

## Step 1: Create a virtual environment

Windows:

```powershell
python -m venv myenv
.\myenv\Scripts\Activate.ps1
```

## Step 2: Install the packages

```powershell
pip install -r requirements.txt
```

The main packages are:

- `pypdf` reads PDF text.
- `python-docx` reads Word `.docx` text.
- `langchain-text-splitters` divides text into chunks.
- `langchain-google-genai` creates Google Gemini embeddings.
- `python-dotenv` reads the API key from a `.env` file.

## Step 3: Add the Google API key

Create a file named `.env` in this folder:

```text
GOOGLE_API_KEY=your_google_api_key_here
```

Do not commit the `.env` file or share the API key.

## Step 4: Run the program

```powershell
python main.py
```

The program performs these actions:

1. Finds every supported document in `documents`.
2. Reads the document text.
3. Removes extra whitespace.
4. Splits the text into chunks.
5. Sends each chunk to Google's embedding model.
6. Stores each chunk and embedding in persistent ChromaDB storage.
7. Prints the number of documents, chunks, vectors, and stored records.

## How document loading works

`DOCUMENT_LOADERS` is a dictionary that connects a file extension to a loader function:

- `.pdf` uses `load_pdf`
- `.txt` and `.md` use `load_text`
- `.docx` uses `load_docx`

`load_document(file_path)` checks the file extension and calls the matching loader.
`load_documents(directory)` checks every file in a folder and loads supported formats.

This structure makes it easy to add future formats. Add a new loader function,
register it in `DOCUMENT_LOADERS`, and add its extension to `SUPPORTED_EXTENSIONS`.

## How chunking works

`create_chunks` creates `DocumentChunk` objects.

Each chunk contains:

- `file_name`: the source document
- `chunk_number`: the position of the chunk in that document
- `text`: the text sent to the embedding model

The chunk settings are:

- `CHUNK_SIZE = 1000`: target size of each chunk
- `CHUNK_OVERLAP = 200`: text repeated between neighboring chunks

Overlap helps preserve context near chunk boundaries. For example, a sentence that
begins near the end of one chunk can continue in the next chunk.

## How embeddings work

`create_embeddings` creates the Google embedding model:

```python
GoogleGenerativeAIEmbeddings(model="gemini-embedding-2")
```

It then sends every chunk to `embed_documents`. The result is a list of vectors.
Each vector is a list of numbers that represents one chunk's meaning.

The embedding model and the later chat model may be different. The embedding model
converts document text into searchable vectors. `ChatGoogleGenerativeAI` is then used
separately for Gemini answers in a future retrieval step.

## How ChromaDB storage works

`store_embeddings_in_chroma` stores the text, vector, and metadata together.

Each saved record includes:

- The chunk text
- The Google embedding vector
- The source file name
- The chunk number

ChromaDB saves its data in the `chroma_db` folder. The data remains available after
the Python program closes.

Before storing a fresh set of documents, the program deletes the existing collection
and recreates it. This prevents old chunk data from remaining after documents change.

The collection name is `calling_agent_documents`. You can change
`CHROMA_COLLECTION` to use a different collection name.

## Adding another document format

1. Create a function that accepts a `Path` and returns a string.
2. Add the function to `DOCUMENT_LOADERS`.
3. Add the extension to `SUPPORTED_EXTENSIONS`.

Example structure:

```python
def load_new_format(file_path: Path) -> str:
    return "Extracted text"

DOCUMENT_LOADERS[".new"] = load_new_format
SUPPORTED_EXTENSIONS.add(".new")
```
