---
description: Run the project's test suite to ensure code correctness.
---

### 1. **Run All Tests**

Execute all tests found in the `tests/` directory.

```bash
pytest tests/
```

### 2. **Run Architecture Tests**

Specifically verify architectural constraints.

```bash
pytest tests/verify_architecture.py
```

### 3. **Run Import Tests**

Check for circular or broken imports.

```bash
pytest tests/test_imports.py
```
