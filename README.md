# Auto-Quiz Generator

**LLM-powered MCQ generator for ed-tech automation** — built for xdimensio.com AI/ML intern interview.

Paste course content → get structured, Bloom's-taxonomy-tagged MCQs with explanations via an interactive student quiz UI.

---

## Features

- **Structured Output**: Pydantic models enforce valid JSON with difficulty (easy/medium/hard) and Bloom's taxonomy levels (remember → create)
- **LLM Backend**: Uses [fcc-server](https://github.com/anthropics/free-claude-code) (Claude Code Proxy) serving Anthropic models via `/v1/messages`
- **Interactive Quiz**: Student-facing UI — select answer → check → see explanation + live score tracking
- **FastAPI + Zero-Build Frontend**: Single `demo.html` with embedded CSS/JS, no bundler needed
- **Extensible**: LTI-ready schema, adaptive difficulty, multilingual generation hooks

---

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌──────────────────┐
│  Course     │────▶│  fcc-server │────▶│  Structured MCQs │
│  Content    │     │ (Claude     │     │  (Pydantic +     │
│  (text/PDF) │     │  Fable 5)   │     │  Instructor)     │
└─────────────┘     └─────────────┘     └────────┬─────────┘
                                                 │
                    ┌────────────────────────────┘
                    ▼
           ┌──────────────────┐
           │  FastAPI         │
           │  /api/generate   │
           └────────┬─────────┘
                    │
                    ▼
           ┌──────────────────┐
           │  demo.html       │
           │  (Interactive    │
           │   Student Quiz)  │
           └──────────────────┘
```

---

## Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/Ram-Porwal/quiz-gen
cd quiz-gen

python -m venv .venv
# Windows:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Start fcc-server (Claude Code Proxy)

The fcc-server provides the LLM backend via Anthropic Messages API format.

#### Option A: Docker (recommended)

```bash
# Requires NVIDIA GPU + NVIDIA Container Toolkit
docker run -d \
  --name fcc-server \
  --gpus all \
  -p 8082:8082 \
  -e NVIDIA_API_KEY="your_nvidia_api_key_here" \
  -e ANTHROPIC_API_KEY="your_anthropic_key_optional" \
  ghcr.io/anthropics/free-claude-code:latest
```

#### Option B: Local Binary (from source)

```bash
# Clone fcc-server repo
git clone https://github.com/anthropics/free-claude-code
cd free-claude-code

# Install dependencies
pip install -e .

# Set NVIDIA API key (required for Nemotron models)
export NVIDIA_API_KEY="your_nvidia_api_key_here"

# Start server
python -m free_claude_code.server --port 8082
```

> **Get NVIDIA API Key**: Sign up at [NVIDIA NGC](https://ngc.nvidia.com/) → Generate API Key → Paste above.

#### Option C: CPU-only (Ollama fallback)

If no GPU/NVIDIA key, use local Ollama instead (edit `core.py` to point to `http://localhost:11434/v1`):

```bash
ollama pull llama3.1:8b
ollama serve
```

### 3. Run Auto-Quiz Generator

```bash
# In quiz-gen directory with venv activated
python -m uvicorn api:app --reload --port 8000
```

Open **http://localhost:8000** — paste course content, click **Generate Quiz**, then take the interactive quiz.

---

## Configuration

| Variable | Location | Required | Description |
|----------|----------|----------|-------------|
| `NVIDIA_API_KEY` | fcc-server env | Yes* | For Nemotron models on fcc-server |
| `ANTHROPIC_API_KEY` | fcc-server env | No | Fallback to Anthropic cloud |
| `OPENAI_API_KEY` | quiz-gen env | No | Alternative: use OpenAI directly |

*Required if using Nemotron models via fcc-server Docker image.

### Switching Models

Edit `core.py` → `generate_quiz()` model parameter:

```python
# fcc-server models (via Anthropic Messages API)
model = "claude-fable-5"           # default, fast
model = "claude-opus-4-20250514"   # higher quality
model = "nvidia/nemotron-3-ultra"  # via NVIDIA NIM

# Or OpenAI (set OPENAI_API_KEY env var)
model = "gpt-4o-mini"
```

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serves `demo.html` |
| `/health` | GET | Health check |
| `/api/generate` | POST | Generate quiz from content |

### `/api/generate` Request

```json
{
  "content": "string (course text, required)",
  "n_questions": 5,
  "topic": "Course Module"
}
```

### Response

```json
{
  "quiz": {
    "topic": "string",
    "learning_objectives": ["string"],
    "questions": [
      {
        "question": "string",
        "options": ["A", "B", "C", "D"],
        "correct_index": 0,
        "explanation": "string",
        "difficulty": "easy|medium|hard",
        "bloom_level": "remember|understand|apply|analyze|evaluate|create"
      }
    ]
  },
  "model_used": "claude-fable-5 (fcc-server)"
}
```

---

## Project Structure

```
quiz-gen/
├── api.py              # FastAPI app + endpoints
├── core.py             # LLM client + structured generation (Instructor + Anthropic)
├── demo.html           # Interactive student quiz (single file, no build)
├── requirements.txt    # Python deps
├── sample_content.txt  # Gradient Descent test content
├── .gitignore
└── README.md
```

---

## Extending for Production

| Feature | Where to Add |
|---------|--------------|
| LTI 1.3 launch | `api.py` new endpoint + `demo.html` launch handler |
| Adaptive difficulty | `core.py` → track student performance → adjust `difficulty` prompt |
| Multilingual | Add `language` param → inject into `SYSTEM_PROMPT` |
| Distractor quality scoring | Post-generation pass: LLM judges each distractor plausibility |
| Human-in-loop review | Admin UI: approve/edit MCQs before publishing to LMS |
| Analytics dashboard | Log responses → `/api/analytics` endpoint |

---

## License

MIT — free to use, modify, distribute.

---

## Interview Talking Points

- **Problem**: "Content creation is the #1 bottleneck for course platforms — SMEs spend hours writing assessments."
- **Solution**: "LLM + structured output (Instructor/Pydantic) → valid JSON in 2s, type-safe, retryable."
- **Why fcc-server**: "Local proxy gives Anthropic models without API keys/credits — offline demos, cost-controlled automation."
- **Quality**: "Prompt enforces Bloom's taxonomy, plausible distractors, explanations. Next: auto-distractor scoring + human-in-loop review."
- **Scale**: "gpt-4o-mini ≈ $0.001/quiz. fcc-server = zero marginal cost. Caches learning objectives for reuse."

---

Built for **xdimensio.com** AI/ML Intern Interview · 2024