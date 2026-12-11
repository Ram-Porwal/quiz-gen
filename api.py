# quiz-gen/api.py
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os

from core import generate_quiz

app = FastAPI(title="Auto-Quiz Generator")

# Serve demo.html at root
app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/")
def root():
    return FileResponse("demo.html")

class QuizRequest(BaseModel):
    content: str
    n_questions: int = 5
    topic: str = "Course Module"

class QuizResponse(BaseModel):
    quiz: dict  # Quiz model dumped to dict
    model_used: str

@app.post("/api/generate", response_model=QuizResponse)
def generate(req: QuizRequest):
    if not req.content.strip():
        raise HTTPException(400, "Content cannot be empty")
    try:
        quiz = generate_quiz(req.content, req.n_questions, req.topic)
        return QuizResponse(quiz=quiz.model_dump(), model_used="claude-fable-5 (fcc-server)")
    except Exception as e:
        raise HTTPException(500, f"Generation failed: {e}")

@app.get("/health")
def health():
    return {"status": "ok"}