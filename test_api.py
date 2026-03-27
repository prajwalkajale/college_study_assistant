from dotenv import load_dotenv
import os

load_dotenv()

from langchain_groq import ChatGroq

api_key = os.getenv("GROQ_API_KEY")
print(f"Using Groq key: {api_key[:15]}...")

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3, api_key=api_key)
response = llm.invoke("Explain how AI works in a few words")
print("Response:", response.content)
