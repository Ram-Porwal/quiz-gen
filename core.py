# quiz-gen/core.py
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Literal
import instructor
import anthropic
import httpx2
import os

# ─── Models ──────────────────────────────────────────────────────────────
class MCQ(BaseModel):
    question: str = Field(..., description="Tests understanding, not rote recall")
    options: List[str] = Field(..., min_length=4, max_length=4)
    correct_index: int = Field(..., ge=0, le=3)
    explanation: str = Field(..., description="Why correct + why distractors are wrong")
    difficulty: Literal["easy", "medium", "hard"]
    bloom_level: Literal["remember", "understand", "apply", "analyze", "evaluate", "create"]

class Quiz(BaseModel):
    topic: str
    learning_objectives: List[str]
    questions: List[MCQ]

# ─── Client (fcc-server on localhost:8082) ───────────────────────────────
def get_client() -> instructor.Instructor:
    """
    Uses fcc-server at http://localhost:8082 (Anthropic Messages API).
    Available models: claude-fable-5, claude-opus-4-20250514, etc.
    """
    # Custom httpx2 client (anthropic SDK requires httpx2)
    http_client = httpx2.Client(timeout=120.0)
    return instructor.from_anthropic(
        anthropic.Anthropic(
            base_url="http://localhost:8082",
            api_key="dummy",
            http_client=http_client,
        ),
        mode=instructor.Mode.ANTHROPIC_TOOLS,
    )

# ─── Prompt ──────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are an expert instructional designer. Generate high-quality MCQs from course content.
Rules:
- Each question must test conceptual understanding, not rote memorization
- Distractors must be plausible (common misconceptions)
- Tag Bloom's taxonomy level accurately (remember/understand/apply/analyze/evaluate/create)
- Difficulty: easy (recall), medium (apply), hard (analyze/evaluate)
- Output ONLY valid JSON matching the schema."""

USER_PROMPT_TEMPLATE = """Topic: {topic}

Content:
{content}

Generate {n} questions. Also infer 3-5 learning objectives from the content."""

# ─── Public Function ─────────────────────────────────────────────────────
def generate_quiz(
    content: str,
    n: int = 5,
    topic: str = "Course Module",
    model: str = "claude-fable-5",
) -> Quiz:
    client = get_client()
    # Truncate content to fit context (adjust for your model)
    truncated = content[:12000]
    return client.chat.completions.create(
        model=model,
        response_model=Quiz,
        max_retries=2,
        max_tokens=4096,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT_TEMPLATE.format(topic=topic, content=truncated, n=n)},
        ],
    )