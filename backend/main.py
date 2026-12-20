import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.ingest import ingest_pdf
from backend.retrieve import ask_question

app = FastAPI(title="AI Document Q&A (RAG) API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "backend/temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def health_check():
    """ki server is running for checking."""
    return {"status": "ok", "message": "RAG API is running!"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """Received PDF, indexed in ChromaDB ,  deleting temp file ."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    try:
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        
        chunks_count = ingest_pdf(file_path)

        return {
            "message": f"'{file.filename}' successfully processed!",
            "chunks_indexed": chunks_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
       
        if os.path.exists(file_path):
            os.remove(file_path)


@app.post("/ask")
async def ask(request: QuestionRequest):
    """Takes users question and returns gemini cited answers."""
    query = request.question.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Question can't be empty.")

    try:
    
        result = ask_question(query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))