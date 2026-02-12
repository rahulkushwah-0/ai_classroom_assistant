---
description: check code style and type safety.
---

### 1. **Install Linting Tools**

Ensure `flake8` and `mypy` are installed.

```bash
pip install flake8 mypy types-requests types-setuptools
```

### 2. **Run Flake8**

Check for style violations.

```bash
flake8 classroomassist tests
```

### 3. **Run Mypy**

Check for static type errors.

```bash
mypy classroomassist
```
