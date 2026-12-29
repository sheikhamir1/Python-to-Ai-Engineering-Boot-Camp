# Classes as Dependencies In FastAPI

> **FastAPI can use a class as a dependency, not just a function.**

The documentation makes it look more complicated because it explains several variations.

---

# 1. First: what is a dependency?

Suppose many endpoints need the same query parameters:

```python
q: str | None = None
skip: int = 0
limit: int = 100
```

Instead of writing these parameters in every endpoint, we can put them in one place.

For example:

```python
async def common_parameters(
    q: str | None = None,
    skip: int = 0,
    limit: int = 100
):
    return {
        "q": q,
        "skip": skip,
        "limit": limit
    }
```

Then:

```python
@app.get("/items/")
async def read_items(
    commons: Annotated[dict, Depends(common_parameters)]
):
    return commons
```

Think of it like:

```text
Request
   ↓
FastAPI
   ↓
common_parameters()
   ↓
returns data
   ↓
commons
   ↓
read_items()
```

So when someone visits:

```text
/items/?q=phone&skip=10&limit=5
```

FastAPI essentially does:

```python
commons = common_parameters(
    q="phone",
    skip=10,
    limit=5
)
```

and then:

```python
read_items(commons)
```

---

# 2. Why does the documentation want a class?

The function returns a dictionary:

```python
{
    "q": "phone",
    "skip": 10,
    "limit": 5
}
```

The problem is that your editor doesn't know much about this dictionary.

If you write:

```python
commons["q"]
```

your editor can't easily know what keys exist.

But with a class:

```python
class CommonQueryParams:
    def __init__(
        self,
        q: str | None = None,
        skip: int = 0,
        limit: int = 100
    ):
        self.q = q
        self.skip = skip
        self.limit = limit
```

you now have:

```python
commons.q
commons.skip
commons.limit
```

Your editor understands these attributes much better.

---

# 3. But why can a class be a dependency?

This is the most important Python concept in this section.

Consider:

```python
class Cat:
    def __init__(self, name: str):
        self.name = name
```

Normally, you create a Cat like this:

```python
cat = Cat("Fluffy")
```

Notice something interesting:

```python
Cat("Fluffy")
```

looks like you're **calling** `Cat`.

That's because a class is callable.

In Python, a "callable" basically means:

> Something that you can put `()` after to execute/call it.

For example:

```python
hello()
```

A function is callable.

And:

```python
Cat("Fluffy")
```

A class is also callable.

So FastAPI doesn't really care:

> "Is this dependency a function?"

It cares:

> **"Can I call this thing?"**

If yes, FastAPI can potentially use it as a dependency.

---

# 4. FastAPI can call the class

Look at this class:

```python
class CommonQueryParams:
    def __init__(
        self,
        q: str | None = None,
        skip: int = 0,
        limit: int = 100
    ):
        self.q = q
        self.skip = skip
        self.limit = limit
```

FastAPI sees the `__init__` parameters:

```python
q
skip
limit
```

So FastAPI understands:

```text
q     → query parameter
skip  → query parameter
limit → query parameter
```

Then FastAPI creates the class instance for you.

Conceptually:

```python
commons = CommonQueryParams(
    q="phone",
    skip=10,
    limit=5
)
```

Then your endpoint receives that object:

```python
async def read_items(commons):
```

So:

```text
HTTP request
     ↓
q, skip, limit
     ↓
CommonQueryParams(...)
     ↓
CommonQueryParams object
     ↓
commons
     ↓
read_items()
```

---

# 5. This is the important code

Here's the example again, but let's focus on one line:

```python
class CommonQueryParams:
    def __init__(
        self,
        q: str | None = None,
        skip: int = 0,
        limit: int = 100
    ):
        self.q = q
        self.skip = skip
        self.limit = limit


@app.get("/items/")
async def read_items(
    commons: Annotated[
        CommonQueryParams,
        Depends(CommonQueryParams)
    ]
):
    ...
```

This part:

```python
Depends(CommonQueryParams)
```

tells FastAPI:

> "Use `CommonQueryParams` as my dependency."

FastAPI will essentially do:

```python
CommonQueryParams(
    q=...,
    skip=...,
    limit=...
)
```

and give the resulting object to:

```python
commons
```

---

# 6. What is `__init__` doing?

This is normal Python, not really a FastAPI thing.

When you write:

```python
class CommonQueryParams:
    def __init__(self, q=None, skip=0, limit=100):
        self.q = q
        self.skip = skip
        self.limit = limit
```

and then:

```python
obj = CommonQueryParams(
    q="hello",
    skip=10,
    limit=20
)
```

Python creates an object and stores:

```text
obj.q     → "hello"
obj.skip  → 10
obj.limit → 20
```

Therefore you can do:

```python
obj.q
obj.skip
obj.limit
```

FastAPI is basically doing this object creation automatically for you.

---

# 7. Why is this better than the dictionary?

### Dictionary version

You get:

```python
commons["q"]
commons["skip"]
commons["limit"]
```

### Class version

You get:

```python
commons.q
commons.skip
commons.limit
```

The second version is nicer because your editor knows that `commons` is a `CommonQueryParams`.

For example, when you type:

```python
commons.
```

your editor can suggest:

```text
q
skip
limit
```

That's one of the main reasons the documentation prefers the class approach here.

---

# 8. The confusing part: why is `CommonQueryParams` written twice?

This:

```python
commons: Annotated[
    CommonQueryParams,
    Depends(CommonQueryParams)
]
```

looks weird.

There are actually **two different jobs** happening.

### First `CommonQueryParams`

```python
commons: Annotated[CommonQueryParams, ...]
```

This tells **Python/type checkers/your editor**:

> "`commons` will be a `CommonQueryParams` object."

It's mainly useful for your editor and type checking.

---

### Second `CommonQueryParams`

```python
Depends(CommonQueryParams)
```

This tells **FastAPI**:

> "This is the thing you should call to create the dependency."

So you can remember:

```python
commons: Annotated[
    TYPE_OF_RESULT,
    Depends(THING_FASTAPI_SHOULD_CALL)
]
```

In this example:

```python
commons: Annotated[
    CommonQueryParams,          # what commons will contain
    Depends(CommonQueryParams)  # what FastAPI calls
]
```

They happen to be the same class, but they have different purposes.

---

# 9. Why does the documentation say the first one isn't important to FastAPI?

This:

```python
Annotated[CommonQueryParams, Depends(CommonQueryParams)]
```

has two pieces.

The important piece for FastAPI's dependency system is:

```python
Depends(CommonQueryParams)
```

That's what tells FastAPI what to call.

The first:

```python
CommonQueryParams
```

is primarily useful for Python's type system and your editor.

That's why this technically works:

```python
commons: Annotated[Any, Depends(CommonQueryParams)]
```

But **don't use `Any` here unless you have a reason**.

This is better:

```python
commons: Annotated[
    CommonQueryParams,
    Depends(CommonQueryParams)
]
```

because your editor knows exactly what `commons` is.

---

# 10. Now the shortcut

Here's where FastAPI tries to save you from repeating yourself.

Normally:

```python
commons: Annotated[
    CommonQueryParams,
    Depends(CommonQueryParams)
]
```

Notice:

```text
CommonQueryParams
                ↑
             repeated
```

FastAPI says:

> "Since you've already told me that `commons` is a `CommonQueryParams`, I can figure out that you want to use that class."

So you can write:

```python
commons: Annotated[
    CommonQueryParams,
    Depends()
]
```

That's the shortcut.

---

# 11. Compare the three versions

### Version 1 — dependency function

```python
async def common_parameters(
    q: str | None = None,
    skip: int = 0,
    limit: int = 100
):
    return {
        "q": q,
        "skip": skip,
        "limit": limit
    }


async def read_items(
    commons: Annotated[dict, Depends(common_parameters)]
):
    ...
```

Here FastAPI calls:

```python
common_parameters(...)
```

---

### Version 2 — class dependency

```python
class CommonQueryParams:
    def __init__(
        self,
        q: str | None = None,
        skip: int = 0,
        limit: int = 100
    ):
        self.q = q
        self.skip = skip
        self.limit = limit


async def read_items(
    commons: Annotated[
        CommonQueryParams,
        Depends(CommonQueryParams)
    ]
):
    ...
```

Here FastAPI calls:

```python
CommonQueryParams(...)
```

---

### Version 3 — shortcut

```python
async def read_items(
    commons: Annotated[
        CommonQueryParams,
        Depends()
    ]
):
    ...
```

This means essentially:

```text
commons should be a CommonQueryParams
              +
use that class as the dependency
```

---

# 12. What happens when a request arrives?

Suppose the user sends:

```text
GET /items/?q=phone&skip=10&limit=5
```

Your code:

```python
class CommonQueryParams:
    def __init__(
        self,
        q: str | None = None,
        skip: int = 0,
        limit: int = 100
    ):
        self.q = q
        self.skip = skip
        self.limit = limit
```

and:

```python
@app.get("/items/")
async def read_items(
    commons: Annotated[CommonQueryParams, Depends()]
):
    ...
```

FastAPI sees the request.

### Step 1

It looks at `CommonQueryParams.__init__()`:

```python
q
skip
limit
```

### Step 2

It gets the values from the request:

```text
q = "phone"
skip = 10
limit = 5
```

### Step 3

FastAPI creates:

```python
CommonQueryParams(
    q="phone",
    skip=10,
    limit=5
)
```

### Step 4

That object becomes:

```python
commons
```

### Step 5

Your endpoint can do:

```python
commons.q
commons.skip
commons.limit
```

So you can imagine FastAPI doing something roughly like:

```python
commons = CommonQueryParams(
    q="phone",
    skip=10,
    limit=5
)

read_items(commons)
```

That's the entire idea.

---

# 13. What does FastAPI do automatically?

This is another important part of the documentation.

Because these parameters have type hints:

```python
q: str | None = None
skip: int = 0
limit: int = 100
```

FastAPI can:

- get them from the query string
- convert their types
- validate them
- show them in Swagger/OpenAPI documentation

For example:

```text
/items/?q=phone&skip=10&limit=5
```

The URL gives FastAPI strings, but FastAPI can convert:

```text
"10" → 10
"5"  → 5
```

because you said:

```python
skip: int
limit: int
```

---

# 14. One thing I want you to remember

Don't get overwhelmed by this:

```python
Annotated[
    CommonQueryParams,
    Depends(CommonQueryParams)
]
```

For now, remember it like this:

```text
Annotated[
    WHAT I WILL RECEIVE,
    HOW FASTAPI GETS IT
]
```

So:

```python
Annotated[
    CommonQueryParams,
    Depends(CommonQueryParams)
]
```

means:

```text
I will receive a CommonQueryParams object
                 ↓
FastAPI gets it by calling CommonQueryParams
```

And the shortcut:

```python
Annotated[CommonQueryParams, Depends()]
```

means approximately:

```text
I will receive a CommonQueryParams object
                 ↓
FastAPI, figure out the dependency from the type
```

---

# 15. The big picture

You started with:

```python
def common_parameters(...):
    return {"q": q, "skip": skip, "limit": limit}
```

Then:

```text
FastAPI
   ↓
calls function
   ↓
returns dict
   ↓
commons
```

Now you use:

```python
class CommonQueryParams:
    ...
```

and:

```python
commons: Annotated[CommonQueryParams, Depends()]
```

Now:

```text
FastAPI
   ↓
looks at __init__()
   ↓
gets q, skip, limit from request
   ↓
creates CommonQueryParams object
   ↓
commons
```

So the **core lesson** of this entire documentation section is:

> **A FastAPI dependency doesn't have to be a function. A class is also callable, so FastAPI can call the class, create an object from it, and inject that object into your endpoint.**

And the syntax I'd recommend you learn first is:

```python
from typing import Annotated
from fastapi import Depends

class CommonQueryParams:
    def __init__(
        self,
        q: str | None = None,
        skip: int = 0,
        limit: int = 100
    ):
        self.q = q
        self.skip = skip
        self.limit = limit


@app.get("/items/")
async def read_items(
    commons: Annotated[CommonQueryParams, Depends()]
):
    return {
        "q": commons.q,
        "skip": commons.skip,
        "limit": commons.limit
    }
```

**If you're learning FastAPI, the three things I'd make sure you understand from this section are:**

1. **Dependency = something FastAPI can call.**
2. **A class is callable, so a class can be a dependency.**
3. **`Depends()` tells FastAPI to create/provide the dependency for your endpoint.**

Once those three ideas are clear, the rest of this documentation becomes much easier.
