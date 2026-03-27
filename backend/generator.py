import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load environment variables (.env file)
load_dotenv()

def get_llm():
    """Initializes the Groq LLM. Make sure GROQ_API_KEY is in your environment."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set. Please add it to your .env file.")
    
    # llama-3.3-70b-versatile: fast, free, and powerful on Groq
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        api_key=api_key
    )

def generate_answer(query: str, retrieved_docs: list) -> dict:
    """Answers a user question based strictly on the retrieved context."""
    llm = get_llm()
    
    # Combine the context text
    context_text = "\n\n".join([f"Source [{i+1}] ({doc.metadata.get('source', 'Unknown')}):\n{doc.page_content}" 
                                for i, doc in enumerate(retrieved_docs)])
    
    prompt_template = """
    You are a College Study Assistant. Your job is to help a student understand their study materials.
    Answer the following question based ONLY on the provided context. If the context does not contain the answer, 
    say "I cannot answer this based on the provided documents."
    Make your answer clear, easy to understand, and student-friendly.
    
    Context:
    {context}
    
    Question: {question}
    
    Helpful Answer (include references to the sources when appropriate):
    """
    
    prompt = PromptTemplate(template=prompt_template, input_variables=["context", "question"])
    chain = prompt | llm | StrOutputParser()
    
    answer = chain.invoke({"context": context_text, "question": query})
    
    return {
        "answer": answer,
        "sources": [{"content": doc.page_content, "source": doc.metadata.get('source')} for doc in retrieved_docs]
    }

def generate_quiz(topic: str, retrieved_docs: list, difficulty: str = "Medium") -> str:
    """Generates a study quiz based on the context."""
    llm = get_llm()
    
    context_text = "\n\n".join([doc.page_content for doc in retrieved_docs])
    
    prompt_template = """
    You are an expert College Professor generating a study quiz for your students.
    Based ONLY on the provided context, generate a study quiz on the topic: '{topic}'.
    The requested difficulty level is: {difficulty}.
    
    The quiz MUST contain exactly:
    - 5 to 10 Multiple Choice Questions (MCQs) with 4 options each (A, B, C, D)
    - 2 Short Answer Questions
    
    After presenting all questions, provide the Correct Answers and brief, simple Explanations for each answer.
    
    Context:
    {context}
    
    # Output Format:
    ## Quiz
    [Questions...]
    
    ## Answer Key & Explanations
    [Answers...]
    """
    
    prompt = PromptTemplate(template=prompt_template, input_variables=["topic", "difficulty", "context"])
    chain = prompt | llm | StrOutputParser()
    
    quiz_output = chain.invoke({"topic": topic, "difficulty": difficulty, "context": context_text})
    return quiz_output
