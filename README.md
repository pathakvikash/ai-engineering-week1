# AI Engineering — Week 1

An educational foundation for AI engineering covering API integration, prompt engineering, and production-ready patterns.

## What This Project Is

This is a hands-on, week-long curriculum that teaches the fundamentals of building AI-powered applications. You'll learn:

- **Day 1** — Set up a professional AI development environment, integrate with OpenAI / Ollama APIs, add error handling, logging, token counting, and cost tracking.
- **Day 2** — Master prompt engineering: zero-shot, few-shot, chain-of-thought, template-based prompting, and strategy comparison.
- **Day 3** — Advanced prompting techniques: role-based, tree-of-thought, self-consistency, and context window management.
- **Day 4** — Production Python architecture: connection pooling, circuit breakers, retry logic, and performance monitoring.
- **Day 5** — Build a complete AI agent with perception, reasoning, memory, tool integration, and safety guards.

## Tech Stack

| Category | Technology |
|----------|------------|
| Language | Python 3.11+ |
| AI/LLM SDK | OpenAI Python SDK |
| Web Framework | FastAPI |
| Templating | Jinja2 (via Starlette) |
| Token Counting | tiktoken |
| Environment Config | python-dotenv |
| Dev Tools | pytest, ruff, mypy, black |

**LLM Providers supported:** OpenAI API, Ollama (local models)

## Project Structure

```
├── main.py                  # Single entry point (CLI / server)
├── src/
│   ├── core/
│   │   └── foundation.py    # AIFoundation class (API client, logging, stats)
│   ├── prompting/
│   │   └── engineer.py      # PromptEngineer (extends AIFoundation)
│   └── web/
│       ├── app.py           # FastAPI web server
│       └── templates/       # Jinja2 HTML templates
├── tests/
│   └── test_foundation.py   # Unit tests
├── docs/                    # Documentation (reports, articles, setup guides)
├── week-1/                  # Original course materials (per-day READMEs, exercises)
│   ├── day-01/
│   ├── day-02/
│   ├── ...
│   └── resources/
├── requirements.txt         # Python dependencies
├── pyproject.toml           # Project metadata & dev tool config
└── .env.example             # Environment template
```

## Getting Started

### 1. Prerequisites

- Python 3.11+
- An OpenAI API key **or** a local [Ollama](https://ollama.ai) instance

### 2. Setup

```bash
# Clone the repository
git clone <repo-url> && cd ai-engineering

# Create a virtual environment
python -m venv myenv
source myenv/bin/activate   # Windows: myenv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API key or provider settings
```

### 3. Run

```bash
# Day 1 — Foundation examples (connection test + basic chat)
python main.py cli

# Day 2 — Prompt engineering examples (zero-shot, few-shot, CoT)
python main.py prompting

# Start the FastAPI web chat server
python main.py server
# Then open http://localhost:8000 in your browser
```

### Configuration (`.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | — | Your OpenAI API key |
| `PROVIDER` | `ollama` | `openai` or `ollama` |
| `DEBUG` | `True` | Enable debug logging |

When using **Ollama**, ensure the service is running locally:

```bash
ollama pull llama3.2:1b
ollama serve
```

## Running Tests

```bash
python -m unittest discover tests
```

## Original Course Materials

The original day-by-day READMEs, exercises, code examples, and resources are preserved in the `week-1/` directory. These contain detailed instructions, guided-learning questions, and weekend project specs.
