import os
from backend.ingestion import process_and_ingest_file
from backend.retriever import perform_search
from backend.generator import generate_answer
from dotenv import load_dotenv

# Make sure env vars are loaded
load_dotenv()

def test_rag():
    print("\n--- TESTING RAG PIPELINE ---")
    
    # 1. Create a dummy text file to test
    dummy_file = "test_document.txt"
    with open(dummy_file, "w", encoding="utf-8") as f:
        f.write("DeepMind's antigravity project is a secret AI assistant designed to help college students study faster and better.")
    
    print("\n[1/3] Ingesting Document into FAISS...")
    try:
        # Ingest
        result_msg = process_and_ingest_file(dummy_file)
        print("[OK] Ingestion Success:", result_msg)
    except Exception as e:
        print("[FAIL] Ingestion Failed:", str(e))
        return
        
    print("\n[2/3] Retrieving Context...")
    query = "What is the antigravity project meant for?"
    print(f"Query: '{query}'")
    try:
        docs = perform_search(query)
        print(f"[OK] Retrieval Success: Retrieved {len(docs)} chunks.")
        for i, doc in enumerate(docs):
             print(f"   - Match [{i+1}]: {doc.page_content}")
    except Exception as e:
        print("[FAIL] Retrieval Failed:", str(e))
        return

    print("\n[3/3] Generating Answer with Groq (LLM)...")
    try:
        answer_data = generate_answer(query, docs)
        print("[OK] Generation Success!")
        print("\n--- AI RESPONSE ---")
        print(answer_data["answer"])
        print("----------------------\n")
    except Exception as e:
         print("[FAIL] Generation Failed:", str(e))
         return
         
    # Clean up test document
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
    print("[OK] RAG Pipeline is completely operational!")

if __name__ == "__main__":
    test_rag()
