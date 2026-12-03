from dot_env import load_dotenv
from langchain.chat_models import ChatGoogleGenerativeAI


load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-3.7-flash", temperature=0.2, max_output_tokens=100)
