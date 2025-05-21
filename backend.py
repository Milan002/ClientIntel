import os
import shutil
import tempfile
from typing import List, Optional

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
# Replaced legacy RetrievalQA with LCEL primitives
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# Load environment variables
load_dotenv()

# Check for API Key
if not os.getenv("GOOGLE_API_KEY"):
    print("Warning: GOOGLE_API_KEY not found in environment variables.")

app = FastAPI(title="RAG Backend")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variable to hold the vector store
# In a production app, you might want to load this from disk on startup if it exists
VECTOR_DB_DIR = "chroma_db"
vector_store = None

def get_vector_store():
    global vector_store
    if vector_store is None:
        # Try to load existing DB if it exists on disk
        if os.path.exists(VECTOR_DB_DIR) and os.listdir(VECTOR_DB_DIR):
             try:
                 embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
                 vector_store = Chroma(persist_directory=VECTOR_DB_DIR, embedding_function=embeddings)
                 print("Loaded existing vector store.")
             except Exception as e:
                 print(f"Could not load existing vector store: {e}")
    return vector_store

class QuestionRequest(BaseModel):
    question: str

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    global vector_store
    
    try:
        # Save uploaded file to a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            shutil.copyfileobj(file.file, tmp_file)
            tmp_path = tmp_file.name

        # Load PDF
        loader = PyPDFLoader(tmp_path)
        documents = loader.load()

        # Split text
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        texts = text_splitter.split_documents(documents)

        # Create Embeddings and Store in Chroma
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        
        if vector_store is None:
            # Initialize if not already done
            vector_store = Chroma.from_documents(
                documents=texts, 
                embedding=embeddings,
                persist_directory=VECTOR_DB_DIR
            )
        else:
            # Add to existing
            vector_store.add_documents(texts)
            
        # Clean up temp file
        os.remove(tmp_path)
        
        return {"status": "success", "filename": file.filename, "chunks_processed": len(texts)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    global vector_store
    
    # Ensure vector store is loaded
    vs = get_vector_store()
    
    if vs is None:
        raise HTTPException(status_code=400, detail="No documents uploaded yet. Please upload a PDF first.")

    try:
        # Setup LLM
        llm = ChatGoogleGenerativeAI(model="gemini-pro", temperature=0.2)
        
        retriever = vs.as_retriever(search_kwargs={"k": 5})
        
        # Define prompt template
        template = """Answer the question based only on the following context:
{context}

Question: {question}
"""
        prompt = PromptTemplate.from_template(template)
        
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)

        # Build LCEL Chain (Retriever -> Format -> Prompt -> LLM -> Parser)
        rag_chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | llm
            | StrOutputParser()
        )
        
        # Invoke chain
        result = rag_chain.invoke(request.question)
        
        return {"answer": result}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
