from reteriver import load_documents

documents = load_documents()    
for filename, content in documents.items():
    print(f"Filename: {filename}")
    print(f"Content:\n{content}\n")
    print("-" * 40)  # Separator between files