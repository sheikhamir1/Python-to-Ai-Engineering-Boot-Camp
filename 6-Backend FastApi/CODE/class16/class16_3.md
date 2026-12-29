# Sub-dependencies

The main idea is:

> **A dependency can itself depend on another dependency.**

That's what FastAPI calls a **sub-dependency**.

---

# 1. First, remember what a normal dependency is

From the previous lesson, you had something like:

```python
def common_parameters(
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

And:

```python
@app.get("/items/")
async def read_items(
    commons: Annotated[dict, Depends(common_parameters)]
):
    ...
```

The relationship is:

```text
read_items()
     ↓
Depends(common_parameters)
     ↓
common_parameters()
```

FastAPI sees:

> "Before I can run `read_items()`, I need to run `common_parameters()`."

---

# 2. Now imagine a dependency that needs another dependency

This is the new idea.

Suppose we have:

```python
def query_extractor(q: str | None = None):
    return q
```

This dependency simply gets the `q` query parameter.

Then we create another dependency:

```python
def query_or_cookie_extractor(
    q: Annotated[str, Depends(query_extractor)],
    last_query: Annotated[str | None, Cookie()] = None,
):
    if not q:
        return last_query
    return q
```

Notice something unusual:

```python
q: Annotated[str, Depends(query_extractor)]
```

`query_or_cookie_extractor()` is itself a dependency.

But **it also has a dependency**:

```text
query_or_cookie_extractor
          ↓
    query_extractor
```

That's a **sub-dependency**.

---

# 3. Think of it like a chain

This is probably the easiest way to understand it.

We have three things:

```python
def query_extractor(...):
    ...
```

```python
def query_or_cookie_extractor(...):
    ...
```

and:

```python
@app.get("/items/")
async def read_query(...):
    ...
```

The dependency chain is:

```text
HTTP request
     ↓
read_query()
     ↓
query_or_cookie_extractor()
     ↓
query_extractor()
```

So `query_extractor` is a **sub-dependency** of `query_or_cookie_extractor`.

---

# 4. Let's understand `query_extractor`

First:

```python
def query_extractor(q: str | None = None):
    return q
```

This is simple.

If the user requests:

```text
/items/?q=hello
```

FastAPI gets:

```text
q = "hello"
```

and calls:

```python
query_extractor(q="hello")
```

which returns:

```text
"hello"
```

So:

```text
Request
   ↓
q = "hello"
   ↓
query_extractor()
   ↓
"hello"
```

---

# 5. Now look at the second dependency

```python
def query_or_cookie_extractor(
    q: Annotated[str, Depends(query_extractor)],
    last_query: Annotated[str | None, Cookie()] = None,
):
    if not q:
        return last_query
    return q
```

There are two parameters here:

```python
q
```

and:

```python
last_query
```

But they come from different places.

### `q`

```python
q: Annotated[str, Depends(query_extractor)]
```

means:

> "FastAPI, get `q` by running `query_extractor`."

### `last_query`

```python
last_query: Annotated[str | None, Cookie()] = None
```

means:

> "FastAPI, get `last_query` from a cookie."

So this dependency has two inputs:

```text
query_or_cookie_extractor()
       /          \
      /            \
     ↓              ↓
query_extractor   Cookie
```

---

# 6. What does `query_or_cookie_extractor` actually do?

Look at:

```python
if not q:
    return last_query

return q
```

It's basically saying:

> "If the user gave me a query parameter, use it. Otherwise, use the value from the cookie."

For example:

### Case 1: User provides `q`

Request:

```text
/items/?q=python
```

Then:

```text
q = "python"
last_query = whatever is in cookie
```

The function does:

```python
if not q:
```

`q` exists, so this is false.

Therefore:

```python
return q
```

Result:

```text
"python"
```

---

### Case 2: User doesn't provide `q`

Request:

```text
/items/
```

Suppose the cookie contains:

```text
last_query = "fastapi"
```

Then:

```text
q = None
last_query = "fastapi"
```

This condition:

```python
if not q:
```

is true.

So:

```python
return last_query
```

Result:

```text
"fastapi"
```

So the dependency is basically:

```text
Do we have q?
     │
   ┌─┴─┐
  YES  NO
   │    │
   ↓    ↓
  q   cookie
```

---

# 7. Now the endpoint

The endpoint says:

```python
@app.get("/items/")
async def read_query(
    query_or_default: Annotated[
        str,
        Depends(query_or_cookie_extractor)
    ],
):
    return {"q_or_cookie": query_or_default}
```

Notice:

```python
Depends(query_or_cookie_extractor)
```

We're only declaring **one dependency** here.

You might think FastAPI only knows about:

```text
read_query
    ↓
query_or_cookie_extractor
```

But FastAPI looks inside `query_or_cookie_extractor` and sees:

```python
Depends(query_extractor)
```

So FastAPI understands the whole chain.

---

# 8. What FastAPI does behind the scenes

Imagine this request:

```text
GET /items/?q=hello
```

FastAPI sees:

```text
read_query()
     ↓
needs query_or_cookie_extractor
     ↓
that needs query_extractor
```

So FastAPI works **from the bottom up**.

### Step 1

Run:

```python
query_extractor(q="hello")
```

It returns:

```text
"hello"
```

### Step 2

Pass that result into:

```python
query_or_cookie_extractor(
    q="hello",
    last_query=...
)
```

It returns:

```text
"hello"
```

### Step 3

Pass that result into:

```python
read_query(
    query_or_default="hello"
)
```

Finally:

```json
{
  "q_or_cookie": "hello"
}
```

---

# 9. Visualize the whole thing

This is the most important diagram:

```text
                    HTTP Request
                         │
                         ↓
                  ┌─────────────┐
                  │  read_query │
                  └──────┬──────┘
                         │
                         │ Depends(...)
                         ↓
           ┌───────────────────────────┐
           │ query_or_cookie_extractor │
           └─────────────┬─────────────┘
                         │
                         │ Depends(...)
                         ↓
                 ┌────────────────┐
                 │ query_extractor │
                 └────────────────┘
```

That's all **sub-dependencies** means.

---

# 10. Why is this useful?

You might be thinking:

> "Why not just put everything inside one function?"

For a tiny example, yes, that would be easier.

But imagine a real application.

Suppose you have:

```text
Endpoint
   ↓
Get current user
   ↓
Get authentication token
   ↓
Decode token
   ↓
Find user in database
```

You could make each step its own dependency:

```text
read_items
    ↓
get_current_user
    ↓
get_token
    ↓
decode_token
```

Or:

```text
Endpoint
    ↓
Current User
    ↓
Authentication
    ↓
Database Session
```

FastAPI can automatically resolve this entire dependency tree.

This becomes **very useful for authentication and security**.

---

# 11. What does "dependable" and "dependant" mean?

The documentation uses some confusing terminology here.

Don't worry too much about it.

A simple way to think about it:

### `dependable`

Something that can be used as a dependency.

For example:

```python
def query_extractor():
    ...
```

It can be used with:

```python
Depends(query_extractor)
```

So it's a dependency.

---

### A dependency that has its own dependency

This:

```python
def query_or_cookie_extractor(
    q: Annotated[str, Depends(query_extractor)]
):
```

is both:

```text
a dependency
+
something that depends on another dependency
```

So don't get stuck on the words **dependable** and **dependant**.

The important concept is simply:

```text
Dependency
    ↓
can have another dependency
    ↓
which can have another dependency
    ↓
and so on...
```

---

# 12. Dependencies can be very deep

The documentation says:

> They can be as deep as you need them to be.

Imagine:

```text
Endpoint
   ↓
Dependency A
   ↓
Dependency B
   ↓
Dependency C
   ↓
Dependency D
```

Or even:

```text
                 Endpoint
                /        \
               ↓          ↓
          Dependency A  Dependency B
             ↓             ↓
          Dependency C  Dependency D
               \           /
                ↓         ↓
                Dependency E
```

FastAPI figures out the order.

You don't manually call them.

That's one of the powerful things about dependency injection.

---

# 13. The really important part: you don't manually call dependencies

This is worth emphasizing.

You write:

```python
async def read_query(
    query_or_default: Annotated[
        str,
        Depends(query_or_cookie_extractor)
    ]
):
```

You **don't** write:

```python
query_or_cookie_extractor()
```

And you don't write:

```python
query_extractor()
```

FastAPI handles that.

You simply declare:

```text
"I need this dependency."
```

FastAPI figures out:

```text
"What does that dependency need?"
```

Then:

```text
"What does THAT dependency need?"
```

and resolves everything.

---

# 14. Now the caching part

The last part of the documentation talks about something different:

> **FastAPI doesn't unnecessarily call the same dependency multiple times during one request.**

Suppose you have:

```text
Endpoint
   ├── Dependency A
   │      ↓
   │   Dependency C
   │
   └── Dependency B
          ↓
       Dependency C
```

Both A and B need C.

You might imagine FastAPI doing:

```text
C()
↓
result

C()
↓
same result
```

But by default, FastAPI doesn't do that.

It does:

```text
C()
 ↓
result
 ↓
cache it
 ↓
give result to A
 ↓
give same result to B
```

So `C` normally runs **once per request**.

---

# 15. Why is this useful?

Imagine this dependency:

```python
def get_current_user():
    # expensive operation
    ...
```

And multiple dependencies need the current user:

```text
Dependency A
      ↓
get_current_user()

Dependency B
      ↓
get_current_user()
```

You don't want FastAPI doing the expensive operation twice unnecessarily.

So FastAPI caches the result for that request.

---

# 16. What does `use_cache=False` do?

Normally:

```python
Depends(get_value)
```

means:

> "If you already calculated `get_value()` during this request, reuse the result."

But:

```python
Depends(get_value, use_cache=False)
```

means:

> "Don't reuse the cached result. Run this dependency again."

For example:

```python
async def needy_dependency(
    fresh_value: Annotated[
        str,
        Depends(get_value, use_cache=False)
    ]
):
    return {"fresh_value": fresh_value}
```

You generally don't need this when you're learning FastAPI.

It's an advanced feature.

---

# 17. The biggest thing to understand

Let's compare the previous chapter with this chapter.

### Previous chapter

You learned:

```text
Endpoint
   ↓
Dependency
```

For example:

```text
read_items
    ↓
CommonQueryParams
```

### This chapter

You learned:

```text
Endpoint
   ↓
Dependency
   ↓
Sub-dependency
```

For example:

```text
read_query
    ↓
query_or_cookie_extractor
    ↓
query_extractor
```

And it can continue:

```text
Endpoint
    ↓
Dependency A
    ↓
Dependency B
    ↓
Dependency C
    ↓
Dependency D
```

FastAPI handles the whole chain.

---

# 18. One final real-world analogy

Think of ordering food at a restaurant.

You tell the waiter:

> "I want a burger."

The waiter needs:

```text
Burger
 ↓
Kitchen
 ↓
Ingredients
```

You don't personally go:

```text
Get bread
Get cheese
Get vegetables
Cook meat
Assemble burger
```

You simply say:

> "I want a burger."

The kitchen figures out everything needed to make it.

FastAPI dependency injection is similar.

Your endpoint says:

```python
I need query_or_cookie_extractor
```

FastAPI discovers:

```text
query_or_cookie_extractor
        ↓
needs query_extractor
```

So FastAPI does:

```text
1. Run query_extractor
2. Give result to query_or_cookie_extractor
3. Give result to endpoint
```

---

## 🧠 Remember these 4 things

If you remember only four things from this chapter, remember:

**1. A dependency can depend on another dependency.**

```python
def A(x: Annotated[str, Depends(B)]):
```

means:

```text
A depends on B
```

**2. FastAPI automatically resolves the chain.**

```text
Endpoint
   ↓
A
   ↓
B
   ↓
C
```

You don't manually call A, B, or C.

**3. FastAPI normally caches a dependency's result within one request.**

So if several dependencies need the same thing, FastAPI normally calculates it once and reuses it.

**4. `use_cache=False` tells FastAPI not to reuse that cached result.**

And honestly, **you can ignore #4 for now**. Focus on understanding the dependency chain first.

The key mental model is simply:

```text
             Endpoint
                ↓
          Dependency A
                ↓
          Dependency B
                ↓
          Dependency C
```

> **FastAPI looks at what each dependency needs, solves the deepest dependency first, passes its result upward, and eventually gives the final result to your endpoint.**
