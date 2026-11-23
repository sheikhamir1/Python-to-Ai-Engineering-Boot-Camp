# Python `logging` Library

The `logging` module is one of the most important libraries in Python. Every professional Python application—from web servers to AI systems—uses logging to record what the program is doing.

Unlike `print()`, logging is designed for **debugging, monitoring, auditing, and troubleshooting**.

---

# Big Picture Context

Let's first understand where `logging` fits in Python.

```text
Python
│
├── Standard Library
│
├── File Handling
├── JSON
├── CSV
├── Datetime
│
├── Logging       ← You are Here
│
├── Exception Handling
├── Networking
├── Threading
└── Async Programming
```

Logging is closely connected with:

- Exception Handling
- Debugging
- Monitoring
- File Management
- Production Deployment

---

# What is Logging?

Logging is the process of **recording information about what your program is doing while it is running.**

Examples of things you might log:

- Program started
- User logged in
- Database connected
- File downloaded
- AI model loaded
- API request received
- Error occurred
- Program finished

Instead of displaying information only on the screen, logs can be stored permanently in log files.

---

# Why Not Just Use `print()`?

Many beginners use:

```python
print("Loading model...")
```

This works while learning, but it has several limitations.

Suppose your AI application is running on a cloud server.

If it crashes at 2:00 AM, nobody is watching the terminal.

After the crash:

```python
print("Loading model...")
```

is gone.

But logging can save information like this:

```text
2026-08-01 09:30:14 INFO Loading model

2026-08-01 09:30:19 INFO Model loaded successfully

2026-08-01 09:30:25 ERROR CUDA Out Of Memory
```

Now you know exactly what happened.

---

# Real Use Cases

## AI Application

```text
Start Program

↓

Load Dataset

↓

Preprocess Data

↓

Load Model

↓

Train Model

↓

Save Model

↓

Finish
```

Every step can be logged.

---

## Web Server

```text
Client Request

↓

Authenticate User

↓

Query Database

↓

Return Response
```

Every request is logged.

---

## Banking Software

Every transaction is logged.

```text
Account Login

↓

Transfer Money

↓

Logout
```

Logs provide an audit trail for debugging and compliance.

---

# Importing Logging

```python
import logging
```

---

# Your First Log

```python
import logging

logging.warning("Low disk space")
```

Output:

```text
WARNING:root:Low disk space
```

---

# Logging Levels

Every log message has a **severity level**.

```text
Logging

│

├── DEBUG

├── INFO

├── WARNING

├── ERROR

└── CRITICAL
```

Each level represents how important the message is.

---

# 1. DEBUG

Lowest level.

Used while developing software.

Example:

```python
logging.debug("Variable x = 15")
```

Useful for:

- Variable values
- Loop progress
- Function calls

Normally disabled in production.

---

# 2. INFO

General program information.

Example:

```python
logging.info("Server started")
```

Typical messages:

```text
Configuration loaded

Database connected

Model loaded

Training started

Training completed
```

---

# 3. WARNING

Something unexpected happened, but the program can continue.

Example:

```python
logging.warning("GPU not detected, using CPU")
```

Program still works.

---

# 4. ERROR

A serious problem occurred.

Example:

```python
logging.error("Database connection failed")
```

Current operation fails.

---

# 5. CRITICAL

Highest severity.

Program cannot continue.

Example:

```python
logging.critical("Configuration file missing")
```

Application usually exits.

---

# Severity Hierarchy

```text
CRITICAL

↑

ERROR

↑

WARNING

↑

INFO

↑

DEBUG
```

Higher levels indicate more serious problems.

---

# Logging Methods

```python
logging.debug()

logging.info()

logging.warning()

logging.error()

logging.critical()
```

---

# Default Logging Level

By default:

```text
WARNING
```

Therefore:

```python
logging.debug("Hello")
logging.info("Hello")
logging.warning("Hello")
```

Output:

```text
WARNING:root:Hello
```

Only `WARNING` and above are displayed.

---

# Changing the Logging Level

```python
import logging

logging.basicConfig(level=logging.DEBUG)

logging.debug("Debug Message")
logging.info("Information")
logging.warning("Warning")
```

Output:

```text
DEBUG:root:Debug Message

INFO:root:Information

WARNING:root:Warning
```

Now every message appears.

---

# `basicConfig()`

Most programs begin with:

```python
logging.basicConfig(...)
```

This configures the logging system.

Example:

```python
logging.basicConfig(
    level=logging.INFO
)
```

---

# Logging Format

Default output:

```text
INFO:root:Server Started
```

You can customize it.

Example:

```python
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)
```

Output:

```text
INFO: Server Started
```

---

# Common Format Fields

| Placeholder      | Meaning           |
| ---------------- | ----------------- |
| `%(message)s`    | Log message       |
| `%(levelname)s`  | INFO, ERROR, etc. |
| `%(name)s`       | Logger name       |
| `%(filename)s`   | Python file       |
| `%(funcName)s`   | Function name     |
| `%(lineno)d`     | Line number       |
| `%(asctime)s`    | Date and time     |
| `%(process)d`    | Process ID        |
| `%(threadName)s` | Thread name       |

---

# Example Format

```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
```

Output:

```text
2026-08-01 14:20:12 INFO Server Started
```

---

# Logging to a File

Instead of printing to the terminal:

```python
logging.basicConfig(
    filename="app.log",
    level=logging.INFO
)
```

Now logs are written into:

```text
app.log
```

Example:

```text
INFO:Server Started

WARNING:Low Memory

ERROR:Database Failed
```

---

# Append vs Overwrite

Default:

```text
Append
```

Logs are added to the end of the file.

Overwrite:

```python
logging.basicConfig(
    filename="app.log",
    filemode="w"
)
```

Every run starts with a fresh log file.

---

# Logging Exceptions

Suppose:

```python
10 / 0
```

raises an exception.

Instead of:

```python
print(error)
```

use:

```python
try:
    10 / 0
except Exception:
    logging.exception("Calculation failed")
```

Output:

```text
ERROR

Traceback...

ZeroDivisionError
```

`logging.exception()` automatically includes the traceback.

---

# Logger Object

Instead of using the root logger:

```python
logging.info(...)
```

professional projects use:

```python
logger = logging.getLogger(__name__)
```

Example:

```python
import logging

logger = logging.getLogger(__name__)

logger.info("Application Started")
```

Each module can have its own logger.

---

# Why Multiple Loggers?

Project:

```text
Project

│

├── api.py

├── database.py

├── auth.py

└── ai.py
```

Each file creates:

```python
logger = logging.getLogger(__name__)
```

Logs become:

```text
api

database

auth

ai
```

You immediately know which module produced each message.

---

# Handlers

A **Handler** decides **where logs are sent**.

Examples:

```text
Console

File

Network

Email

Remote Server
```

A logger can have multiple handlers.

Example:

```text
Logger

│

├── Console Handler

└── File Handler
```

One log message appears in both places.

---

# FileHandler

```python
handler = logging.FileHandler("app.log")
```

Writes logs into a file.

---

# StreamHandler

```python
handler = logging.StreamHandler()
```

Writes logs to the terminal.

---

# Formatter

A formatter controls the appearance of log messages.

```python
formatter = logging.Formatter(
    "%(asctime)s %(levelname)s %(message)s"
)
```

Then attach it to a handler.

---

# Complete Example

```python
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

handler = logging.FileHandler("app.log")

formatter = logging.Formatter(
    "%(asctime)s %(levelname)s %(message)s"
)

handler.setFormatter(formatter)

logger.addHandler(handler)

logger.info("Application Started")
```

This creates a logger that writes timestamped messages to `app.log`.

---

# Rotating Log Files

Large applications may generate gigabytes of logs.

Instead of one huge file, use rotation.

```python
from logging.handlers import RotatingFileHandler
```

Example:

```python
handler = RotatingFileHandler(
    "app.log",
    maxBytes=1_000_000,
    backupCount=5
)
```

When `app.log` reaches 1 MB:

```text
app.log

↓

app.log.1

↓

app.log.2
```

Older logs are kept as backups.

---

# Logging in AI Projects

Example:

```python
logger.info("Loading dataset")

logger.info("Loading tokenizer")

logger.info("Loading model")

logger.info("Training started")

logger.info("Epoch 1 completed")

logger.info("Model saved")
```

If training fails after several hours, the log file helps determine exactly where the failure occurred.

---

# Logging API Requests

```python
logger.info("POST /login")

logger.info("GET /users")

logger.warning("Rate limit exceeded")

logger.error("Database timeout")
```

---

# Logging Configuration

Many projects keep logging configuration in a separate module.

```text
project

│

├── logging_config.py

├── app.py

├── api.py

└── database.py
```

Every module imports the same logging configuration.

---

# Best Practices

- Use `logging` instead of `print()` in production code.
- Create a separate logger for each module using `logging.getLogger(__name__)`.
- Log meaningful events, not every line of code.
- Use appropriate log levels (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`).
- Include timestamps in log messages.
- Store logs in files for production applications.
- Use rotating log files for long-running applications.
- Never log sensitive information such as passwords, API keys, authentication tokens, or personal data.

---

# `print()` vs `logging`

| Feature              | `print()` | `logging`                  |
| -------------------- | --------- | -------------------------- |
| Display messages     | ✅        | ✅                         |
| Save to file         | ❌        | ✅                         |
| Log levels           | ❌        | ✅                         |
| Timestamps           | ❌        | ✅                         |
| Module names         | ❌        | ✅                         |
| Line numbers         | ❌        | ✅                         |
| Exception tracebacks | ❌        | ✅ (`logging.exception()`) |
| Multiple outputs     | ❌        | ✅ (handlers)              |
| Production ready     | ❌        | ✅                         |

---

# Summary

| Topic                 | Description                                      |
| --------------------- | ------------------------------------------------ |
| `logging`             | Python's built-in logging framework              |
| `basicConfig()`       | Configures the logging system                    |
| Log Levels            | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`  |
| Logger                | Creates named loggers for modules                |
| Handler               | Sends logs to destinations (console, file, etc.) |
| Formatter             | Controls the appearance of log messages          |
| FileHandler           | Writes logs to a file                            |
| StreamHandler         | Writes logs to the terminal                      |
| `logging.exception()` | Logs an exception with its traceback             |
| `RotatingFileHandler` | Automatically rotates large log files            |
