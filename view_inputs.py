import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv

load_dotenv()
VECTORSTORE_DIR = "vectorstore/faiss_index"

def get_ingested_files():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not os.path.exists(VECTORSTORE_DIR):
        print("No FAISS index found. No files have been uploaded.")
        return

    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-2-preview",
        google_api_key=api_key
    )
    
    vectorstore = FAISS.load_local(
        VECTORSTORE_DIR, 
        embeddings, 
        allow_dangerous_deserialization=True
    )
    
    # Extract docstore and all documents
    docstore = vectorstore.docstore
    documents = docstore._dict.values()
    
    # Get unique sources
    sources = set()
    for doc in documents:
        # doc is a Document object which has metadata
        source = doc.metadata.get('source')
        if source:
            sources.add(source)
            
    print("\n--- HISTORICAL PROJECT INPUTS (FILES) ---")
    if not sources:
        print("Index exists but no readable sources found.")
    else:
        for idx, src in enumerate(sorted(list(sources))):
            filename = os.path.basename(src)
            print(f"{idx+1}. {filename} (Original Path: {src})")
    print("--------------------------------------------")

if __name__ == "__main__":
    get_ingested_files()
