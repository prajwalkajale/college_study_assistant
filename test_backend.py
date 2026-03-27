import os
import shutil

# Make sure to run this script from the project root
from backend.ingestion import process_and_ingest_file
from backend.retriever import perform_search

def run_tests():
    test_file = "test_material.txt"
    try:
        print("--- Creating Test File ---")
        with open(test_file, "w") as f:
            f.write("Topic 1: Biology\nThe mitochondria is known as the powerhouse of the cell. It generates most of the chemical energy needed to power the cell's biochemical reactions.\n\n")
            f.write("Topic 2: Machine Learning\nRetrieval-Augmented Generation (RAG) is an AI framework that improves the quality of LLM responses by grounding the model on external sources of knowledge to supplement the LLM's internal representation of information.\n")
        
        print("--- Testing Document Ingestion ---")
        result = process_and_ingest_file(test_file)
        print(f"Result: {result}")
        
        print("\n--- Testing Vector Retrieval ---")
        query1 = "What is the powerhouse of the cell?"
        print(f"Query: '{query1}'")
        docs1 = perform_search(query1)
        for i, doc in enumerate(docs1):
            print(f"[{i+1}] {doc.page_content[:150].strip()}...")

        print("\n--- Testing Setup Complete ---")

    except Exception as e:
        print(f"Test Failed: {e}")
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)
        # Uncomment below if you want to clean up the index after testing
        # if os.path.exists("vectorstore"):
        #    shutil.rmtree("vectorstore")

if __name__ == "__main__":
    run_tests()
