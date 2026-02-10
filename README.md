classroomassit
==============

`classroomassit` is a reusable Python framework for building AI-powered classroom assistants.
It provides:

- Core teaching and Q&A session orchestration
- LLM-backed question answering with FAISS semantic search
- Voice input and text-to-speech output adapters
- Training utilities for building the FAISS index from textbook data
- Optional FastAPI web integration
- A CLI entrypoint for running interactive sessions and admin tools

## Installation

```bash
pip install classroomassit
```

## Quick start

### CLI

```bash
classroomassit run
```

### Python

```python
from classroomassit import create_app

app = create_app()
```

### Module

```bash
python -m classroomassit
```

