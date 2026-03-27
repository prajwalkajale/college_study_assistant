# 📚 College Study Assistant (RAG Application)

An AI-powered application that helps students understand study materials (PDFs, PPTs, TXTs) and generate automatic quizzes. Built with Streamlit, LangChain, FAISS, and Google Gemini API.

## Features
- **Upload Materials**: Process PDF, PPTX, and TXT files.
- **RAG QA Chat**: Ask questions grounded in your study materials with citation support.
- **Quiz Generator**: Create 5-10 multiple choice and 2 short answer questions on specific topics with answers/explanations.
- **Conversational UI**: Easy-to-use Streamlit interface.

## Local Setup Instructions

1. **Clone/Navigate to local directory**:
   ```bash
   cd college_study_assistant
   ```

2. **Create a Python Virtual Environment**:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # On Windows
   # source .venv/bin/activate # On Unix/MacOS
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API Key**:
   - Go to [Google AI Studio](https://aistudio.google.com/) and create a free API Key.
   - You should have an `.env` file in the root directory. Open it and add:
   ```env
   GOOGLE_API_KEY="your-gemini-key-goes-here"
   ```

5. **Run the Application**:
   ```bash
   streamlit run app.py
   ```
   This will open the application in your default web browser (typically http://localhost:8501).

## Architecture Details
- **Frontend**: Streamlit
- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2` locally via HuggingFace
- **Vector Database**: FAISS (local `vectorstore/faiss_index` directory)
- **Framework**: LangChain
- **LLM Engine**: Google Gemini API (`gemini-1.5-flash`)
