from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model = "gemini-3.5-flash-lite",
    temprature = .03,
    max_tokens = 30
)

# print("llm working", llm)

message = [
    {
        "role": "system",
        "content": "you are the helpful AI assistant that provide assistant to User in polite way"
    }
]

while True:
    user_input = input("\nAsk Something: ").strip().lower()

    if user_input.lower() == "quit":
        print("Goodbye, Have a Great day!")
        break
    try:
        print("Getting your response hold on! one sec")
        message.append({
            "role": "user",
            "content": user_input
        })
    except Exception as e:
        print(f"\n input error: {e}")