from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)
from pathlib import Path
from tools import (roll_dic, open_youtube)

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model = "gemini-3.5-flash-lite",
    temperature = .03,
    max_tokens = 30
)

embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-2")

knowledge_folder = Path(__file__).parent.parent / "day07-rag" / "assistant-knowledge"
knowledge_text = []

for file_path in knowledge_folder.glob("*.txt"):
    text = file_path.read_text(encoding="utf-8")
    knowledge_text.append(text)

vector_store = Chroma.from_texts(
    texts=knowledge_text,
    embedding=embeddings,
    collection_name="code_practice_knowledge",
)

message = [
    {
        "role": "system",
        "content": "You are a helpful AI assistant. Answer politely using the provided context."
    }
]

while True:
    user_input = input("\nAsk Something: ")

    if user_input.lower() == "quit":
        print("Goodbye, Have a Great day!")
        break
    # if user_input.lower() == "random" or user_input.lower() == "random number":
    if "random" in user_input:
        random_number = roll_dic()
        print("Getting Random Number:", random_number)
        continue
    if "open the youtube" in user_input or "open youtube" in user_input:
        print(open_youtube())
        continue
    try:
        print("Getting your response hold on! one sec")
        relevant_documents = vector_store.similarity_search(user_input, k=2)
        context = "\n\n".join(
            document.page_content for document in relevant_documents
        )

        message.append({
            "role": "user",
            "content": f"Context:\n{context}\n\nQuestion: {user_input}"
        })
        response = llm.invoke(message)
        if isinstance(response.content, list):
            assistant_response = response.content[0]["text"]
        else:
            assistant_response = response.content
        print("\n Assistant: ", assistant_response)
        message.append({
            "role": "assistant",
            "content": assistant_response
        })
    except Exception as e:
        print(f"\n input error: {e}")