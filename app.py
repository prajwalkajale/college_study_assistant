import streamlit as st
import os
import tempfile
from backend.ingestion import process_and_ingest_file
from backend.retriever import perform_search
from backend.generator import generate_answer, generate_quiz
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="College Study Assistant", page_icon="📚", layout="wide")

st.title("📚 College Study Assistant")
st.markdown("Your AI-powered tutor to understand study materials and generate quizzes! 🎓")

# Sidebar for Setup and File Uploads
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Check for API Keys
    google_key = os.environ.get("GOOGLE_API_KEY")
    groq_key = os.environ.get("GROQ_API_KEY")
    
    if groq_key and google_key:
        st.success("✅ Groq (LLM) & Gemini (Embeddings) APIs found!")
    else:
        st.error("Missing API Keys!")
        st.markdown("Ensure both **GOOGLE_API_KEY** and **GROQ_API_KEY** are in your `.env`")
    
    st.divider()
    
    st.header("Upload Study Materials")
    uploaded_files = st.file_uploader(
        "Upload your PDFs, PPTs, or Texts", 
        type=["pdf", "pptx", "txt"],
        accept_multiple_files=True
    )
    
    if st.button("Process Documents") and uploaded_files:
        with st.spinner("Analyzing and indexing documents..."):
            for file in uploaded_files:
                # Save uploaded file temporarily to pass to the loaders
                ext = os.path.splitext(file.name)[-1]
                with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_file:
                    temp_file.write(file.read())
                    temp_filepath = temp_file.name
                
                try:
                    result_msg = process_and_ingest_file(temp_filepath)
                    st.success(f"{file.name}: {result_msg}")
                except Exception as e:
                    st.error(f"Error processing {file.name}: {str(e)}")
                finally:
                    # Cleanup temp file
                    os.unlink(temp_filepath)
        
        st.success("All documents processed! ✅")

# Layout Tabs
tab1, tab2 = st.tabs(["💬 Study Chat (Q&A)", "📝 Quiz Generator"])

# Session State for Conversation Memory (optional bonus feature)
if "messages" not in st.session_state:
    st.session_state.messages = []

with tab1:
    st.header("Ask Questions about your materials")
    st.markdown("Example: _'Explain Topic 3 in simple terms'_ or _'Summarize Chapter 2'_")
    
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sources" in msg:
                 with st.expander("View Sources"):
                     for i, src in enumerate(msg["sources"]):
                         st.markdown(f"**Source {i+1}**: {src['source']}")
                         st.markdown(f"> {src['content'][:200]}...")
            
    if query := st.chat_input("Ask a question based on your uploaded documents..."):
        # User message
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)
            
        with st.chat_message("assistant"):
            with st.spinner("Searching materials and thinking..."):
                try:
                    # 1. Retrieve Context
                    retrieved_docs = perform_search(query)
                    
                    if not retrieved_docs:
                         st.warning("No relevant information found in the documents or index missing.")
                         answer = "Please upload some documents first!"
                         sources = []
                    else:
                        # 2. Generate Answer
                        result = generate_answer(query, retrieved_docs)
                        answer = result["answer"]
                        sources = result["sources"]
                    
                    st.markdown(answer)
                    if sources:
                        with st.expander("View Sources"):
                             for i, src in enumerate(sources):
                                 st.markdown(f"**Source {i+1}**: {src['source']}")
                                 st.markdown(f"> {src['content'][:200]}...")
                    
                    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
                
                except Exception as e:
                     st.error(f"An error occurred: {str(e)}")


with tab2:
    st.header("Generate a Study Quiz")
    st.markdown("Test your knowledge on a specific topic based on the uploaded documents.")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        topic_input = st.text_input("Topic or Chapter Name:", placeholder="e.g. Neural Networks, Chapter 4, Economics...")
    with col2:
         difficulty = st.selectbox("Difficulty:", ["Easy", "Medium", "Hard"])
         
    if st.button("Generate Quiz!", type="primary"):
        if not topic_input:
             st.warning("Please enter a topic.")
        else:
             with st.spinner(f"Creating a {difficulty} quiz on '{topic_input}'..."):
                 try:
                     # 1. Retrieve Context
                     retrieved_docs = perform_search(topic_input)
                     
                     if not retrieved_docs:
                         st.warning("No context found for that topic. Please ensure the documents cover this.")
                     else:
                         # 2. Generate Quiz
                         quiz_result = generate_quiz(topic_input, retrieved_docs, difficulty)
                         st.markdown(quiz_result)
                 except Exception as e:
                     st.error(f"An error occurred: {str(e)}")
