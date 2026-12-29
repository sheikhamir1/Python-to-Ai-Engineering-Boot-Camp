# FastAPI - Query Parameters

## 1. What are Query Parameters?

**Section starts: Query Parameters**
**Section ends: before “Defaults”**

A **query parameter** is a parameter that comes after `?` in a URL.

Example:

```text
/items/?skip=0&limit=10
```

Here:

```text
?skip=0&limit=10
```

is the **query string**.

It contains key-value pairs:

```text
skip = 0
limit = 10
```

Multiple query parameters are separated by:

```text
&
```

So:

```text
/items/?skip=0&limit=10
```

means:

```text
skip → 0
limit → 10
```

---

### How does FastAPI know something is a query parameter?

Look at this:

```python
@app.get("/items/")
async def read_item(skip: int = 0, limit: int = 10):
    ...
```

The path is:

```text
/items/
```

There is no:

```text
{skip}
```

or:

```text
{limit}
```

inside the path.

Therefore, FastAPI automatically treats `skip` and `limit` as **query parameters**.

### Important rule

> If a function parameter is **not part of the path**, FastAPI automatically interprets it as a query parameter.

---

### Query parameters are initially strings

Everything coming through a URL is naturally a string.

For example:

```text
?skip=10
```

initially gives:

```text
"10"
```

But if you declare:

```python
skip: int
```

FastAPI converts it to:

```python
10
```

So you get automatic:

- Data parsing/conversion
- Data validation
- Editor support
- Automatic documentation

These are the same benefits you saw with **path parameters**.

---

# 2. Defaults

**Section starts: Defaults**
**Section ends: before “Optional parameters”**

Query parameters can have **default values**.

Example:

```python
@app.get("/items/")
async def read_item(skip: int = 0, limit: int = 10):
    ...
```

Here:

```text
skip → default = 0
limit → default = 10
```

So if the user visits:

```text
/items/
```

FastAPI treats it as if they had written:

```text
/items/?skip=0&limit=10
```

---

### If the user provides only one parameter

Suppose the URL is:

```text
/items/?skip=20
```

Then:

```text
skip = 20
limit = 10
```

Why?

Because:

- `skip=20` was provided by the user.
- `limit=10` wasn't provided, so FastAPI uses its default.

### Simple rule

```text
User provides value
       ↓
Use user's value

User doesn't provide value
       ↓
Use default value
```

---

# 3. Optional Query Parameters

**Section starts: Optional parameters**
**Section ends: before “Query parameter type conversion”**

You can make a query parameter **optional** by giving it a default value of `None`.

Example:

```python
@app.get("/items/{item_id}")
async def read_item(item_id: str, q: str | None = None):
    ...
```

Here:

```python
q: str | None = None
```

means:

> `q` can be a string, but it is also allowed to be missing.

If the user doesn't provide `q`:

```python
q = None
```

If they provide:

```text
/items/foo?q=hello
```

then:

```python
q = "hello"
```

---

### Path parameter vs query parameter

Look at:

```python
async def read_item(item_id: str, q: str | None = None):
```

and the path:

```text
/items/{item_id}
```

FastAPI sees:

```text
item_id
```

inside the path, so:

```text
item_id → Path parameter
```

`q` is not inside the path, so:

```text
q → Query parameter
```

You don't need to explicitly tell FastAPI that `q` is a query parameter.

FastAPI figures it out automatically.

---

# 4. Query Parameter Type Conversion

**Section starts: Query parameter type conversion**
**Section ends: before “Multiple path and query parameters”**

Query parameters can have different Python types.

For example:

```python
short: bool = False
```

FastAPI can automatically convert the incoming query value into a Python `bool`.

Example:

```text
/items/foo?short=true
```

FastAPI gives your function:

```python
short = True
```

---

### Values FastAPI recognizes as `True`

The following can result in:

```python
True
```

Examples:

```text
?short=1
?short=True
?short=true
?short=on
?short=yes
```

Case doesn't matter.

For example:

```text
true
True
TRUE
TrUe
```

can all be interpreted as:

```python
True
```

Values that aren't recognized as true are interpreted as:

```python
False
```

---

### Why is this useful?

You can write:

```python
short: bool = False
```

instead of manually converting strings yourself.

FastAPI handles the conversion.

---

# 5. Multiple Path and Query Parameters

**Section starts: Multiple path and query parameters**
**Section ends: before “Required query parameters”**

You can have **multiple path parameters and multiple query parameters in the same endpoint**.

Example:

```python
@app.get("/users/{user_id}/items/{item_id}")
async def read_user_item(
    user_id: int,
    item_id: str,
    q: str | None = None,
    short: bool = False
):
    ...
```

The URL path contains:

```text
/users/{user_id}/items/{item_id}
```

Therefore:

```text
user_id → Path parameter
item_id → Path parameter
```

The other parameters aren't in the path:

```text
q
short
```

Therefore:

```text
q → Query parameter
short → Query parameter
```

---

### You don't need to declare them in a specific order

FastAPI doesn't care whether you write:

```python
user_id, item_id, q, short
```

or arrange them differently.

It determines their role **by their names and the path definition**.

### Simple rule

```text
Parameter appears in URL path
        ↓
Path parameter

Parameter does NOT appear in URL path
        ↓
Query parameter
```

---

# 6. Required Query Parameters

**Section starts: Required query parameters**
**Section ends: before “Enum” tip**

So far we've seen query parameters with defaults:

```python
skip: int = 0
```

and optional parameters:

```python
limit: int | None = None
```

Both are **not required**.

But what if you want a query parameter to be **required**?

Simply don't give it a default value.

Example:

```python
@app.get("/items/{item_id}")
async def read_user_item(item_id: str, needy: str):
    ...
```

Here:

```python
needy: str
```

has no default value.

Therefore:

> `needy` is a required query parameter.

---

## 6.1 What happens if you don't provide it?

Suppose you request:

```text
/items/foo-item
```

But `needy` is required.

FastAPI returns a validation error similar to:

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["query", "needy"],
      "msg": "Field required"
    }
  ]
}
```

The important part is:

```text
"loc": ["query", "needy"]
```

This tells you:

> The missing value is the query parameter `needy`.

---

## 6.2 Providing the Required Parameter

You must include it in the URL:

```text
/items/foo-item?needy=sooooneedy
```

Now FastAPI receives:

```python
item_id = "foo-item"
needy = "sooooneedy"
```

and the request works.

Response:

```json
{
  "item_id": "foo-item",
  "needy": "sooooneedy"
}
```

---

# 7. Required + Default + Optional Parameters Together

**Section starts: Required query parameters — mixed parameters**
**Section ends: before final Enum tip**

You can mix all three types in one endpoint.

Example:

```python
@app.get("/items/{item_id}")
async def read_user_item(
    item_id: str,
    needy: str,
    skip: int = 0,
    limit: int | None = None
):
    ...
```

Here we have:

### `item_id`

```python
item_id: str
```

It's in the path:

```text
/items/{item_id}
```

Therefore:

```text
item_id → Required path parameter
```

---

### `needy`

```python
needy: str
```

It's not in the path and has no default.

Therefore:

```text
needy → Required query parameter
```

---

### `skip`

```python
skip: int = 0
```

It is not in the path and has a default.

Therefore:

```text
skip → Optional query parameter with default 0
```

---

### `limit`

```python
limit: int | None = None
```

It is not in the path and has a default of `None`.

Therefore:

```text
limit → Optional query parameter
```

---

### Summary

```text
Parameter       Type       Required?       Default
---------------------------------------------------
item_id         Path       Yes             —
needy           Query      Yes             —
skip            Query      No              0
limit           Query      No              None
```

This is a very important pattern to understand.

---

# 8. Enums with Query Parameters

**Section starts: final Enum tip**
**Section ends: END**

You can also use Python `Enum`s with query parameters in the same way you used them with path parameters.

For example, you can restrict a query parameter to a fixed set of values.

The concept is the same:

```text
Enum
 ↓
Predefined allowed values
 ↓
FastAPI validates the input
 ↓
API documentation shows the available choices
```

---

# 🧠 The Whole Chapter in One Picture

```text
                  QUERY PARAMETERS
                         │
                 Comes after "?"
                         │
              /items/?skip=0&limit=10
                         │
          ┌──────────────┴──────────────┐
          │                             │
       skip = 0                     limit = 10
          │                             │
       Query param                  Query param
          │                             │
       int type                     int type
          │                             │
       Conversion                   Conversion
       Validation                   Validation
```

And when combined with path parameters:

```text
/users/{user_id}/items/{item_id}?q=phone&short=true
       │              │              │          │
       ↓              ↓              ↓          ↓
    Path param     Path param    Query param Query param
```

---

# ⭐ What You Should Remember

1. **Query parameters come after `?`.**

   ```text
   /items/?skip=0
   ```

2. **Multiple query parameters are separated by `&`.**

   ```text
   ?skip=0&limit=10
   ```

3. A function parameter that isn't part of the path is automatically treated as a **query parameter**.

4. Type annotations tell FastAPI what type the query parameter should have.

   ```python
   skip: int
   ```

5. FastAPI automatically performs:
   - Data conversion
   - Data validation
   - Editor support
   - API documentation

6. A default value makes a query parameter **not required**.

   ```python
   skip: int = 0
   ```

7. `None` makes a parameter optional.

   ```python
   q: str | None = None
   ```

8. No default value makes a query parameter **required**.

   ```python
   needy: str
   ```

9. FastAPI can automatically convert types such as `bool`.

   ```python
   short: bool = False
   ```

10. Path and query parameters can exist together.

11. FastAPI knows which is which by checking whether the parameter appears in the URL path.

12. You can mix:

- Required query parameters
- Query parameters with defaults
- Completely optional query parameters

13. You can also use **Enums** with query parameters to restrict them to predefined values.

### The main idea

> **Path parameters identify something in the URL path; query parameters provide extra options or filters after `?`.**

For example:

```text
/users/123/items?limit=10&short=true
   │      │       │
   │      │       └── Query parameters
   │      │
   │      └── Path parameter
   │
   └── Path
```

So the mental model is:

```text
PATH PARAMETERS
/users/123
      ↑
   "Who/what?"

QUERY PARAMETERS
?limit=10&short=true
 ↑
"How should I get/filter/display it?"
```
