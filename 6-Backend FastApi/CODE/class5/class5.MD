# FastAPI - Query Parameters & String Validations

## 1. What is this topic about?

FastAPI lets you add **extra rules and validation** to parameters.

For example, suppose you have:

```python
@app.get("/items/")
async def read_items(q: str | None = None):
    ...
```

Here:

```python
q: str | None = None
```

means:

- `q` is a **string**
- `q` can also be `None`
- `q` is **optional**
- If the client doesn't provide `q`, its value is `None`

For example:

```text
GET /items/
```

Here `q = None`.

But:

```text
GET /items/?q=hello
```

Here `q = "hello"`.

### Important

FastAPI knows `q` is optional because of:

```python
= None
```

The `str | None` part tells Python/editor that the value can be either a string or `None`.

---

# 2. Additional Validation

Now suppose you want:

> `q` is optional, but if someone provides it, it must not be longer than 50 characters.

That's where `Query()` comes in.

You can write:

```python
from typing import Annotated
from fastapi import FastAPI, Query

app = FastAPI()


@app.get("/items/")
async def read_items(
    q: Annotated[str | None, Query(max_length=50)] = None
):
    ...
```

The important part is:

```python
Query(max_length=50)
```

It tells FastAPI:

> If `q` is provided, it can contain a maximum of 50 characters.

---

# 3. `Annotated` and `Query`

There are two things involved here:

### `Annotated`

```python
Annotated[str | None, ...]
```

`Annotated` allows you to attach **extra metadata/information** to a Python type.

Normally you have:

```python
q: str | None = None
```

You can wrap the type with `Annotated`:

```python
q: Annotated[str | None] = None
```

These still mean the same thing:

```python
q: str | None = None
```

and:

```python
q: Annotated[str | None] = None
```

The difference is that `Annotated` gives us a place to add extra information.

---

# 4. Put `Query()` Inside `Annotated`

Now we use that extra space:

```python
q: Annotated[str | None, Query(max_length=50)] = None
```

Think of it like this:

```text
q
│
├── Python type → str | None
│
├── FastAPI validation → Query(max_length=50)
│
└── Default value → None
```

So:

```python
Annotated[str | None, Query(max_length=50)]
```

means:

> `q` should be a string or `None`, and if it's a string, its maximum length is 50.

And:

```python
= None
```

means:

> `q` is optional.

---

# 5. What does `Query()` actually do?

Because `q` is a **query parameter**, we use:

```python
Query()
```

FastAPI has similar tools for other types of data:

```python
Query()
Path()
Body()
Header()
Cookie()
```

We'll see those later.

With:

```python
Query(max_length=50)
```

FastAPI does **three important things**:

### 1. Validation

It checks that the value isn't longer than 50 characters.

### 2. Error handling

If the value is invalid, FastAPI automatically returns a clear validation error.

### 3. Documentation

FastAPI adds this information to the **OpenAPI schema**, so it appears in the automatic API documentation.

So you don't have to manually implement these things.

---

# 6. The Older Way — `Query()` as the Default Value

You may see older FastAPI code like this:

```python
q: str | None = Query(default=None, max_length=50)
```

This is the **older style**.

It works, but modern FastAPI recommends:

```python
q: Annotated[str | None, Query(max_length=50)] = None
```

### Why?

FastAPI added support for `Annotated` around version **0.95.0** and recommends using it.

If you're using an old FastAPI version, `Annotated` may cause errors.

The documentation says to use at least **FastAPI 0.95.1** for this approach.

---

# 7. Why Does the Old Style Use `default=None`?

Normally you write:

```python
q: str | None = None
```

But with the old style:

```python
q: str | None = Query(...)
```

`Query()` replaces the normal default value.

Therefore you have to put the actual default inside `Query()`:

```python
Query(default=None)
```

So:

```python
q: str | None = Query(default=None)
```

means essentially the same thing as:

```python
q: str | None = None
```

Both mean:

> `q` is optional and its default value is `None`.

But the `Query()` version additionally tells FastAPI:

> This is a query parameter, and here are its validation rules.

For example:

```python
q: str | None = Query(
    default=None,
    max_length=50
)
```

means:

```text
Type:       str | None
Optional:   yes
Default:    None
Max length: 50
```

---

# 8. Important Rule: Don't Put `default` Inside `Query()` with `Annotated`

When using:

```python
Annotated
```

don't do this:

```python
q: Annotated[str, Query(default="rick")] = "morty"
```

Why?

Because now there are **two different defaults**:

```text
Query default → "rick"
Function default → "morty"
```

FastAPI/Python can't reasonably know which one you intended.

Instead, do this:

```python
q: Annotated[str, Query()] = "rick"
```

The default belongs here:

```python
= "rick"
```

### Remember this rule

With `Annotated`:

```python
q: Annotated[str, Query()] = "rick"
```

Without `Annotated` / old style:

```python
q: str = Query(default="rick")
```

---

# 9. Why Is `Annotated` Better?

FastAPI recommends `Annotated`.

The main reason is that it keeps **Python's actual default value as the function's default value**.

For example:

```python
q: Annotated[str | None, Query()] = None
```

Python clearly sees:

```python
q = None
```

as the default.

This makes the function behave naturally even if you use it somewhere **without FastAPI**.

---

## 10. Why the Old Style Can Be Problematic

Consider the old style:

```python
q: str = Query(default="hello")
```

`Query(...)` is being used as the function's default value.

If you call the function yourself, outside FastAPI, you can end up getting the `Query` object rather than the normal value you expected.

Your editor and Python may not catch the problem immediately.

With `Annotated`:

```python
q: Annotated[str, Query()] = "hello"
```

the actual Python default is simply:

```python
"hello"
```

So the function behaves normally.

### Another advantage

`Annotated` can contain **multiple pieces of metadata**.

That means other tools can also use the same information.

The documentation gives **Typer** as an example.

---

# 11. Add `min_length`

So far we've used:

```python
max_length=50
```

You can also specify a minimum length:

```python
min_length=3
```

You can combine both:

```python
q: Annotated[
    str | None,
    Query(min_length=3, max_length=50)
] = None
```

Now:

```text
Minimum → 3 characters
Maximum → 50 characters
```

So these are invalid:

```text
q=""
q="a"
q="ab"
```

And this is valid:

```text
q="abc"
```

assuming no other validation rule rejects it.

---

# 12. Regular Expressions (`pattern`)

You can make the validation even stricter using a **regular expression**.

FastAPI allows:

```python
pattern="..."
```

For example:

```python
q: Annotated[
    str | None,
    Query(
        min_length=3,
        max_length=50,
        pattern="^fixedquery$"
    )
] = None
```

This says:

> `q` must be between 3 and 50 characters AND must match the specified pattern.

---

# 13. Understanding `^fixedquery$`

This is the regular expression:

```text
^fixedquery$
```

It has three important parts.

### `^`

Means:

> Start here.

There cannot be anything before `fixedquery`.

### `fixedquery`

The actual required value.

### `$`

Means:

> End here.

There cannot be anything after `fixedquery`.

Therefore:

```text
fixedquery
```

✅ Valid

But:

```text
hello fixedquery
```

❌ Invalid

```text
fixedquery hello
```

❌ Invalid

```text
fixedquery123
```

❌ Invalid

```text
myfixedquery
```

❌ Invalid

The exact value has to be:

```text
fixedquery
```

---

# 14. Do You Need Regular Expressions Immediately?

**No.**

Regular expressions can be difficult when you're starting out.

You can build many useful FastAPI APIs without knowing regex.

Just remember:

```python
Query(pattern="...")
```

lets you specify a **pattern that the input must match**.

Learn regular expressions separately when you actually need them.

---

# 15. Complete Example

Putting everything together:

```python
from typing import Annotated

from fastapi import FastAPI, Query

app = FastAPI()


@app.get("/items/")
async def read_items(
    q: Annotated[
        str | None,
        Query(
            min_length=3,
            max_length=50,
            pattern="^fixedquery$"
        )
    ] = None,
):
    results = {
        "items": [
            {"item_id": "Foo"},
            {"item_id": "Bar"}
        ]
    }

    if q:
        results.update({"q": q})

    return results
```

Here `q` has **four separate rules**:

| Rule                     | Meaning                         |
| ------------------------ | ------------------------------- |
| `str`                    | `q` must be a string            |
| `None`                   | `q` can also be `None`          |
| `= None`                 | `q` is optional                 |
| `min_length=3`           | At least 3 characters           |
| `max_length=50`          | At most 50 characters           |
| `pattern="^fixedquery$"` | Must exactly match `fixedquery` |

Because the pattern requires exactly:

```text
fixedquery
```

the length rules are technically redundant in this particular example, since `"fixedquery"` already satisfies them.

---

# 16. The Big Picture

The most important idea from this entire section is:

```python
q: Annotated[str | None, Query(...)] = None
```

Break it down:

```text
q
│
├── str | None
│   └── What type of value is allowed?
│
├── Query(...)
│   └── What extra FastAPI rules apply?
│
└── = None
    └── What is the actual Python default?
```

For example:

```python
q: Annotated[
    str | None,
    Query(min_length=3, max_length=50)
] = None
```

means:

> "Create an optional query parameter called `q`. If it is provided, it must be a string between 3 and 50 characters long."

---

# 17. What You Should Remember

### Modern/recommended style

```python
from typing import Annotated
from fastapi import Query

q: Annotated[str | None, Query(max_length=50)] = None
```

### Older style

```python
q: str | None = Query(
    default=None,
    max_length=50
)
```

### Prefer

```python
Annotated
```

### Common string validations

```python
Query(
    min_length=3,
    max_length=50,
    pattern="..."
)
```

### `= None`

Makes the parameter **optional**.

### `Query()`

Adds **FastAPI-specific information and validation** to a query parameter.

### `Annotated`

Lets you keep the **real Python type and default value** while attaching FastAPI metadata.

### FastAPI automatically provides

- Validation
- Clear validation errors
- OpenAPI documentation
- Automatic documentation UI

---

## One-line mental model

> **`Annotated` tells FastAPI extra information about a normal Python parameter, while `Query()` defines the rules for that query parameter.**

That is the whole section, from the initial optional query parameter through `Annotated`, `Query`, old-style syntax, why `Annotated` is preferred, length validation, and regex validation.
