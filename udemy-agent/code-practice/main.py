from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import (roll_dic, open_youtube)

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
        message.append({
            "role": "user",
            "content": user_input
        })
        response = llm.invoke(message)
        assistant_response = response.content[0]["text"]
        print("\n Assistant: ", assistant_response)
        message.append({
            "role": "Assistant",
            "content": assistant_response
        })
    except Exception as e:
        print(f"\n input error: {e}")