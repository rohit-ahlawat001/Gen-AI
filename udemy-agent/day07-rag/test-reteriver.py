from reteriver import (load_documents, reteriever_question)

documents = load_documents()    
# for filename, content in documents.items():
#     print(f"Filename: {filename}")
#     print(f"Content:\n{content}\n")
#     print("-" * 40)  # Separator between files

while True:
    user_input = input("Enter your question: ")
    if user_input.lower() == 'exit':
        break
    filename, content = reteriever_question(user_input).split(": ", 1)
    print(f"Found in {filename}: {content}")
# filename, content = reteriever_question(input("Enter your question: ")).split(": ", 1)
# print(f"Found in {filename}: {content})



# question = "What is the capital of France?"
# answer = reteriever_question(question)
# print(f"Question: {question}")
# print(f"Answer: {answer}")