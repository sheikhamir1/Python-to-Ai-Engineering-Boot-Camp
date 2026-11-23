# Python `pathlib` Library

`pathlib` is one of the most useful libraries in Python. If you work with AI, web development, automation, or data science, you'll use it frequently.

---

# Big Picture Context

Let's first see where `pathlib` fits in Python.

```text
Python
│
├── Built-in Modules
│
├── File Handling
│   ├── open()
│   ├── os
│   ├── shutil
│   └── pathlib   ← You are Here
│
├── JSON
├── CSV
├── Datetime
├── Logging
└── Networking
```

`pathlib` is Python's modern library for working with **files and directories**.

It was introduced in **Python 3.4** to replace many uses of the older `os.path` module.

---

# What is `pathlib`?

`pathlib` is a **built-in Python library** that provides an object-oriented way to work with filesystem paths.

Instead of manipulating file paths as strings, you work with **Path objects**.

Example:

Without `pathlib`:

```python
path = "C:\\Users\\Rohan\\Documents\\notes.txt"
```

With `pathlib`:

```python
from pathlib import Path

path = Path("notes.txt")
```

Now `path` is a **Path object**, not just a string.

---

# Why Was `pathlib` Created?

Before `pathlib`, Python developers mainly used:

```python
import os
```

Example:

```python
import os

path = os.path.join("Documents", "Python", "app.py")
```

This works, but it becomes difficult to read as projects grow.

With `pathlib`:

```python
from pathlib import Path

path = Path("Documents") / "Python" / "app.py"
```

This is cleaner, easier to read, and automatically handles path separators (`/` on Linux/macOS and `\` on Windows).

---

# Importing `pathlib`

```python
from pathlib import Path
```

This is the most common import.

---

# Creating a Path

```python
from pathlib import Path

path = Path("notes.txt")
```

This creates a `Path` object.

---

# Absolute vs Relative Paths

## Relative Path

```python
Path("data/train.csv")
```

Python looks for the file relative to the current working directory.

---

## Absolute Path

Linux:

```python
Path("/home/rohan/data/train.csv")
```

Windows:

```python
Path("C:/Users/Rohan/data/train.csv")
```

An absolute path always points to the same location.

---

# Path Objects

```python
from pathlib import Path

file = Path("notes.txt")
```

`file` is not a string.

Check its type:

```python
print(type(file))
```

Output:

```python
<class 'pathlib.Path'>
```

---

# Joining Paths

One of the best features of `pathlib` is joining paths.

```python
from pathlib import Path

project = Path("Projects")
file = project / "Python" / "main.py"

print(file)
```

Output:

```text
Projects/Python/main.py
```

The `/` operator joins paths correctly on every operating system.

---

# Current Working Directory

```python
from pathlib import Path

print(Path.cwd())
```

Example output:

```text
/home/rohan/projects
```

or

```text
C:\Users\Rohan\projects
```

---

# Home Directory

```python
from pathlib import Path

print(Path.home())
```

Linux:

```text
/home/rohan
```

Windows:

```text
C:\Users\Rohan
```

---

# Checking if a File Exists

```python
from pathlib import Path

file = Path("notes.txt")

print(file.exists())
```

Output:

```python
True
```

or

```python
False
```

---

# Checking File or Directory

## Is it a file?

```python
file.is_file()
```

---

## Is it a directory?

```python
file.is_dir()
```

Example:

```python
from pathlib import Path

folder = Path("Documents")

print(folder.is_dir())
```

---

# Creating Directories

Create one directory:

```python
Path("AI_Project").mkdir()
```

---

Create nested directories:

```python
Path("Projects/Python/AI").mkdir(parents=True)
```

`parents=True` creates missing parent directories automatically.

---

Avoid errors if it already exists:

```python
Path("Projects").mkdir(exist_ok=True)
```

---

# Creating Files

```python
Path("notes.txt").touch()
```

If the file doesn't exist, it is created.

If it already exists, its timestamp is updated.

---

# Reading Files

```python
from pathlib import Path

text = Path("notes.txt").read_text()

print(text)
```

This is equivalent to:

```python
with open("notes.txt") as f:
    text = f.read()
```

but shorter.

---

# Writing Files

```python
Path("notes.txt").write_text("Hello World")
```

The file becomes:

```text
Hello World
```

---

# Reading Binary Files

```python
data = Path("image.png").read_bytes()
```

---

# Writing Binary Files

```python
Path("copy.png").write_bytes(data)
```

---

# Listing Files

```python
from pathlib import Path

for file in Path(".").iterdir():
    print(file)
```

Output:

```text
notes.txt
data.csv
images
script.py
```

---

# Listing Python Files

```python
for file in Path(".").glob("*.py"):
    print(file)
```

Output:

```text
main.py

train.py

app.py
```

---

# Recursive Search

Search all Python files:

```python
for file in Path(".").rglob("*.py"):
    print(file)
```

This searches subdirectories as well.

---

# Getting File Name

```python
file = Path("notes.txt")

print(file.name)
```

Output:

```text
notes.txt
```

---

# File Extension

```python
print(file.suffix)
```

Output:

```text
.txt
```

---

# File Name Without Extension

```python
print(file.stem)
```

Output:

```text
notes
```

---

# Parent Directory

```python
print(file.parent)
```

Example:

```python
Path("Documents/report.pdf").parent
```

Output:

```text
Documents
```

---

# Absolute Path

```python
print(file.resolve())
```

Output:

```text
/home/rohan/Documents/notes.txt
```

or

```text
C:\Users\Rohan\Documents\notes.txt
```

---

# Deleting Files

```python
Path("notes.txt").unlink()
```

This removes the file.

---

# Removing Empty Directory

```python
Path("Temp").rmdir()
```

The directory must be empty.

---

# Renaming Files

```python
old = Path("notes.txt")

old.rename("lecture.txt")
```

---

# Copying Files

`pathlib` **does not** copy files.

Use `shutil`.

```python
from pathlib import Path
import shutil

shutil.copy(Path("a.txt"), Path("b.txt"))
```

---

# Moving Files

```python
import shutil

shutil.move("a.txt", "Documents/")
```

---

# Common Properties

```python
file.name
```

Returns:

```text
notes.txt
```

---

```python
file.stem
```

Returns:

```text
notes
```

---

```python
file.suffix
```

Returns:

```text
.txt
```

---

```python
file.parent
```

Returns:

```text
Documents
```

---

```python
file.parts
```

Example:

```python
Path("/home/rohan/Documents/file.txt").parts
```

Output:

```python
('/', 'home', 'rohan', 'Documents', 'file.txt')
```

---

# Real AI Engineer Use Cases

## 1. Load Dataset

```python
from pathlib import Path
import pandas as pd

data = Path("data") / "train.csv"

df = pd.read_csv(data)
```

---

## 2. Save AI Model

```python
model_path = Path("models") / "model.pt"
```

---

## 3. Create Output Folder

```python
output = Path("outputs")

output.mkdir(exist_ok=True)
```

---

## 4. Save Predictions

```python
predictions = output / "predictions.csv"
```

---

## 5. Find Images

```python
for image in Path("images").glob("*.jpg"):
    print(image)
```

---

## 6. Search Entire Dataset

```python
for file in Path("dataset").rglob("*.json"):
    print(file)
```

Useful when processing large datasets with nested folders.

---

# `pathlib` vs `os.path`

| Feature                  | `os.path`            | `pathlib`                                        |
| ------------------------ | -------------------- | ------------------------------------------------ |
| Style                    | Function-based       | Object-oriented                                  |
| Readability              | Lower                | Higher                                           |
| Cross-platform           | ✅                   | ✅                                               |
| Join paths               | `os.path.join()`     | `/` operator                                     |
| Create directories       | `os.mkdir()`         | `Path.mkdir()`                                   |
| Check existence          | `os.path.exists()`   | `Path.exists()`                                  |
| Read/write files         | Use `open()`         | Built-in methods (`read_text()`, `write_text()`) |
| Recommended for new code | Legacy but supported | ✅ Yes                                           |

---

# Best Practices

- Use `pathlib` for all new Python projects.
- Avoid hardcoding file separators like `"/"` or `"\\"`; let `Path` handle them.
- Use `Path` objects instead of plain strings for file paths.
- Use `pathlib` with `shutil` when copying or moving files.
- Combine `pathlib` with libraries like `pandas`, `Pillow`, or `torch`—they all accept `Path` objects.

---

# Summary

| Topic          | Description                                   |
| -------------- | --------------------------------------------- |
| `pathlib`      | Modern Python library for filesystem paths    |
| `Path`         | Main class representing files and directories |
| `Path.cwd()`   | Current working directory                     |
| `Path.home()`  | User's home directory                         |
| `exists()`     | Check if a path exists                        |
| `is_file()`    | Check if it's a file                          |
| `is_dir()`     | Check if it's a directory                     |
| `mkdir()`      | Create directories                            |
| `touch()`      | Create an empty file                          |
| `read_text()`  | Read text from a file                         |
| `write_text()` | Write text to a file                          |
| `glob()`       | Find matching files in one directory          |
| `rglob()`      | Recursive file search                         |
| `unlink()`     | Delete a file                                 |
| `rename()`     | Rename or move a file                         |
| `resolve()`    | Get the absolute path                         |

## When Should You Use `pathlib`?

Use `pathlib` whenever your program needs to:

- Read or write files
- Create directories
- Navigate folder structures
- Search for files
- Build file paths in a cross-platform way
- Manage datasets, models, logs, configuration files, or outputs

For modern Python development—including AI, data science, automation, and web development—`pathlib` is the recommended approach over the older `os.path` module.
