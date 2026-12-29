# **FastAPI + PostgreSQL** setup.

## 1. The Engine

- **What it is:** The `Engine` is the starting point for any SQLAlchemy application. It brings together a **Pool** (which manages database connections) and a **Dialect** (which knows how to talk to your specific database).
- **How to create it:** You create an Engine using the `create_engine()` function.
- **Import statement:** `from sqlalchemy import create_engine`

## 2. Database URLs

- **The Format:** The first argument you pass to `create_engine()` is a URL string that tells SQLAlchemy exactly where and how to connect. The standard format is:
  `dialect[+driver]://user:password@host/dbname`
- **Examples:**
- **SQLite (Local file):** `create_engine('sqlite:///college.db')`
- **MySQL (Default driver):** `create_engine('mysql://user:pwd@localhost/college')`
- **MySQL (Specific driver - PyMySQL):** `create_engine('mysql+pymysql://user:pwd@localhost/college')`

## 3. The `echo` Flag

- **What it does:** If you pass `echo=True` into `create_engine()` (e.g., `create_engine('url', echo=True)`), SQLAlchemy will use Python's standard logging to print all the raw SQL statements it generates to your console.
- **Why use it:** It is incredibly helpful for debugging and learning what SQLAlchemy is doing behind the scenes.
- **How to turn it off:** Set `echo=None` (or `False`) to hide this verbose output.

## 4. Important Engine Methods

Once you have created your `Engine` object, it has several built-in methods you can use:

1. **`connect()`:** Returns a connection object that you can use to execute queries.
2. **`execute()`:** Directly executes a raw SQL statement.
3. **`begin()`:** Starts a **Transaction**. If the operations succeed, it automatically _commits_ the changes to the database. If there is an error, it automatically _rolls back_ to prevent data corruption.
4. **`dispose()`:** Closes and disposes of the connection pool used by the Engine.
5. **`driver()`:** Tells you the name of the driver being used (e.g., `pymysql`, `psycopg2`).
6. **`table_names()`:** Returns a list of every table currently existing in your database.
7. **`transaction()`:** Executes a specific function safely within a database transaction boundary.

---

## 5. Setup: FastAPI + PostgreSQL

Since we are using **FastAPI and PostgreSQL**, the concepts above still apply, but the implementation looks a bit more specific.

### The PostgreSQL Connection URL

To connect to PostgreSQL, your dialect is `postgresql`. The most common standard driver is `psycopg2`.
Your URL will look like this:

```python
SQLALCHEMY_DATABASE_URL = "postgresql://<username>:<password>@<host>/<dbname>"
# Example: "postgresql://postgres:mysecretpassword@localhost:5432/myapp_db"

```

_(Note: If you are building an async FastAPI app using async/await database calls, you would use the `asyncpg` driver: `postgresql+asyncpg://...`)_

### How `create_engine` fits into FastAPI

In a FastAPI project, you don't want to create a new Engine every time a user visits a webpage. Instead, you create the Engine **once** (usually in a file called `database.py`) and share it.

Here is how you apply the documentation you just read into a real FastAPI `database.py` file:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 1. Define your PostgreSQL URL
SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost/mydatabase"

# 2. Create the Engine
# We set echo=True so you can see the SQL generated in your FastAPI terminal
engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True)

```

### Handling Connections in FastAPI (Dependency Injection)

The documentation mentions the `connect()` and `dispose()` methods. FastAPI handles this elegantly using **Dependency Injection**.

Instead of manually calling `engine.connect()`, you write a function that yields a database session when a web request starts, and closes it when the request is done:

```python
# This goes in your dependencies or database.py file
def get_db():
    db = SessionLocal() # Creates the connection
    try:
        yield db        # Gives the connection to your FastAPI route
    finally:
        db.close()      # Safely closes the connection after the web request is finished

```

### Summary for your stack:

1. **Dialect:** Use `postgresql`.
2. **Engine:** Create it **once** globally at the start of your FastAPI app.
3. **Connection Management:** Don't use `engine.connect()` manually in your routes. Use FastAPI's `Depends(get_db)` to let FastAPI open and close the PostgreSQL connections safely for you.
