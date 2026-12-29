# FastAPI - Setup Bigger Applications Multiple Files

## 1. What is this chapter about?

When your FastAPI application becomes bigger, putting everything in one `main.py` file becomes difficult to manage.

FastAPI gives you a way to **split your application into multiple Python files and folders**, while still keeping everything as **one FastAPI application**.

Think of it like this:

```text
Small project:
main.py
  ├── users
  ├── items
  ├── admin
  └── dependencies

Large project:
app/
├── main.py
├── dependencies.py
├── routers/
│   ├── users.py
│   └── items.py
└── internal/
    └── admin.py
```

### The main idea

You separate your API into logical sections:

- `users.py` → user-related endpoints
- `items.py` → item-related endpoints
- `admin.py` → admin endpoints
- `dependencies.py` → reusable dependencies
- `main.py` → brings everything together

FastAPI's `APIRouter` is the main tool that makes this possible.

> If you know Flask, `APIRouter` is roughly similar to Flask's **Blueprints**.

**END OF SECTION 1**

---

# 2. Example Project Structure

The documentation uses this structure:

```text
.
└── app
    ├── __init__.py
    ├── main.py
    ├── dependencies.py
    │
    ├── routers
    │   ├── __init__.py
    │   ├── items.py
    │   └── users.py
    │
    └── internal
        ├── __init__.py
        └── admin.py
```

Let's understand what each thing means.

### `app/`

This is the main Python package.

Because it contains:

```text
__init__.py
```

Python recognizes `app` as a **package**.

---

### `app/main.py`

This is a Python **module**.

Its full module name is:

```python
app.main
```

---

### `app/dependencies.py`

Another Python module:

```python
app.dependencies
```

This file contains reusable dependencies.

---

### `app/routers/`

Because it has its own `__init__.py`, it is a **subpackage**:

```text
app.routers
```

---

### `app/routers/users.py`

This is a submodule:

```text
app.routers.users
```

---

### `app/routers/items.py`

Another submodule:

```text
app.routers.items
```

---

### `app/internal/`

Another Python subpackage:

```text
app.internal
```

---

### `app/internal/admin.py`

Another submodule:

```text
app.internal.admin
```

### Why are there so many `__init__.py` files?

They tell Python:

> "Treat this directory as a Python package."

They also make imports between these files possible.

For example:

```python
from app.routers import items
```

means:

> From the `app.routers` package, import the `items` module.

**END OF SECTION 2**

---

# 3. `APIRouter`

Now we get to the most important concept.

Suppose you have many user-related endpoints:

```text
GET /users/
GET /users/me
GET /users/{username}
```

Instead of putting these in `main.py`, you can put them in:

```text
app/routers/users.py
```

Then create an `APIRouter`.

```python
from fastapi import APIRouter

router = APIRouter()
```

Then use it just like you normally use `FastAPI`:

```python
@router.get("/users/")
async def read_users():
    return [{"username": "Rick"}, {"username": "Morty"}]
```

Another:

```python
@router.get("/users/me")
async def read_user_me():
    return {"username": "fakecurrentuser"}
```

And:

```python
@router.get("/users/{username}")
async def read_user(username: str):
    return {"username": username}
```

### Simple way to understand `APIRouter`

Think of:

```python
APIRouter()
```

as a **mini FastAPI application**.

It supports things like:

- path operations
- parameters
- responses
- dependencies
- tags
- etc.

But it is **not the main application**.

Later, you connect it to the main application with:

```python
app.include_router(router)
```

### Important

The variable doesn't have to be called `router`.

You could write:

```python
user_router = APIRouter()
```

But `router` is a common convention.

**END OF SECTION 3**

---

# 4. Dependencies

Sometimes multiple parts of your application need the same dependency.

Instead of defining that dependency repeatedly, put it in:

```text
app/dependencies.py
```

Example:

```python
from typing import Annotated

from fastapi import Header, HTTPException


async def get_token_header(x_token: Annotated[str, Header()]):
    if x_token != "fake-super-secret-token":
        raise HTTPException(
            status_code=400,
            detail="X-Token header invalid"
        )


async def get_query_token(token: str):
    if token != "jessica":
        raise HTTPException(
            status_code=400,
            detail="No Jessica token provided"
        )
```

There are two dependencies here.

### `get_token_header()`

It checks an HTTP header:

```text
X-Token
```

If it isn't:

```text
fake-super-secret-token
```

the request gets:

```text
400
```

---

### `get_query_token()`

It checks a query parameter:

```text
?token=jessica
```

If the token isn't `jessica`, it returns a `400` error.

### Why put dependencies in their own file?

Because multiple routers can reuse them.

Instead of:

```text
users.py → dependency code
items.py → same dependency code
admin.py → same dependency code
```

you have:

```text
dependencies.py
      ↓
users.py
items.py
admin.py
```

### Important

The documentation uses a fake token only to demonstrate dependencies.

For real authentication/authorization, FastAPI recommends its **Security utilities**.

**END OF SECTION 4**

---

# 5. Another `APIRouter`: Items

Now create:

```text
app/routers/items.py
```

Suppose it has:

```text
GET /items/
GET /items/{item_id}
PUT /items/{item_id}
```

All these endpoints have things in common:

- prefix = `/items`
- tag = `"items"`
- a common `X-Token` dependency
- common `404` response documentation

Instead of repeating these on every endpoint, put them on the router itself.

```python
router = APIRouter(
    prefix="/items",
    tags=["items"],
    dependencies=[Depends(get_token_header)],
    responses={404: {"description": "Not found"}},
)
```

Now:

```python
@router.get("/")
async def read_items():
    ...
```

becomes:

```text
/items/
```

And:

```python
@router.get("/{item_id}")
async def read_item(item_id: str):
    ...
```

becomes:

```text
/items/{item_id}
```

---

## 5.1 `prefix`

```python
prefix="/items"
```

means:

> Add `/items` to every route in this router.

So:

```python
@router.get("/")
```

becomes:

```text
/items/
```

And:

```python
@router.get("/{item_id}")
```

becomes:

```text
/items/{item_id}
```

### Important rule

The prefix **must not end with `/`**.

Correct:

```python
prefix="/items"
```

Not:

```python
prefix="/items/"
```

because the route itself starts with `/`.

---

## 5.2 `tags`

```python
tags=["items"]
```

applies the `"items"` tag to every endpoint in the router.

Tags are especially useful in FastAPI's automatic API documentation.

So Swagger UI can group the endpoints under:

```text
items
```

---

## 5.3 `responses`

```python
responses={
    404: {"description": "Not found"}
}
```

adds a common documented response to all routes in that router.

So every item endpoint gets the documented `404` response.

---

## 5.4 `dependencies`

```python
dependencies=[
    Depends(get_token_header)
]
```

means:

> Run `get_token_header` for every request going to this router.

Therefore, all item endpoints require the `X-Token` check.

This is useful when you want something like:

> "Every endpoint in this group requires authentication."

Instead of writing:

```python
@router.get("/", dependencies=[Depends(...)])
@router.get("/{id}", dependencies=[Depends(...)])
@router.put("/{id}", dependencies=[Depends(...)])
```

you put it once on the router.

### Important

A router-level dependency does **not** pass a value into your endpoint function.

It is executed/solved, but its return value isn't given to the path operation function.

---

# 6. Dependency Execution Order

This is an important detail.

Suppose you have dependencies at different levels.

FastAPI processes them in this order:

```text
1. Router dependencies
        ↓
2. Path-operation decorator dependencies
        ↓
3. Normal parameter dependencies
```

So if you have:

```python
router = APIRouter(
    dependencies=[Depends(router_dependency)]
)
```

and:

```python
@router.get(
    "/",
    dependencies=[Depends(operation_dependency)]
)
```

and then:

```python
async def endpoint(
    value: Annotated[str, Depends(parameter_dependency)]
):
```

the rough order is:

```text
router_dependency
       ↓
operation_dependency
       ↓
parameter_dependency
       ↓
endpoint
```

You can also use `Security` dependencies with scopes.

**END OF SECTION 5**

---

# 7. Relative Imports

Inside:

```text
app/routers/items.py
```

we need to import:

```python
get_token_header
```

from:

```text
app/dependencies.py
```

So we write:

```python
from ..dependencies import get_token_header
```

Why two dots?

Let's understand it.

---

## 7.1 One dot: `.`

Suppose you write:

```python
from .dependencies import get_token_header
```

The single dot means:

> Start from the current package.

Current package:

```text
app/routers/
```

So Python looks for:

```text
app/routers/dependencies.py
```

But that file doesn't exist.

Therefore, this isn't what we want.

---

## 7.2 Two dots: `..`

```python
from ..dependencies import get_token_header
```

The two dots mean:

> Go to the parent package.

We're currently here:

```text
app/
└── routers/
    └── items.py
```

`..` takes us from:

```text
app/routers/
```

to:

```text
app/
```

Then:

```python
dependencies
```

means:

```text
app/dependencies.py
```

So:

```python
from ..dependencies import get_token_header
```

means:

> Go up one package, find `dependencies.py`, and import `get_token_header`.

---

## 7.3 Three dots: `...`

```python
from ...dependencies import get_token_header
```

means:

> Go up two package levels.

But our structure doesn't have another parent package above `app`.

So this would cause an import error in this example.

### Easy rule

From:

```text
app/routers/items.py
```

```text
.    → app/routers/
..   → app/
...  → above app/
```

**END OF SECTION 7**

---

# 8. Router-Level Settings + Endpoint-Level Settings

Router-level settings don't prevent you from adding additional settings to individual endpoints.

For example:

```python
router = APIRouter(
    prefix="/items",
    tags=["items"],
    dependencies=[Depends(get_token_header)],
    responses={404: {"description": "Not found"}},
)
```

Then:

```python
@router.put(
    "/{item_id}",
    tags=["custom"],
    responses={
        403: {"description": "Operation forbidden"}
    },
)
```

This endpoint gets **both** router-level and endpoint-level settings.

### Tags

Router:

```python
tags=["items"]
```

Endpoint:

```python
tags=["custom"]
```

Final tags:

```python
["items", "custom"]
```

### Responses

Router:

```python
404 → Not found
```

Endpoint:

```python
403 → Operation forbidden
```

Final documented responses contain both:

```text
404
403
```

So the settings are **combined**, not replaced.

**END OF SECTION 8**

---

# 9. The Main `FastAPI` Application

Now we reach:

```text
app/main.py
```

This is the file that **connects everything together**.

Most of your actual API logic now lives in separate modules.

Therefore `main.py` can stay relatively small.

Example:

```python
from fastapi import Depends, FastAPI

from .dependencies import get_query_token, get_token_header
from .internal import admin
from .routers import items, users

app = FastAPI(
    dependencies=[Depends(get_query_token)]
)
```

Then you include your routers.

```python
app.include_router(users.router)
app.include_router(items.router)
```

And finally you can still have normal routes directly in `main.py`:

```python
@app.get("/")
async def root():
    return {"message": "Hello Bigger Applications!"}
```

### Main idea

Think:

```text
main.py
   │
   ├── users.router
   ├── items.router
   ├── admin.router
   │
   └── / route
```

`main.py` is the **assembly point**.

**END OF SECTION 9**

---

# 10. Importing the Routers

In `main.py`:

```python
from .routers import items, users
```

This is a **relative import**.

The single dot means:

> Start from the `app` package.

Then:

```text
routers
```

means:

```text
app/routers/
```

Then:

```text
items
users
```

means:

```text
app/routers/items.py
app/routers/users.py
```

So:

```python
from .routers import items, users
```

gives us access to:

```python
items.router
users.router
```

---

## Relative vs absolute import

You could also write:

```python
from app.routers import items, users
```

That's an **absolute import**.

Whereas:

```python
from .routers import items, users
```

is a **relative import**.

Both can work here.

**END OF SECTION 10**

---

# 11. Avoiding Name Collisions

This is an easy thing to miss.

Both files have:

```python
router = APIRouter()
```

So if you did:

```python
from .routers.items import router
from .routers.users import router
```

you would have a problem.

The second import would replace the first `router`.

Conceptually:

```text
router = items.router

router = users.router
```

Now the `items` router is no longer available through that name.

### Better approach

Import the modules:

```python
from .routers import items, users
```

Then:

```python
items.router
users.router
```

Now there is no collision.

**END OF SECTION 11**

---

# 12. `app.include_router()`

This is one of the most important lines in a multi-file FastAPI application.

```python
app.include_router(users.router)
```

means:

> Take all routes defined inside `users.router` and add them to the main FastAPI application.

Similarly:

```python
app.include_router(items.router)
```

adds all item routes.

So:

```text
users.py
   ↓
users.router
   ↓
app.include_router(users.router)
   ↓
main FastAPI app
```

And:

```text
items.py
   ↓
items.router
   ↓
app.include_router(items.router)
   ↓
main FastAPI app
```

### What happens to the routes?

The routes become part of the main application.

For example:

```python
@router.get("/")
```

inside an items router with:

```python
prefix="/items"
```

becomes:

```text
/items/
```

in the main application.

### Performance

Including routers doesn't add significant request-time overhead.

FastAPI is designed so router inclusion is lightweight.

**END OF SECTION 12**

---

# 13. Including a Router With Extra Settings

You can also configure a router **when you include it**.

This is useful when you don't control the original router.

Example:

```python
app.include_router(
    admin.router,
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(get_token_header)],
    responses={
        418: {"description": "I'm a teapot"}
    },
)
```

This means:

> Include `admin.router`, but apply these settings to it in this application.

The admin router itself could simply be:

```python
router = APIRouter()

@router.post("/")
async def update_admin():
    return {"message": "Admin getting schwifty"}
```

You don't need to modify it.

---

## What does the included router receive?

Because of:

```python
prefix="/admin"
```

its route becomes:

```text
/admin/
```

Because of:

```python
tags=["admin"]
```

it gets the `admin` tag.

Because of:

```python
dependencies=[Depends(get_token_header)]
```

the token dependency applies.

Because of:

```python
responses={418: ...}
```

the `418` response is added to the documentation.

### Why is this useful?

Imagine the `admin.py` file belongs to your organization and is shared between many projects.

You don't want to modify:

```text
admin.py
```

for every project.

Instead, each project can configure the router differently when including it.

For example:

```text
Project A
admin.router
    ↓
/admin
authentication A

Project B
admin.router
    ↓
/management
authentication B
```

Same router, different configuration.

**END OF SECTION 13**

---

# 14. Global Dependencies

You can also add dependencies to the entire FastAPI application.

Example:

```python
app = FastAPI(
    dependencies=[Depends(get_query_token)]
)
```

This means the dependency applies globally.

So conceptually:

```text
FastAPI application
       │
       ├── global dependency
       │
       ├── users router
       │      └── router dependencies
       │
       ├── items router
       │      └── router dependencies
       │
       └── admin router
              └── router dependencies
```

Dependencies can therefore exist at different levels:

```text
Application
    ↓
Router
    ↓
Path operation
    ↓
Parameter
```

They can be combined.

**END OF SECTION 14**

---

# 15. Directly Adding a Path Operation to `FastAPI`

Even in a multi-file application, you don't have to put **everything** inside routers.

You can still do:

```python
@app.get("/")
async def root():
    return {"message": "Hello Bigger Applications!"}
```

directly in `main.py`.

This works together with routes added through:

```python
app.include_router(...)
```

So you can have:

```text
main.py
   ├── direct routes
   │      └── /
   │
   ├── users.router
   │
   ├── items.router
   │
   └── admin.router
```

**END OF SECTION 15**

---

# 16. Very Technical: Routers Are Not "Mounted"

This is a deeper FastAPI detail.

When you do:

```python
app.include_router(router)
```

the router isn't like an isolated mini-application mounted somewhere else.

Instead, FastAPI keeps the router and its path operations active and combines their:

- prefixes
- dependencies
- tags
- responses
- other metadata

with the main application.

### Why?

One important reason is the **OpenAPI schema**.

FastAPI needs to see all the routes so it can generate:

```text
/docs
/openapi.json
```

correctly.

So you can think of `include_router()` as:

> "Add this router's routes to my application."

Not:

> "Mount a completely separate application."

**END OF SECTION 16**

---

# 17. `entrypoint` in `pyproject.toml`

Your FastAPI application lives here:

```text
app/main.py
```

And your FastAPI object is:

```python
app
```

So the full reference is:

```text
app.main:app
```

You can put this in `pyproject.toml`:

```toml
[tool.fastapi]
entrypoint = "app.main:app"
```

This tells FastAPI:

> The application object is called `app` and can be found in `app.main`.

It's equivalent to:

```python
from app.main import app
```

### Why is this useful?

Then you can simply run:

```bash
uv run fastapi dev
```

instead of repeatedly telling FastAPI where your application is.

Without the entrypoint, you could do:

```bash
uv run fastapi dev app/main.py
```

But then you need to remember the path.

The `entrypoint` also helps other tools discover your FastAPI application.

**END OF SECTION 17**

---

# 18. Check the Automatic API Documentation

Run:

```bash
uv run fastapi dev
```

FastAPI starts the development server.

Then open:

```text
http://127.0.0.1:8000/docs
```

The automatic documentation should contain routes from:

```text
users
items
admin
main
```

And FastAPI will use the correct:

- paths
- prefixes
- tags
- responses

So your separate files still appear as **one API** in the documentation.

**END OF SECTION 18**

---

# 19. Include the Same Router Multiple Times

You can include the same router more than once.

For example:

```python
app.include_router(
    router,
    prefix="/api/v1"
)

app.include_router(
    router,
    prefix="/api/latest"
)
```

Now the same endpoints can be available under:

```text
/api/v1/...
/api/latest/...
```

### Why would you do this?

One possible use case is API versioning.

For example:

```text
/api/v1/users
/api/latest/users
```

Both can use the same underlying router.

This is an **advanced feature** and you may not need it in most applications.

**END OF SECTION 19**

---

# 20. Include an `APIRouter` Inside Another `APIRouter`

Routers can also contain other routers.

For example:

```python
router.include_router(other_router)
```

So the structure can be:

```text
FastAPI app
    │
    └── router A
           │
           └── router B
                  │
                  └── endpoints
```

You can include `other_router` before or after including `router` in the FastAPI application.

FastAPI will still make those routes available for:

- routing
- OpenAPI documentation

Even routes added later can still become visible through the inclusion.

---

# 21. Don't Directly Modify `router.routes`

The documentation gives an important warning.

Avoid doing things like:

```python
router.routes = ...
```

or directly modifying:

```python
router.routes
```

after including a router.

Why?

Because FastAPI treats router inclusion as **live**.

The original router and its routes remain part of the routing system and OpenAPI generation.

Instead, use the normal APIs:

```python
@router.get(...)
@router.post(...)
```

and:

```python
router.include_router(...)
```

### Important mental model

Don't think of:

```python
router.routes
```

as:

> "A simple list containing all final endpoints."

It's a lower-level route tree that can contain:

- route definitions
- included routers

So use the documented APIs rather than manually manipulating the route tree.

**END OF SECTION 21**

---

# 22. The Complete Mental Model

This is the most important thing to take away from the whole chapter.

Imagine your application like this:

```text
                         FastAPI
                           │
                         main.py
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
     users.router     items.router     admin.router
          │                │                │
          ▼                ▼                ▼
     users.py          items.py          admin.py
```

`main.py` is the **central assembly point**.

Each router owns a particular area of your API.

---

## 23. What Each File Is Responsible For

### `main.py`

Responsible for:

- creating the `FastAPI` app
- importing routers
- including routers
- global configuration/dependencies
- small global/direct endpoints

---

### `routers/users.py`

Responsible for:

```text
/users/
```

and other user-related endpoints.

---

### `routers/items.py`

Responsible for:

```text
/items/
```

and:

```text
/items/{item_id}
```

---

### `internal/admin.py`

Responsible for admin endpoints.

It can be shared between applications.

---

### `dependencies.py`

Responsible for reusable dependency functions.

---

### `__init__.py`

Makes directories into Python packages and enables package/module imports.

**END OF SECTION 23**

---

# 24. The Most Important FastAPI Concepts From This Chapter

If you remember only these, you understand the chapter:

### 1. `APIRouter`

A way to group related endpoints.

```python
router = APIRouter()
```

---

### 2. `include_router()`

Connects a router to the main FastAPI application.

```python
app.include_router(router)
```

---

### 3. Router `prefix`

Adds a common URL prefix.

```python
APIRouter(prefix="/items")
```

Then:

```python
@router.get("/")
```

becomes:

```text
/items/
```

---

### 4. Router `tags`

Groups endpoints in the automatic documentation.

```python
tags=["items"]
```

---

### 5. Router `dependencies`

Applies a dependency to every endpoint in the router.

```python
dependencies=[Depends(get_token_header)]
```

---

### 6. Router `responses`

Adds common response documentation.

```python
responses={
    404: {"description": "Not found"}
}
```

---

### 7. `include_router()` can add settings

You can configure a router when including it:

```python
app.include_router(
    admin.router,
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(get_token_header)]
)
```

---

### 8. Settings can be combined

You can have:

```text
Global app settings
       +
Router settings
       +
Endpoint settings
       +
Parameter dependencies
```

---

### 9. Relative imports

```python
.   → current package
..  → parent package
... → parent of parent
```

---

### 10. `main.py` brings everything together

The overall pattern is:

```text
Separate files
      ↓
APIRouter
      ↓
include_router()
      ↓
Main FastAPI app
      ↓
One API
      ↓
One OpenAPI documentation
```

---

# 25. Final Project Structure

Putting everything together:

```text
app/
│
├── __init__.py
│
├── main.py
│
├── dependencies.py
│
├── routers/
│   ├── __init__.py
│   ├── users.py
│   └── items.py
│
└── internal/
    ├── __init__.py
    └── admin.py
```

And the relationship is:

```text
main.py
│
├── imports dependencies
│
├── imports users.router
│
├── imports items.router
│
├── imports admin.router
│
├── includes users.router
│
├── includes items.router
│
├── includes admin.router
│
└── defines any direct main-app routes
```

So the **core idea of "Bigger Applications — Multiple Files"** is:

> **Split your API into multiple routers/modules to keep the code organized, then use `app.include_router()` to combine everything into one FastAPI application.**

That's the entire architecture the chapter is teaching.
