# 🔄 LangGraph Orchestrator Template

> A production-ready, generic multi-agent orchestrator boilerplate built with LangGraph, LangChain, and OpenAI-compatible LLM backends. Designed for extensibility, security, and clean architecture patterns.

---

## 📌 Description

This project is a **generic technical boilerplate** demonstrating a **router-architectured AI pipeline** using LangGraph's state machine paradigm. It provides a clean, extensible foundation for building multi-agent systems where a central orchestrator routes user queries to specialized downstream agents based on intelligent classification.

The template is intentionally **domain-agnostic** — all business logic has been extracted, leaving only the technical architecture as a reusable pattern for your own projects.

### Why this boilerplate?

- **No confidential data** — all prompts, models, and domain logic are generic
- **Production-grade patterns** — structured state, error handling, retry loops
- **Security-first** — environment-based config, no hardcoded secrets
- **Portfolio-ready** — demonstrates modern Python, LLM orchestration, and Clean Architecture

---

## 🧠 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     LANGGRAPH ORCHESTRATOR                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐                                               │
│  │   USER INPUT │                                               │
│  └──────┬───────┘                                               │
│         │                                                       │
│         ▼                                                       │
│  ┌──────────────┐    ┌────────────────┐                         │
│  │  ROUTER      │───▶│  SPECIALIZED   │   (Agent A, B, C...)  │
│  │  NODE        │    │  AGENTS        │                         │
│  │              │    │  NODES         │                         │
│  │  • LLM-based │    │  • Custom      │                         │
│  │  • Confidence│    │    prompts     │                         │
│  │  • Fallback  │    │  • Parallel    │                         │
│  └──────┬───────┘    └────────────────┘                         │
│         │                                                       │
│         │ (low confidence / error)                              │
│         ▼                                                       │
│  ┌──────────────┐                                               │
│  │  FALLBACK    │                                               │
│  │  NODE        │                                               │
│  │              │                                               │
│  │  • Error msg │                                               │
│  │  • Out of    │                                               │
│  │    scope     │                                               │
│  └──────┬───────┘                                               │
│         │                                                       │
│         ▼                                                       │
│  ┌──────────────┐                                               │
│  │   FINAL      │                                               │
│  │   OUTPUT     │                                               │
│  └──────────────┘                                               │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  Configuration Layer                                            │
│  • .env / .env.example — Environment variables                  │
│  • config/prompts/ — Custom prompt templates                    │
│  • models/schemas.py — Pydantic data contracts                  │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  Utility Layer                                                  │
│  • utils/logger.py — Structured logging with structlog          │
│  • utils/preprocessing.py — Text utilities                      │
│  • utils/cli.py — CLI argument parsing                          │
│  • utils/cache_cleaner.py — Resource management                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Design Patterns

| Pattern | Implementation |
|---|---|
| **State Machine** | LangGraph `StateGraph` with strongly-typed `TypedDict` state |
| **Factory** | `make_agent_node()` generates specialized agent nodes dynamically |
| **Strategy** | Configurable routing logic via `decide_route()` conditional edge |
| **Template Method** | `build_graph()` assembles the pipeline; override to customize |
| **Environment Config** | All sensitive/configurable values via `os.getenv()` |
| **Fail-Forward** | Retry loops with bounded retries + graceful fallback |

---

## ⚡ Key Features

### 🔒 Security & Configuration
- **Zero hardcoded secrets** — all credentials via environment variables
- **`.env.example`** — documented template for required configuration
- **`.gitignore`** — pre-configured for Python, IDE, and runtime artifacts

### 🏗️ Architecture
- **Clean Architecture boundaries** — clear separation between graph, nodes, utilities
- **Strongly-typed state** — Pydantic + TypedDict for compile-time safety
- **Structured logging** — `structlog` integration with configurable handlers
- **Extensible node factory** — add agents without modifying core logic

### 🔄 Resilience
- **Automatic retry** — transient errors trigger bounded retry loops
- **Graceful fallback** — undefined queries handled without crashing
- **Confidence thresholds** — routing decisions gated by confidence scores

### 🧪 Testing & Quality
- **Pytest integration** — pre-configured `pytest.ini_options` in `pyproject.toml`
- **Flake8 linting** — code quality enforced via `.flake8`
- **Type hints** — full `typing` coverage for IDE support

### 📦 DevOps Ready
- **`uv` package manager** — fast, dependency-free Python environment
- **Dockerfile-ready** — structure compatible with containerization
- **CI/CD-ready** — workflow structure for GitHub Actions

---

## 📁 Project Structure

```
langgraph-orchestrator-template/
├── config/
│   └── prompts/                    # Custom prompt templates
│       └── .gitkeep
├── data/                           # Input/output data (gitignored)
│   └── .gitkeep
├── models/
│   └── schemas.py                  # Pydantic + TypedDict data contracts
├── nodes/                          # LangGraph node implementations
│   └── .gitkeep
├── tests/
│   ├── __init__.py
│   └── test_orchestrator.py        # Unit tests for graph structure
├── utils/
│   ├── __init__.py
│   ├── cache_cleaner.py            # Temp folder cleanup utility
│   ├── cli.py                      # CLI argument parser
│   ├── logger.py                   # Structured logger (structlog)
│   └── preprocessing.py            # Text preprocessing utilities
├── .env.example                    # Environment configuration template
├── .flake8                         # Flake8 linting configuration
├── .gitignore                      # Git ignore rules
├── LICENSE.md                      # MIT License
├── orchestrator.py                 # Main orchestrator graph + pipeline
├── pyproject.toml                  # Dependencies + tool config
├── uv.lock                         # Dependency lock file
└── README.md                       # This file
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10–3.13** (recommended 3.11+)
- [uv](https://docs.astral.sh/uv/) package manager
- A running **OpenAI-compatible LLM server** (e.g., llama.cpp, vLLM, Ollama)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/langgraph-orchestrator-template.git
cd langgraph-orchestrator-template

# Create virtual environment and install dependencies
uv sync

# Copy environment template and configure
cp .env.example .env
# Edit .env with your LLM endpoints and API keys
```

### Running the Orchestrator

```bash
# Run the main pipeline (runs test queries)
uv run orchestrator.py

# Run with CLI arguments
uv run orchestrator.py --input input.json --output output.json --verbose

# Run in interactive mode (if Gradio UI is configured)
uv run python -m gradio_app
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run with coverage
uv run pytest --cov=orchestrator --cov-report=html
```

### Linting

```bash
# Run flake8
uv run flake8 .

# Auto-format with (add ruff or black)
uv run ruff check --fix .
```

---

## 🛠️ Customization Guide

### Adding a New Agent

1. Define the agent's system prompt in `AGENT_PROMPTS` dict or `config/prompts/`
2. Add the destination to `RouteDecision.destination` Literal type
3. Register the node in `build_graph()`:
   ```python
   graph.add_node("new_agent", make_agent_node("new_agent"))
   ```
4. Add the route in `decide_route()` conditional edges

### Changing the Router Model

```bash
# In .env
ORCHESTRATOR_BASE_URL="http://localhost:10002/v1"
ORCHESTRATOR_MODEL="your-custom-orchestrator-model"
```

### Overriding the Router Prompt

```bash
# In .env — full override of the routing system prompt
ROUTER_SYSTEM_PROMPT="Your custom routing instructions here..."
```

### Containerization (Optional)

```dockerfile
# Example Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN pip install -r uv.lock

COPY . .
CMD ["python", "orchestrator.py"]
```

---

## 📊 Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| **Orchestration** | LangGraph | State machine graph with cyclic dependencies |
| **LLM Abstraction** | LangChain + OpenAI-compatible | Model-agnostic LLM integration |
| **Validation** | Pydantic | Runtime type checking for LLM outputs |
| **Logging** | structlog + logging | Structured, contextual logging |
| **Testing** | pytest | Unit and integration tests |
| **Linting** | Flake8 | Code quality enforcement |
| **Package Manager** | uv | Fast, dependency-free Python environments |
| **Configuration** | python-dotenv | Environment variable management |

---

## 📜 License

This project is licensed under the [MIT License](LICENSE.md). Feel free to use, modify, and distribute for your own projects.

---

## 🤝 Contributing

This is a boilerplate template — contributions that improve the generic architecture are welcome:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

> **Built with ❤️ for the open-source community.**  
> Template maintained by [Your Name](https://github.com/yourusername)
