# FastAPI - Query Parameter Models

## 1. What are Query Parameter Models?

Normally, you might have several query parameters like:

```text
/items/?limit=10&offset=20&order_by=created_at&tags=python&tags=fastapi
```

If these parameters are related to each other, FastAPI lets you put them into a **Pydantic model**.

For example:

```python
class FilterParams(BaseModel):
    limit: int
    offset: int
    order_by: str
    tags: list[str]
```

Then FastAPI can use this model to handle all those query parameters together.

### Why is this useful?

There are **two main benefits**:

1. **Reusability**
   You can use the same Pydantic model in multiple endpoints.

2. **Validation + metadata in one place**
   You can define rules for all your query parameters inside the model.

> **Important:** Query Parameter Models are supported since **FastAPI 0.115.0**.

---

# 2. Query Parameters with a Pydantic Model

This is the main idea of the documentation.

You first create a Pydantic model containing the query parameters:

```python
from typing import Annotated, Literal

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

app = FastAPI()


class FilterParams(BaseModel):
    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
    order_by: Literal["created_at", "updated_at"] = "created_at"
    tags: list[str] = []


@app.get("/items/")
async def read_items(filter_query: Annotated[FilterParams, Query()]):
    return filter_query
```

Let's break this down.

---

## 2.1 `FilterParams` is your query parameter model

```python
class FilterParams(BaseModel):
```

You're creating a normal **Pydantic model**.

The model contains all the query parameters related to filtering items.

---

## 2.2 `limit`

```python
limit: int = Field(100, gt=0, le=100)
```

This means:

- `limit` must be an integer.
- Default value = `100`
- `gt=0` → must be **greater than 0**
- `le=100` → must be **less than or equal to 100**

So:

```text
limit=50    ✅
limit=100   ✅
limit=0     ❌
limit=-5    ❌
limit=101   ❌
```

In other words:

```text
1 ≤ limit ≤ 100
```

---

## 2.3 `offset`

```python
offset: int = Field(0, ge=0)
```

This means:

- `offset` must be an integer.
- Default value = `0`
- `ge=0` → must be **greater than or equal to 0**

So:

```text
offset=0     ✅
offset=20    ✅
offset=-1     ❌
```

---

## 2.4 `order_by`

```python
order_by: Literal["created_at", "updated_at"] = "created_at"
```

This restricts the allowed values.

`order_by` can only be:

```text
created_at
```

or

```text
updated_at
```

Its default is:

```text
created_at
```

So:

```text
?order_by=created_at   ✅
?order_by=updated_at   ✅
?order_by=name         ❌
```

`Literal` is basically saying:

> "Only these specific values are allowed."

---

## 2.5 `tags`

```python
tags: list[str] = []
```

This means `tags` is a **list of strings**.

For example, a request can contain:

```text
?tags=python&tags=fastapi
```

FastAPI will turn that into something like:

```python
["python", "fastapi"]
```

---

# 3. Using the Model in the Endpoint

Now look at:

```python
@app.get("/items/")
async def read_items(
    filter_query: Annotated[FilterParams, Query()]
):
    return filter_query
```

The important part is:

```python
Annotated[FilterParams, Query()]
```

This tells FastAPI:

> "Take the query parameters from the URL and put them into the `FilterParams` Pydantic model."

So if the client sends:

```text
/items/?limit=10&offset=20&order_by=updated_at&tags=python&tags=fastapi
```

FastAPI extracts those values and creates approximately:

```python
FilterParams(
    limit=10,
    offset=20,
    order_by="updated_at",
    tags=["python", "fastapi"]
)
```

Then your endpoint receives that model as:

```python
filter_query
```

So:

```python
return filter_query
```

returns the validated Pydantic model data.

### The big picture

Instead of doing this:

```python
async def read_items(
    limit: int,
    offset: int,
    order_by: str,
    tags: list[str]
):
```

you can group them together:

```python
async def read_items(
    filter_query: Annotated[FilterParams, Query()]
):
```

That's the main purpose of **Query Parameter Models**.

---

# 4. What FastAPI Does Automatically

You don't manually read each query parameter.

FastAPI does the work:

```text
URL query parameters
        ↓
FastAPI extracts them
        ↓
Pydantic validates them
        ↓
FilterParams object is created
        ↓
Your endpoint receives it
```

For example:

```text
/items/?limit=10&offset=5&order_by=created_at
```

becomes a `FilterParams` object:

```python
FilterParams(
    limit=10,
    offset=5,
    order_by="created_at"
)
```

So the important sentence from the documentation is:

> FastAPI extracts the data for each field from the query parameters and gives you the Pydantic model you defined.

---

# 5. Check the Docs

FastAPI automatically includes these query parameters in its interactive API documentation.

You can open:

```text
/docs
```

For example, if your application is running at:

```text
http://127.0.0.1:8000
```

you can visit:

```text
http://127.0.0.1:8000/docs
```

There you'll see the query parameters such as:

- `limit`
- `offset`
- `order_by`
- `tags`

You can enter values directly in the Swagger UI and test the endpoint.

### Why this matters

You don't have to manually document these parameters.

FastAPI + Pydantic provide the information needed for the API docs.

---

# 6. Forbid Extra Query Parameters

By default, your model defines the parameters you expect, but there are situations where you may want to be **strict**.

For example, suppose your API accepts:

```text
limit
offset
order_by
tags
```

But someone sends:

```text
/items/?limit=10&tool=plumbus
```

Here:

```text
tool
```

is an extra query parameter.

You can tell Pydantic:

> "Don't allow any query parameters that aren't part of my model."

You do this with:

```python
model_config = {"extra": "forbid"}
```

So the model becomes:

```python
class FilterParams(BaseModel):
    model_config = {"extra": "forbid"}

    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
    order_by: Literal["created_at", "updated_at"] = "created_at"
    tags: list[str] = []
```

The important line is:

```python
model_config = {"extra": "forbid"}
```

---

# 7. What Does `extra="forbid"` Actually Do?

It means:

> **Only accept the fields defined in the Pydantic model.**

Your model defines:

```text
limit
offset
order_by
tags
```

So these are allowed.

But:

```text
tool
foo
abc
something_else
```

are not allowed.

---

# 8. Example of an Extra Parameter

Suppose the client sends:

```text
https://example.com/items/?limit=10&tool=plumbus
```

The model knows about:

```text
limit
offset
order_by
tags
```

But it doesn't know about:

```text
tool
```

Because you used:

```python
model_config = {"extra": "forbid"}
```

FastAPI/Pydantic rejects the request.

The client gets an error similar to:

```json
{
  "detail": [
    {
      "type": "extra_forbidden",
      "loc": ["query", "tool"],
      "msg": "Extra inputs are not permitted",
      "input": "plumbus"
    }
  ]
}
```

The important parts are:

```text
"type": "extra_forbidden"
```

→ An extra parameter was provided.

```text
"loc": ["query", "tool"]
```

→ The problem is in the query parameter named `tool`.

```text
"msg": "Extra inputs are not permitted"
```

→ That parameter isn't allowed.

```text
"input": "plumbus"
```

→ The value that was provided was `plumbus`.

---

# 9. When Should You Use `extra="forbid"`?

It's for cases where you want a **strict API**.

Without it:

```text
?limit=10&tool=plumbus
```

can contain an unexpected parameter without being treated as an error.

With:

```python
model_config = {"extra": "forbid"}
```

the API says:

> "I only accept the parameters I've explicitly defined."

The documentation notes that this is useful in **some special cases** and probably isn't needed for most APIs.

---

# 10. Complete Example

Here's the complete version with strict validation:

```python
from typing import Annotated, Literal

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

app = FastAPI()


class FilterParams(BaseModel):
    model_config = {"extra": "forbid"}

    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
    order_by: Literal["created_at", "updated_at"] = "created_at"
    tags: list[str] = []


@app.get("/items/")
async def read_items(
    filter_query: Annotated[FilterParams, Query()]
):
    return filter_query
```

The flow is:

```text
Client
  │
  │ ?limit=10&offset=20&order_by=updated_at&tags=python
  ↓
FastAPI
  │
  │ Extract query parameters
  ↓
FilterParams
  │
  │ Validate values
  ↓
Your endpoint
  │
  ↓
filter_query
```

---

# 11. Final Summary

The entire topic can be reduced to **three ideas**:

### ① Group related query parameters into a Pydantic model

```python
class FilterParams(BaseModel):
    limit: int
    offset: int
    order_by: str
    tags: list[str]
```

This keeps related query parameters together and makes the model reusable.

### ② Tell FastAPI to get those values from the query string

```python
filter_query: Annotated[FilterParams, Query()]
```

FastAPI extracts the query parameters and creates the Pydantic model for you.

### ③ Optionally reject unknown parameters

```python
model_config = {"extra": "forbid"}
```

This makes the API strict and rejects parameters that aren't defined in the model.

---

## The core concept to remember

Think of it like this:

```text
Query parameters
       ↓
   Pydantic Model
       ↓
 Validation
       ↓
Your endpoint
```

So instead of managing many related query parameters individually, you can **bundle them into one validated Pydantic model**.

That is the whole purpose of **FastAPI Query Parameter Models**.
