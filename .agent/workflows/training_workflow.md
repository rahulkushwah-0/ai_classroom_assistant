---
description: Pipeline to prepare data and train the FAISS vector index for the assistant.
---

### 1. **Prepare Training Data**

Ensure the `training_data` directory exists and populate it with `.txt` files containing your knowledge base (e.g., textbook content).

```bash
if (!(Test-Path -Path "training_data")) { New-Item -ItemType Directory -Path "training_data" }
# Manually copy your .txt files here before proceeding.
```

### 2. **Run Training (CLI)**

Execute the training command using the installed CLI tool. This is the recommended method.

```bash
classroomassist train
```

### 3. **Run Training (Python Shell - Fallback)**

If the CLI is not available, execute the training service directly using Python.

```bash
python -c "from classroomassist.application.training_service import train_faiss; train_faiss()"
```

### 4. **Run Training (API)**

Alternatively, if the web server is running, you can trigger training via the API endpoint.

```bash
curl -X POST http://localhost:8000/train
```
