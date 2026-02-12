---
description: Comprehensive workflow for setting up, testing, and running the Classroom Assist project.
---

### 1. **Initial Setup**

Install the package in editable mode with dependencies.

```bash
pip install -e .
```

// turbo

### 2. **Verify Installation**

Check if the CLI command is accessible.

```bash
classroomassist --help
```

### 3. **Run Tests**

Execute the test suite (requires pytest).

```bash
pip install pytest
pytest tests/
```

### 4. **Run Web Application**

Start the FastAPI server.

```bash
uvicorn classroomassist.web.app:create_app --factory --reload
```

### 5. **Training Utilities**

Trigger the FAISS training process via the CLI (if available) or Python shell.

```bash
python -c "from classroomassist.application.training_service import train_faiss; train_faiss()"
```
