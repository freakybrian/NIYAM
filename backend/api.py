
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from pdf_reader import load_knowledge_base
from semantic_search import load_or_build_index, search_knowledge
from answer_engine import generate_answer

documents = None
index = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global documents, index

    print("Loading NIYAM knowledge base...")
    documents = load_knowledge_base()
    index = load_or_build_index(documents)
    print("NIYAM API is ready!")

    yield


app = FastAPI(
    title="NIYAM Banking Knowledge Assistant",
    description="API for NIYAM employee knowledge assistant",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "application": "NIYAM",
        "status": "running",
        "message": "NIYAM Banking Knowledge Assistant API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "knowledge_base_loaded": documents is not None,
        "indexed": index is not None
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        search_results = search_knowledge(
            question,
            index
        )

        answer = generate_answer(
            question,
            search_results
        )

        return {
            "application": "NIYAM",
            "question": question,
            "answer": answer,
            "status": "success"
        }

    except Exception as error:
        print(f"NIYAM API error: {error}")
        raise HTTPException(
            status_code=500,
            detail="NIYAM could not process the question. Please try again."
        )
