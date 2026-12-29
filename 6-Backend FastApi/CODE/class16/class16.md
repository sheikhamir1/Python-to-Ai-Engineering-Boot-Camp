# What is Dependency Injection - FastApi

## The Core Concept: What is Dependency Injection?

Imagine you are a head chef in a busy kitchen. Your job is to cook the main dish (this is your **path operation function**, like `@app.get("/items/")`).

To cook the dish, you need ingredients prepared a certain way—like diced onions. Instead of stopping your cooking to chop onions yourself, you just shout: _"I need diced onions!"_

Your sous-chef (this is **FastAPI**) hears you, chops the onions, and hands them to you right when you need them.

In programming, **Dependency Injection** just means your code declares what it _needs_ to work (dependencies). The framework takes care of doing the heavy lifting to provide (inject) those needs into your code.

**Why is this so powerful?** It saves you from repeating code. You write the logic once, and FastAPI hands it to any route that asks for it. It's used everywhere for:

- Extracting shared logic (like pagination or filters).
- Sharing database connections.
- Enforcing security (checking if a user is logged in before they can view a page).

---

## How to Use It in 3 Simple Steps

### Step 1: Create the "Dependency"

First, we write the function that does the background work. This function looks and acts exactly like a normal FastAPI route, just without the `@app.get(...)` decorator at the top.

```python
# This is our "dependency" (the sous-chef)
async def common_parameters(q: str | None = None, skip: int = 0, limit: int = 100):
    # It expects some query parameters and returns a dictionary
    return {"q": q, "skip": skip, "limit": limit}

```

### Step 2: Inject it into your Route

Now, we tell our main route that it _depends_ on the function we just wrote. We do this using `Depends` and `Annotated`.

```python
from typing import Annotated
from fastapi import Depends, FastAPI

app = FastAPI()

@app.get("/items/")
async def read_items(commons: Annotated[dict, Depends(common_parameters)]):
    return commons

```

**Notice two critical rules here:**

1. **No parentheses:** We pass `common_parameters` to `Depends`, but we _don't call it_. You write `Depends(common_parameters)`, NOT `Depends(common_parameters())`. FastAPI is the one that calls it for you!
2. **Annotated:** This is the modern Python way to tell FastAPI what's going on. It basically translates to: _"The variable `commons` should be a dictionary, and you get its value by letting FastAPI run `common_parameters`."_

### Step 3: The Shortcut (Code Reusability)

If you have 20 different routes that all need these `common_parameters`, typing out `Annotated[dict, Depends(common_parameters)]` over and over gets annoying.

Because FastAPI uses standard Python, you can save that instruction into a variable (called a "type alias") and reuse it!

```python
# Store the dependency injection rule in a variable
CommonsDep = Annotated[dict, Depends(common_parameters)]

@app.get("/items/")
async def read_items(commons: CommonsDep):
    return commons

@app.get("/users/")
async def read_users(commons: CommonsDep):
    return commons

```

This reduces your work to just one word per route, but your code editor will still give you full autocomplete and error checking!

---

> **Key insight:** The main route function never executes until _every single dependency_ (and any sub-dependencies they rely on) has successfully completed and returned its data.

---

## The Superpowers of FastAPI Dependencies

The documentation highlights a few reasons why FastAPI's system is uniquely powerful compared to other frameworks:

- **Mix and Match Async:** You don't have to overthink `async def` vs. normal `def`. You can have an `async` dependency inside a normal `def` route, or vice versa. FastAPI is smart enough to figure it out automatically.
- **Zero "Registration":** You don't have to register complex "plugins" or classes in a separate file. You just pass a function to `Depends` and you're done.
- **Automatic Documentation:** When you write a dependency, FastAPI automatically reads its requirements (like the `q`, `skip`, and `limit` query parameters) and adds them directly to your Swagger UI / OpenAPI docs.
- **Dependency Trees:** Dependencies can have their own dependencies! You can build a hierarchical tree (e.g., a route depends on an `active_user`, which depends on a `current_user`, which depends on a database connection).
