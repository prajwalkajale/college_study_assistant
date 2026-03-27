# College Study Assistant: Detailed Documentation

## 1. Project Overview

The **College Study Assistant** is an advanced Retrieval-Augmented Generation (RAG) web application specifically designed to help students study efficiently. Users can upload their personal study materials (PDFs, PowerPoint presentations, and text files). Once uploaded, the AI processes these files and allows the user to:
1. **Chat with their documents**: Ask specific questions and get answers grounded *only* in the uploaded text.
2. **Generate Quizzes**: Automatically create customized multiple-choice and short-answer quizzes based on specific chapters or topics within the materials.

The application strictly enforces source-grounding. If the information is not in the uploaded documents, the AI will refuse to make up an answer, effectively eliminating hallucinations.

---

## 2. Technologies Stack

* **Frontend & Routing**: [Streamlit](https://streamlit.io/) (A rapid web-app framework for Python) to render the web interface and handle reactive states.
* **Orchestration**: [LangChain](https://www.langchain.com/) (Framework for connecting LLMs to external data sources).
* **Vector Database**: [FAISS](https://github.com/facebookresearch/faiss) (Facebook AI Similarity Search) - used locally for ultra-fast, in-memory vector retrieval of document chunks without needing an external cloud database.
* **Embeddings Model**: **Google Gemini API** (`models/gemini-embedding-2-preview`). Chosen for its massive context window and accurate mathematical representations of textual semantic meaning.
* **Large Language Model (LLM)**: **Groq API** running Meta's `llama-3.3-70b-versatile`. Chosen because Groq utilizes specialized LPUs (Language Processing Units) that generate text incredibly fast compared to traditional GPU-based models, providing near-instant study assistance.
* **Document Parsing Package**: 
  * `PyMuPDF` (for high-fidelity PDF text extraction).
  * `python-pptx` (for extracting text directly from PowerPoint slides).

---

## 3. Architecture & File Structure

The project is modular, separating the web interface from the backend AI processing logic.

```text
college_study_assistant/
├── .env                  # Stores secure API keys (GOOGLE_API_KEY, GROQ_API_KEY)
├── .venv/                # Isolated Python virtual environment dependencies
├── app.py                # Main Streamlit frontend interface
├── vectorstore/
│   └── faiss_index/      # The local FAISS database (index.faiss, index.pkl)
└── backend/
    ├── __init__.py
    ├── ingestion.py      # Logic for parsing and saving documents
    ├── retriever.py      # Logic for searching the FAISS database
    └── generator.py      # Logic for communicating with the Groq LLM
```

---

## 4. End-to-End Workflow & Logic Implemented

### Phase 1: Uploading & Ingestion (`app.py` → `backend/ingestion.py`)
1. **File Upload**: The user uploads files via Streamlit's `st.file_uploader` in the sidebar.
2. **Temporary Storage**: Streamlit places these files into temporary OS storage (`tempfile.NamedTemporaryFile`) so the backend can access the file paths securely.
3. **Data Parsing**: `ingestion.py` determines the file extension. 
   - If PDF, `PyMuPDFLoader` reads it.
   - If PPTX, a custom `python-pptx` loop extracts text block-by-block from every slide's shapes.
4. **Chunking**: The extracted raw text is passed into a `RecursiveCharacterTextSplitter`. 
   - *Logic*: The text is split into manageable chunks of **1000 characters**, with an overlap of **200 characters**. The overlap ensures that sentences or concepts cut off at the edge of a chunk are preserved in the next one, preventing context loss.
5. **Embedding**: The text chunks are sent to the **Google Gemini Embedding API**. The API converts human text into arrays of floating-point numbers (high-dimensional vectors).
6. **Vector Storage**: These vectors, alongside their original text and metadata (source file name), are saved locally into a **FAISS** index (`vectorstore/faiss_index`). The temporary source files are securely deleted after FAISS ingestion is complete.

### Phase 2: Retrieval (`backend/retriever.py`)
1. **User Query**: The user asks a question in the Streamlit chat tab (e.g., *"What is Neural Networks?"*).
2. **Query Embedding**: The retriever intercepts the query and sends *just the question string* to the Gemini Embedding API to turn it into a mathematical vector.
3. **Similarity Search**: FAISS calculates the Cosine Similarity between the "question vector" and billions of "document chunk vectors" in milliseconds to find mathematical closeness.
4. **Top-K Extraction**: FAISS returns the **top 5 most semantically relevant text chunks** that match the user's question, completely ignoring irrelevant parts of the textbook.

### Phase 3: Answer Generation (`backend/generator.py`)
1. **Prompt Construction**: The `generator.py` script takes the Top 5 retrieved chunks and injects them into a strict `PromptTemplate`.
   - *Logic*: The prompt explicitly commands the LLM: *"Answer the following question based ONLY on the provided context. If the context does not contain the answer, say 'I cannot answer this based on the provided documents'."*
2. **LLM Inference**: The compiled prompt is sent to the **Groq API** (`llama-3.3-70b-versatile`). Groq processes the context constraints and writes a conversational, intelligent, student-friendly answer based *only* on the text given to it.
3. **Source Citation**: The backend packages the Groq text answer alongside the exact metadata (source file names) of the chunk texts that FAISS retrieved, returning it to the frontend.

### Phase 4: Frontend Display (`app.py`)
1. **Session State**: Streamlit appends the user's question and the AI's response to `st.session_state.messages`. This allows the UI to render a continuous chat history upon every page interaction.
2. **Expanders**: An interactive "View Sources" drop-down is rendered under the AI's answer, allowing the student to see the exact paragraph from their document that the AI analyzed to build its answer.

### Phase 5: Quiz Generation (Optional Tab)
If the user navigates to the "Quiz Generator" tab:
1. They enter a topic and a difficulty (Easy, Medium, Hard).
2. The exact same retrieval process (Phase 2) occurs for the semantic topic name they typed.
3. The retrieved text is injected into a specialized Quiz Prompt Template in `generator.py`. This prompt enforces absolute formatting: demanding exactly 5-10 Multiple Choice Questions, 2 Short Answer questions, and a generated Answer Key with simple explanations.
4. Groq processes this massive prompt instruction rapidly (using LPU acceleration) and streams the quiz back directly into the Streamlit UI.

---

## 5. Security and Privacy
* **Local Parsing**: Documents are parsed locally. 
* **Local Indexing**: The vector database (`FAISS`) lives exclusively on the user's local hard drive. No personal documents are uploaded to central unified third-party vector databases (like Pinecone).
* **Ephemeral Memory**: Personal chat messages are stored exclusively in temporary RAM via `st.session_state`. They are wiped the second the web browser is closed or refreshed, ensuring study sessions leave behind no persistent local logs unless explicitly intended by the user.
