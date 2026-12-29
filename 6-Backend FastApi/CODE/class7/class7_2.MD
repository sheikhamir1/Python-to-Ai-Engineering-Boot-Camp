# FastAPI - Body: Multiple Parameters

This section is about a very common question:

> **What happens when an API endpoint needs data from the URL path, query parameters, and request body at the same time?**

FastAPI can handle all of them together.

---

# 1. Mix `Path`, `Query`, and Body Parameters

You can freely combine:

- `Path` → values from the URL path
- `Query` → values from the URL query string
- Body → data sent inside the request body

FastAPI automatically knows where each value should come from.

For example:

```text
PUT /items/123?q=phone
```

with a JSON body:

```json
{
  "name": "iPhone",
  "description": "A phone",
  "price": 999
}
```

You can have all of these in one endpoint:

```python
from typing import Annotated

from fastapi import FastAPI, Path
from pydantic import BaseModel

app = FastAPI()


class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


@app.put("/items/{item_id}")
async def update_item(
    item_id: Annotated[int, Path(title="The ID of the item to get", ge=0, le=1000)],
    q: str | None = None,
    item: Item | None = None,
):
    results = {"item_id": item_id}

    if q:
        results.update({"q": q})

    if item:
        results.update({"item": item})

    return results
```

Let's understand where each parameter comes from.

### `item_id`

```python
item_id: Annotated[int, Path(...)]
```

Because `item_id` appears here:

```text
/items/{item_id}
```

FastAPI knows it is a **path parameter**.

For example:

```text
/items/123
```

gives:

```python
item_id = 123
```

And these validations apply:

```python
ge=0
le=1000
```

So:

```text
0       ✅
500     ✅
1000    ✅
-1      ❌
1001    ❌
```

---

### `q`

```python
q: str | None = None
```

This is a **query parameter**.

For example:

```text
/items/123?q=phone
```

gives:

```python
q = "phone"
```

But because it has:

```python
| None = None
```

it is optional.

So this is also valid:

```text
/items/123
```

In that case:

```python
q = None
```

---

### `item`

```python
item: Item | None = None
```

Because `Item` is a **Pydantic model**, FastAPI treats it as request body data.

So the body can be:

```json
{
  "name": "iPhone",
  "description": "A phone",
  "price": 999,
  "tax": 50
}
```

And FastAPI converts it into an `Item` object.

---

# 2. The Important Point: Body Can Be Optional

Look at:

```python
item: Item | None = None
```

The important part is:

```python
= None
```

This makes the body parameter **optional**.

So the endpoint can receive a body:

```json
{
  "name": "iPhone",
  "price": 999
}
```

or no body at all.

If no body is provided:

```python
item = None
```

### Remember

```python
item: Item
```

means:

> Body is required.

Whereas:

```python
item: Item | None = None
```

means:

> Body is optional.

---

# 3. `Annotated` vs Non-`Annotated`

The documentation also shows another syntax:

```python
item_id: int = Path(...)
```

instead of:

```python
item_id: Annotated[int, Path(...)]
```

Both can work.

FastAPI recommends:

> **Prefer the `Annotated` version if possible.**

So generally prefer:

```python
item_id: Annotated[int, Path(...)]
```

rather than:

```python
item_id: int = Path(...)
```

For modern FastAPI/Python code, you'll commonly see `Annotated`.

---

# 4. Multiple Body Parameters

Now we get to the main topic.

Previously, we had one body parameter:

```python
item: Item
```

But what if you need **two Pydantic models** in the request body?

For example:

```python
item: Item
user: User
```

You can do that.

Define two models:

```python
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


class User(BaseModel):
    username: str
    full_name: str | None = None
```

Then:

```python
@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item, user: User):
    results = {
        "item_id": item_id,
        "item": item,
        "user": user
    }
    return results
```

---

# 5. What Does the Request Body Look Like?

This is very important.

Because you have **two body parameters**:

```python
item: Item
user: User
```

FastAPI creates a JSON structure using their parameter names as keys.

So the request body must look like:

```json
{
  "item": {
    "name": "Foo",
    "description": "The pretender",
    "price": 42.0,
    "tax": 3.2
  },
  "user": {
    "username": "dave",
    "full_name": "Dave Grohl"
  }
}
```

Notice the structure:

```text
body
├── item
│   ├── name
│   ├── description
│   ├── price
│   └── tax
│
└── user
    ├── username
    └── full_name
```

The parameter names:

```python
item
user
```

become the JSON keys:

```json
"item"
"user"
```

---

# 6. Why Does FastAPI Do This?

You might wonder:

> "If `Item` was previously sent directly as the body, why is it now inside `item`?"

Because there are **multiple body parameters**.

If FastAPI received:

```json
{
  "name": "Foo",
  "username": "dave"
}
```

it wouldn't have a clear structure for separating:

```text
Item fields
```

from:

```text
User fields
```

So FastAPI uses the parameter names to organize the body:

```json
{
    "item": {...},
    "user": {...}
}
```

---

# 7. Automatic Conversion and Validation

You don't manually convert the JSON into Pydantic objects.

FastAPI does it automatically.

The client sends:

```json
{
  "item": {
    "name": "Foo",
    "price": 42.0
  },
  "user": {
    "username": "dave"
  }
}
```

FastAPI converts it into:

```python
item = Item(...)
user = User(...)
```

Then Pydantic validates the data.

So the flow is:

```text
JSON request
     ↓
FastAPI
     ↓
Extract "item" and "user"
     ↓
Pydantic validation
     ↓
Item object + User object
     ↓
Your function
```

FastAPI also uses this structure when generating:

- OpenAPI schema
- Interactive API documentation

So your `/docs` documentation will understand the correct body structure automatically.

---

# 8. Singular Values in the Body

Now comes an important concept.

Suppose you already have:

```python
item: Item
user: User
```

But you also want:

```python
importance: int
```

You might write:

```python
importance: int
```

But there's a problem.

A simple/singular value like:

```python
int
str
float
bool
```

is normally interpreted by FastAPI as a **query parameter**.

So:

```python
importance: int
```

normally means:

```text
?importance=5
```

not:

```json
{
  "importance": 5
}
```

---

# 9. Use `Body()` for a Singular Body Value

If you want `importance` to come from the request body, explicitly tell FastAPI:

```python
importance: Annotated[int, Body()]
```

Example:

```python
from typing import Annotated

from fastapi import Body, FastAPI
from pydantic import BaseModel

app = FastAPI()


class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


class User(BaseModel):
    username: str
    full_name: str | None = None


@app.put("/items/{item_id}")
async def update_item(
    item_id: int,
    item: Item,
    user: User,
    importance: Annotated[int, Body()]
):
    results = {
        "item_id": item_id,
        "item": item,
        "user": user,
        "importance": importance
    }

    return results
```

Now FastAPI knows:

```text
item       → body
user       → body
importance → body
```

---

# 10. What Does the Body Look Like Now?

The request body becomes:

```json
{
  "item": {
    "name": "Foo",
    "description": "The pretender",
    "price": 42.0,
    "tax": 3.2
  },
  "user": {
    "username": "dave",
    "full_name": "Dave Grohl"
  },
  "importance": 5
}
```

Notice that `importance` is directly inside the body.

It's not:

```json
{
  "importance": {
    "value": 5
  }
}
```

It's simply:

```json
"importance": 5
```

---

# 11. Non-`Annotated` Version

You can also write:

```python
importance: int = Body()
```

instead of:

```python
importance: Annotated[int, Body()]
```

Both work.

Again, FastAPI recommends:

```python
Annotated[int, Body()]
```

when possible.

---

# 12. Multiple Body Parameters + Query Parameters

You can also have **body parameters and query parameters together**.

For example:

```python
@app.put("/items/{item_id}")
async def update_item(
    *,
    item_id: int,
    item: Item,
    user: User,
    importance: Annotated[int, Body(gt=0)],
    q: str | None = None,
):
```

Now there are four different inputs:

```text
item_id    → Path
item       → Body
user       → Body
importance → Body
q          → Query
```

FastAPI knows where each one belongs.

---

# 13. Why Doesn't `q` Need `Query()`?

Look at:

```python
q: str | None = None
```

There's no:

```python
Query()
```

That's because FastAPI has a default rule:

> A singular value such as `str`, `int`, `float`, etc. is interpreted as a query parameter unless you explicitly tell FastAPI otherwise.

So:

```python
q: str | None = None
```

means:

```text
? q=something
```

while:

```python
importance: Annotated[int, Body()]
```

means:

```json
"importance": 5
```

### Easy rule to remember

| Declaration                          | FastAPI assumes |
| ------------------------------------ | --------------- |
| `item_id` in `/items/{item_id}`      | Path            |
| `item: Item`                         | Body            |
| `user: User`                         | Body            |
| `q: str`                             | Query           |
| `importance: Annotated[int, Body()]` | Body            |

---

# 14. Body Validation Works Like Query and Path Validation

`Body()` can also contain validation rules.

For example:

```python
importance: Annotated[int, Body(gt=0)]
```

This means:

```text
importance must be greater than 0
```

So:

```json
"importance": 5
```

is valid.

But:

```json
"importance": 0
```

is invalid.

And:

```json
"importance": -1
```

is invalid.

---

# 15. `Body()` Has Metadata and Validation Options

The documentation points out that `Body()` supports the same kind of additional validation and metadata parameters that you see with:

- `Query()`
- `Path()`
- other FastAPI parameter declarations

So `Body()` isn't just used to say:

> "This value comes from the body."

You can also use it to define things such as validation constraints and metadata.

For example:

```python
importance: Annotated[int, Body(gt=0)]
```

The `gt=0` is validation.

---

# 16. Embed a Single Body Parameter

Now we reach another important concept.

Suppose you have **only one body parameter**:

```python
item: Item
```

By default, FastAPI expects the body to be the `Item` itself.

So the request body is:

```json
{
  "name": "Foo",
  "description": "The pretender",
  "price": 42.0,
  "tax": 3.2
}
```

There is no `"item"` wrapper.

---

# 17. What If You Want an `"item"` Wrapper?

Maybe you want the body to look like this instead:

```json
{
  "item": {
    "name": "Foo",
    "description": "The pretender",
    "price": 42.0,
    "tax": 3.2
  }
}
```

You can tell FastAPI to do this using:

```python
Body(embed=True)
```

Like this:

```python
item: Annotated[Item, Body(embed=True)]
```

---

# 18. What Does `embed=True` Mean?

Simply:

> **Put the single body parameter inside a JSON key with the parameter's name.**

Without `embed=True`:

```json
{
  "name": "Foo",
  "price": 42.0
}
```

With:

```python
Body(embed=True)
```

you get:

```json
{
  "item": {
    "name": "Foo",
    "price": 42.0
  }
}
```

So:

```text
embed=False / default
        ↓
Item directly in body


embed=True
        ↓
"item": Item
```

---

# 19. Complete `embed=True` Example

```python
from typing import Annotated

from fastapi import Body, FastAPI
from pydantic import BaseModel

app = FastAPI()


class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


@app.put("/items/{item_id}")
async def update_item(
    item_id: int,
    item: Annotated[Item, Body(embed=True)]
):
    results = {
        "item_id": item_id,
        "item": item
    }

    return results
```

FastAPI now expects:

```json
{
  "item": {
    "name": "Foo",
    "description": "The pretender",
    "price": 42.0,
    "tax": 3.2
  }
}
```

---

# 20. Without `embed=True` vs With `embed=True`

This is one of the most important things to understand.

### Without `embed=True`

Code:

```python
item: Item
```

Body:

```json
{
  "name": "Foo",
  "description": "The pretender",
  "price": 42.0,
  "tax": 3.2
}
```

### With `embed=True`

Code:

```python
item: Annotated[Item, Body(embed=True)]
```

Body:

```json
{
  "item": {
    "name": "Foo",
    "description": "The pretender",
    "price": 42.0,
    "tax": 3.2
  }
}
```

### Why?

With multiple body parameters, FastAPI naturally uses parameter names as keys:

```json
{
    "item": {...},
    "user": {...}
}
```

`embed=True` lets you get that **same kind of structure even when you have only one body parameter**.

---

# 21. Non-`Annotated` Version of `embed`

You can also write:

```python
item: Item = Body(embed=True)
```

instead of:

```python
item: Annotated[Item, Body(embed=True)]
```

Again, the documentation recommends the `Annotated` version when possible.

---

# 22. The Big Picture

At this point, you should be able to understand all these cases.

### Case 1 — One Pydantic body model

```python
item: Item
```

Body:

```json
{
  "name": "Foo",
  "price": 42
}
```

---

### Case 2 — Multiple Pydantic body models

```python
item: Item
user: User
```

Body:

```json
{
  "item": {
    "name": "Foo",
    "price": 42
  },
  "user": {
    "username": "dave"
  }
}
```

---

### Case 3 — Pydantic models + singular body value

```python
item: Item
user: User
importance: Annotated[int, Body()]
```

Body:

```json
{
  "item": {
    "name": "Foo",
    "price": 42
  },
  "user": {
    "username": "dave"
  },
  "importance": 5
}
```

---

### Case 4 — Body + query parameter

```python
item: Item
user: User
importance: Annotated[int, Body()]
q: str | None = None
```

Request:

```text
PUT /items/123?q=phone
```

Body:

```json
{
  "item": {
    "name": "Foo",
    "price": 42
  },
  "user": {
    "username": "dave"
  },
  "importance": 5
}
```

Here:

```text
123
 ↓
Path → item_id

phone
 ↓
Query → q

item object
 ↓
Body → item

user object
 ↓
Body → user

5
 ↓
Body → importance
```

---

# 23. Recap

The documentation's final points are essentially these:

### ① You can have multiple body parameters

Even though an HTTP request has **one request body**, FastAPI can logically divide that body among multiple function parameters.

For example:

```python
item: Item
user: User
```

FastAPI creates:

```json
{
    "item": {...},
    "user": {...}
}
```

---

### ② FastAPI handles the conversion

You don't manually take the JSON and create:

```python
Item(...)
User(...)
```

FastAPI does that for you.

---

### ③ FastAPI validates everything

Pydantic validates your models, and `Body()` can provide additional validation.

For example:

```python
Body(gt=0)
```

---

### ④ FastAPI documents everything

The resulting body structure and validation rules are also included in the OpenAPI schema and automatic `/docs`.

---

### ⑤ Singular values normally come from the query

For example:

```python
q: str | None = None
```

means query parameter:

```text
?q=hello
```

If you want a singular value in the body, use:

```python
importance: Annotated[int, Body()]
```

---

### ⑥ `embed=True` wraps a single body parameter

Without:

```python
Body(embed=True)
```

you get:

```json
{
  "name": "Foo",
  "price": 42
}
```

With:

```python
Body(embed=True)
```

you get:

```json
{
  "item": {
    "name": "Foo",
    "price": 42
  }
}
```

---

# 🧠 The One Mental Model to Remember

Think of FastAPI like this:

```text
                 REQUEST
                    │
        ┌───────────┼───────────┐
        ↓           ↓           ↓
      PATH        QUERY        BODY
        │           │           │
    item_id         q       ┌────┴─────┐
                            ↓          ↓
                          Item        User
```

And if you want a simple value like `importance` inside the body:

```text
BODY
 ├── item
 ├── user
 └── importance
```

If there's **one body model**, FastAPI normally expects the model directly.

If there are **multiple body parameters**, FastAPI uses their parameter names as JSON keys.

And if there's **one body model but you still want a wrapper key**, use:

```python
Body(embed=True)
```

That is the core of **FastAPI — Body: Multiple Parameters**.
