import os
import pptx
from langchain_core.documents import Document
from langchain_community.document_loaders import PyMuPDFLoader, TextLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv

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

def load_pptx(file_path):
    """Custom simple loader for PPTX files using python-pptx."""
    prs = pptx.Presentation(file_path)
    text_content = []
    for slide_number, slide in enumerate(prs.slides, start=1):
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text_content.append(shape.text)
    
    full_text = "\n".join(text_content)
    return [Document(page_content=full_text, metadata={"source": file_path})]

def load_document(file_path: str):
    """Loads a document and returns a list of LangChain Documents."""
    ext = os.path.splitext(file_path)[-1].lower()
    
    if ext == ".pdf":
        loader = PyMuPDFLoader(file_path)
        return loader.load()
    elif ext == ".txt":
        loader = TextLoader(file_path, encoding='utf-8')
        return loader.load()
    elif ext == ".pptx":
        return load_pptx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

def process_and_ingest_file(file_path: str) -> str:
    """End-to-end ingestion: load, chunk, embed, and save/update vectorstore."""
    # 1. Load content
    docs = load_document(file_path)
    if not docs:
        raise Exception("No text could be extracted from the document.")

    # 2. Split into manageable chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", " ", ""]
    )
    chunks = text_splitter.split_documents(docs)

    # 3. Create or update FAISS Index using local embeddings
    embeddings = get_embeddings()
    
    if os.path.exists(VECTORSTORE_DIR):
        print(f"Loading existing FAISS index from {VECTORSTORE_DIR}...")
        vectorstore = FAISS.load_local(
            VECTORSTORE_DIR, 
            embeddings, 
            allow_dangerous_deserialization=True
        )
        vectorstore.add_documents(chunks)
        vectorstore.save_local(VECTORSTORE_DIR)
        return f"Appended {len(chunks)} chunks to existing FAISS index."
    else:
        print("Creating new FAISS index...")
        vectorstore = FAISS.from_documents(chunks, embeddings)
        vectorstore.save_local(VECTORSTORE_DIR)
        return f"Created new FAISS index with {len(chunks)} chunks."
