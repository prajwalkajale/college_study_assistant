import os
from dotenv import load_dotenv

load_dotenv()

from langchain_google_genai import GoogleGenerativeAIEmbeddings

api_key = os.getenv("GOOGLE_API_KEY")

try:
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-2-preview", google_api_key=api_key)
    result = embeddings.embed_query("What is AI?")
    print("Gemini Embeddings OK! Length:", len(result))
except Exception as e:
    print("Error with Gemini Embeddings:", e)
