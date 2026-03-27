import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()

VECTORSTORE_DIR = "vectorstore/faiss_index"

def get_embeddings():
    """Returns local HuggingFace embeddings (no API key required)."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("Google API key missing for embeddings")
    return GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-2-preview",
        google_api_key=api_key
    )

def get_retriever():
    """Returns a retriever instance pointing to the local FAISS index. Returns None if index doesn't exist."""
    if not os.path.exists(VECTORSTORE_DIR):
        return None
    
    # Use the same local embedding model used during ingestion
    embeddings = get_embeddings()
    
    vectorstore = FAISS.load_local(
        VECTORSTORE_DIR, 
        embeddings, 
        allow_dangerous_deserialization=True
    )
    
    # Fetch top 5 most relevant document chunks
    return vectorstore.as_retriever(search_kwargs={"k": 5})

def perform_search(query: str):
    """Helper function to directly get retrieved documents given a string."""
    retriever = get_retriever()
    if not retriever:
        raise Exception("No documents have been uploaded or processed yet. Please upload study materials first.")
    
    return retriever.invoke(query)
