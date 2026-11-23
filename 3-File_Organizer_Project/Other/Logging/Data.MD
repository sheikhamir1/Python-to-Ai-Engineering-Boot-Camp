In Python, `__name__` is a special built-in variable that tells a script **how it is currently being run**.

When combined with logging (`logging.getLogger(__name__)`), it gives you automatic, clean namespace tracking for every module in your application.

---

## 1. Fundamentals: What is `__name__`?

Whenever Python runs a script, it automatically creates a few hidden variables behind the scenes. One of them is `__name__`.

The value of `__name__` changes depending on **how** the file is executed:

| Execution Method                         | Value of `__name__`      | Meaning                                                               |
| ---------------------------------------- | ------------------------ | --------------------------------------------------------------------- |
| **Direct Execution** (`python main.py`)  | `"__main__"`             | Python is running this file as the **entry point**.                   |
| **Imported as a Module** (`import main`) | `"main"` (the file name) | Python is executing this file because **another script imported it**. |

### The Classic Example

Imagine a file named `database.py`:

```python
# database.py
print(f"Inside database.py, __name__ is: {__name__}")

def connect():
    print("Connecting to database...")

if __name__ == "__main__":
    # This block ONLY runs if you execute `python database.py` directly.
    # It won't run when another file imports database.py.
    print("Running database standalone test...")
    connect()

```

1. **If you run `python database.py` directly:**

```text
Inside database.py, __name__ is: __main__
Running database standalone test...
Connecting to database...

```

2. **If you import `database` inside another file (`app.py`):**

```python
# app.py
import database

```

_Output when running `python app.py`:_

```text
Inside database.py, __name__ is: database

```

---

## 2. Advanced Application: `logging.getLogger(__name__)`

Now, let's break down your specific snippet:

```python
logger = logging.getLogger(__name__)
logger.info("Application started")

```

### Why pass `__name__` to `getLogger()`?

When you call `logging.getLogger("some_name")`, Python creates a logger tied to that specific string.

Instead of hardcoding a name like `logging.getLogger("my_app")`, passing `__name__` allows Python to **dynamically label every log message with the exact module it came from**.

### How Hierarchy Works in Logging

Python's `logging` library uses dot-notation (`.`) to build logger hierarchies matching your folder/module structure:

```text
my_project/
│
├── main.py
└── services/
    ├── __init__.py
    └── auth.py

```

- Inside `main.py` → `__name__` evaluated to `"__main__"` (or `"main"`).
- Inside `services/auth.py` → `__name__` evaluates to `"services.auth"`.

When `services/auth.py` logs an error using `logger = logging.getLogger(__name__)`, the log output automatically shows:

```text
2026-08-01 20:25:00 [INFO] services.auth: User authentication successful

```

---

## Key Benefits of Using `logging.getLogger(__name__)`

1. **Zero Maintenance / Copy-Paste Friendly:** You can copy-paste `logger = logging.getLogger(__name__)` into any file across 100 modules without modifying the code.
2. **Granular Filtering:** You can configure logging levels independently per module or package:

```python
# Set everything to WARNING by default
logging.basicConfig(level=logging.WARNING)

# But make the 'services.auth' module verbose (DEBUG)
logging.getLogger("services.auth").setLevel(logging.DEBUG)

```

3. **Traceability:** In large applications or microservices, knowing _exactly_ which file generated a log line speeds up debugging significantly.
