# FastAPI - Query Parameters & String Validations, Part 2

---

# 1. Default Values

A query parameter doesn't have to default to `None`.

You can give it an actual default value.

For example:

```python
from typing import Annotated
from fastapi import FastAPI, Query

app = FastAPI()


@app.get("/items/")
async def read_items(
    q: Annotated[str, Query(min_length=3)] = "fixedquery"
):
    ...
```

Here:

```python
= "fixedquery"
```

means:

> If the client doesn't provide `q`, use `"fixedquery"`.

And:

```python
Query(min_length=3)
```

means:

> If `q` is provided, it must have at least 3 characters.

So:

```text
GET /items/
```

behaves as if:

```text
q = "fixedquery"
```

And:

```text
GET /items/?q=hello
```

gives:

```text
q = "hello"
```

---

## Important rule

**Any default value makes a parameter optional.**

That includes:

```python
= None
```

and:

```python
= "fixedquery"
```

and:

```python
= 10
```

etc.

So:

```python
q: str = "fixedquery"
```

means:

> `q` is not required.

---

# 2. Required Query Parameters

What if you want `q` to be **required**?

Simply don't give it a default value.

Instead of:

```python
q: str | None = None
```

use:

```python
q: str
```

Now the client **must provide `q`**.

---

## Required + validation

You can still use `Query()`:

```python
q: Annotated[str, Query(min_length=3)]
```

Notice something important:

There is **no `= None`** at the end.

```python
q: Annotated[str, Query(min_length=3)]
```

Therefore:

```text
Required?       YES
Type?           str
Minimum length? 3
```

For example:

```text
GET /items/?q=hello
```

✅ Valid

But:

```text
GET /items/
```

❌ Error — `q` is missing.

---

## Old style

You may also see:

```python
q: str = Query(min_length=3)
```

This is the old/non-`Annotated` style.

Again, the documentation recommends the `Annotated` version:

```python
q: Annotated[str, Query(min_length=3)]
```

---

# 3. Required Parameter That Can Be `None`

This is a subtle but **very important** concept.

You can have a parameter that:

1. Is **required**
2. Can contain `None`

These sound contradictory, but they aren't.

Consider:

```python
q: Annotated[str | None, Query(min_length=3)]
```

There is **no default value**.

Therefore:

```text
Parameter is required → YES
```

But:

```python
str | None
```

means:

```text
None is an allowed value → YES
```

So conceptually:

```text
Must the client provide q? → YES
Can q be None?             → YES
```

---

## The important distinction

Compare these:

### Optional

```python
q: Annotated[str | None, Query(min_length=3)] = None
```

Means:

> The client doesn't have to provide `q`.

---

### Required, but can be `None`

```python
q: Annotated[str | None, Query(min_length=3)]
```

Means:

> The client must provide `q`, but `None` is an allowed value.

The key difference is the **default value**.

---

# 4. Query Parameter Lists / Multiple Values

A query parameter can appear **multiple times** in the URL.

For example:

```text
/items/?q=foo&q=bar
```

You can tell FastAPI to collect these values into a Python list.

Use:

```python
q: Annotated[list[str] | None, Query()] = None
```

Now:

```text
q=foo
q=bar
```

becomes:

```python
["foo", "bar"]
```

---

## Example

```python
@app.get("/items/")
async def read_items(
    q: Annotated[list[str] | None, Query()] = None
):
    return {"q": q}
```

Request:

```text
GET /items/?q=foo&q=bar
```

Result:

```json
{
  "q": ["foo", "bar"]
}
```

So:

```text
URL
 ↓
q=foo&q=bar
 ↓
Python
 ↓
["foo", "bar"]
```

---

# 5. Why Do We Need `Query()` for Lists?

This is important.

If you write:

```python
q: list[str]
```

FastAPI may interpret that as a **request body**, rather than a query parameter.

If you specifically want a list coming from the query string, explicitly use:

```python
Query()
```

For example:

```python
q: Annotated[list[str] | None, Query()] = None
```

This tells FastAPI:

> `q` is a query parameter, and it can have multiple values.

The automatic API documentation will also understand this and provide an interface for entering multiple values.

---

# 6. List Query Parameters with Defaults

You can also provide a default list.

Example:

```python
q: Annotated[list[str], Query()] = ["foo", "bar"]
```

If the client doesn't provide `q`:

```text
GET /items/
```

then:

```python
q == ["foo", "bar"]
```

The response could be:

```json
{
  "q": ["foo", "bar"]
}
```

---

## Old style

You may see:

```python
q: list[str] = Query(default=["foo", "bar"])
```

Again, modern FastAPI prefers:

```python
q: Annotated[list[str], Query()] = ["foo", "bar"]
```

---

# 7. Using Just `list`

You don't necessarily have to specify the type inside the list.

You can write:

```python
q: Annotated[list, Query()] = []
```

instead of:

```python
q: Annotated[list[str], Query()] = []
```

But there's an important difference.

---

## `list[str]`

```python
list[str]
```

means:

> This must be a list, and every item must be a string.

FastAPI/Pydantic can validate and document that.

---

## `list`

```python
list
```

only means:

> This is a list.

FastAPI **doesn't know what type the items should be**.

So it cannot validate the contents properly.

---

### Example

```python
list[int]
```

FastAPI knows:

```text
[1, 2, 3]       ✅
["hello", "x"]  ❌
```

But with:

```python
list
```

FastAPI doesn't have that information.

### Recommendation

Be specific whenever possible:

```python
list[str]
```

rather than:

```python
list
```

---

# 8. Adding More Metadata

`Query()` isn't only for validation.

You can also provide **extra information** about the parameter.

This information gets included in:

- OpenAPI schema
- Automatic FastAPI documentation
- Other tools that use OpenAPI

For example:

```python
Query(
    title="Query string",
    min_length=3
)
```

---

# 9. `title`

You can give the parameter a title:

```python
q: Annotated[
    str | None,
    Query(
        title="Query string",
        min_length=3
    )
] = None
```

The title helps describe the parameter in the generated API documentation.

Think:

```python
title="Query string"
```

as:

> A human-readable name/label for this parameter.

---

# 10. `description`

You can also provide a longer explanation:

```python
q: Annotated[
    str | None,
    Query(
        title="Query string",
        description="Query string for the items to search in the database that have a good match",
        min_length=3,
    )
] = None
```

Now the generated API documentation can show something like:

```text
Query string

Query string for the items to search in the database
that have a good match
```

So:

```python
title=...
```

is the short label.

And:

```python
description=...
```

is the longer explanation.

---

# 11. OpenAPI Metadata

Why bother adding these?

Because FastAPI generates an **OpenAPI schema** for your API.

That schema can be consumed by:

- FastAPI's automatic docs
- API documentation tools
- Code-generation tools
- Other OpenAPI-compatible tools

However, different tools don't necessarily support **every OpenAPI feature** equally.

So some tools might not display all the metadata you provide.

---

# 12. Alias Parameters

Here's a common situation.

You want your URL to look like:

```text
/items/?item-query=foobaritems
```

But Python variable names cannot contain `-`.

You can't write:

```python
item-query
```

as a Python variable.

You could use:

```python
item_query
```

but the URL needs to be exactly:

```text
item-query
```

That's where `alias` comes in.

---

# 13. Using `alias`

You can write:

```python
q: Annotated[
    str | None,
    Query(alias="item-query")
] = None
```

Now:

```text
URL parameter → item-query
Python variable → q
```

So the client sends:

```text
/items/?item-query=foobaritems
```

but your Python function receives:

```python
q = "foobaritems"
```

---

## Mental model

```text
Client
   ↓
item-query=foobaritems
   ↓
FastAPI
   ↓
q = "foobaritems"
```

The `alias` connects the external parameter name to your Python parameter.

---

# 14. Deprecating Parameters

Suppose you have an API parameter that you no longer want people to use.

But you **cannot remove it immediately** because existing clients still depend on it.

You can mark it as **deprecated**.

Use:

```python
deprecated=True
```

Example:

```python
q: Annotated[
    str | None,
    Query(
        alias="item-query",
        deprecated=True
    )
] = None
```

This tells API documentation:

> This parameter still exists, but users should stop using it.

---

## Why is this useful?

Imagine your API currently has:

```text
item-query
```

but you want clients to eventually use:

```text
search
```

You can't necessarily delete `item-query` immediately.

Instead:

```text
item-query → deprecated
search     → new parameter
```

Clients get time to migrate.

The automatic docs will show the parameter as deprecated.

---

# 15. Combining Everything

You can put many `Query()` options together.

For example:

```python
q: Annotated[
    str | None,
    Query(
        alias="item-query",
        title="Query string",
        description="Query string for searching items",
        min_length=3,
        max_length=50,
        pattern="^fixedquery$",
        deprecated=True,
    ),
] = None
```

This one parameter has:

```text
Optional                → yes
Alias                   → item-query
Title                   → Query string
Description             → provided
Minimum length          → 3
Maximum length          → 50
Pattern                 → ^fixedquery$
Deprecated              → yes
```

This is a good example of how `Annotated` lets you attach lots of metadata and validation to the same parameter.

---

# 16. Hide a Parameter from OpenAPI

Sometimes you have a query parameter that you want your application to accept, but you **don't want it shown in the automatic API documentation**.

Use:

```python
include_in_schema=False
```

Example:

```python
hidden_query: Annotated[
    str | None,
    Query(include_in_schema=False)
] = None
```

Now:

```text
FastAPI accepts hidden_query
```

but:

```text
OpenAPI documentation → doesn't show it
```

---

## Important distinction

This does **not** mean the parameter is secure or inaccessible.

It only means:

> Don't include this parameter in the generated OpenAPI schema/documentation.

Someone who knows the parameter exists can still send it.

So:

```python
include_in_schema=False
```

≠ security.

It is simply a **documentation/schema setting**.

---

# 17. Custom Validation

So far we've used built-in validation:

```python
min_length
max_length
pattern
```

But sometimes your validation rule is more specific.

For example:

> An ID must start with either `isbn-` or `imdb-`.

That's custom validation.

FastAPI lets you create your own validation function.

---

# 18. `AfterValidator`

For custom validation, you can use Pydantic's:

```python
AfterValidator
```

Example:

```python
from pydantic import AfterValidator
```

Then create a function:

```python
def check_valid_id(id: str):
    if not id.startswith(("isbn-", "imdb-")):
        raise ValueError(
            'Invalid ID format, it must start with "isbn-" or "imdb-"'
        )
    return id
```

Then attach it to the type:

```python
id: Annotated[
    str | None,
    AfterValidator(check_valid_id)
] = None
```

---

# 19. How `AfterValidator` Works

The important concept is:

```python
AfterValidator(check_valid_id)
```

means:

> First perform the normal validation/type conversion, then run my custom validation function.

The flow is roughly:

```text
Request
   ↓
FastAPI/Pydantic normal validation
   ↓
Is it a string?
   ↓
AfterValidator
   ↓
check_valid_id()
   ↓
Valid? → continue
Invalid? → validation error
```

---

# 20. Understanding the Custom Validator

Here's the function again:

```python
def check_valid_id(id: str):
    if not id.startswith(("isbn-", "imdb-")):
        raise ValueError(
            'Invalid ID format, it must start with "isbn-" or "imdb-"'
        )
    return id
```

The important line is:

```python
id.startswith(("isbn-", "imdb-"))
```

It checks whether the string starts with either:

```text
isbn-
```

or:

```text
imdb-
```

---

## Valid examples

```text
isbn-9781529046137
```

✅

```text
imdb-tt0371724
```

✅

---

## Invalid examples

```text
book-123
```

❌

```text
9781529046137
```

❌

```text
movie-123
```

❌

If invalid:

```python
raise ValueError(...)
```

causes validation to fail.

---

# 21. Why Does `startswith()` Have a Tuple?

Python's:

```python
startswith()
```

can accept a tuple.

For example:

```python
id.startswith(("isbn-", "imdb-"))
```

means:

> Does `id` start with `isbn-` OR `imdb-`?

You could think of it as:

```python
id.startswith("isbn-") or id.startswith("imdb-")
```

The tuple version is just cleaner.

---

# 22. `BeforeValidator` and Other Validators

The documentation also mentions:

```python
BeforeValidator
```

and other Pydantic validators.

The important difference for now:

### `AfterValidator`

Runs **after** normal validation.

### `BeforeValidator`

Runs **before** normal validation.

You don't need to master all validators right now.

The important FastAPI concept from this section is:

```python
Annotated[
    YourType,
    AfterValidator(your_function)
]
```

---

# 23. Custom Validation Should Usually Be Local

This is a **very important limitation**.

Custom validators like `AfterValidator` are appropriate when the validation can be performed using **only the data in the request**.

For example:

```text
Does ID start with "isbn-"?
```

You can answer that just by looking at the ID.

But suppose you need to ask:

> Does this user ID exist in my database?

That's different.

You need an external component:

```text
Request
  ↓
Database
  ↓
Does user exist?
```

For this kind of validation, the documentation recommends using **FastAPI Dependencies** instead.

So:

### Use `AfterValidator` for:

```text
"Does this value have the correct format?"
```

### Use Dependencies for:

```text
"Does this value exist in my database?"
"Is this API key valid?"
"Does another API confirm this?"
```

---

# 24. The Random Item Example

The documentation's custom validation example also contains some normal Python code.

It has:

```python
data = {
    "isbn-9781529046137": "The Hitchhiker's Guide to the Galaxy",
    "imdb-tt0371724": "The Hitchhiker's Guide to the Galaxy",
    "isbn-9781439512982": "Isaac Asimov: The Complete Stories, Vol. 2",
}
```

This is just a Python dictionary.

The keys are IDs.

The values are book/movie names.

---

## If an ID is provided

The code does:

```python
item = data.get(id)
```

So if:

```text
id = "imdb-tt0371724"
```

then:

```python
item
```

becomes:

```text
"The Hitchhiker's Guide to the Galaxy"
```

---

# 25. What If No ID Is Provided?

The code has:

```python
if id:
    item = data.get(id)
else:
    id, item = random.choice(list(data.items()))
```

So if the client doesn't provide an ID, FastAPI enters the `else`.

Then:

```python
data.items()
```

gives the dictionary's key/value pairs.

Something conceptually like:

```python
[
    ("isbn-9781529046137", "The Hitchhiker's Guide to the Galaxy"),
    ("imdb-tt0371724", "The Hitchhiker's Guide to the Galaxy"),
    ("isbn-9781439512982", "Isaac Asimov: The Complete Stories, Vol. 2")
]
```

---

# 26. Why `list(data.items())`?

`data.items()` gives an iterable containing the dictionary's key/value pairs.

The code converts it to a list:

```python
list(data.items())
```

Now it has a normal list.

Then:

```python
random.choice(...)
```

can choose one item randomly.

For example:

```python
random.choice(list(data.items()))
```

might return:

```python
(
    "imdb-tt0371724",
    "The Hitchhiker's Guide to the Galaxy"
)
```

---

# 27. Unpacking the Tuple

This line:

```python
id, item = random.choice(list(data.items()))
```

takes the two values and assigns them to:

```python
id
```

and:

```python
item
```

So if the random result is:

```python
("imdb-tt0371724", "The Hitchhiker's Guide to the Galaxy")
```

then:

```python
id = "imdb-tt0371724"

item = "The Hitchhiker's Guide to the Galaxy"
```

This lets the API return a random item when no ID was provided.

---

# 28. The Full Custom Validation Example

The important parts look like this:

```python
import random
from typing import Annotated

from fastapi import FastAPI
from pydantic import AfterValidator

app = FastAPI()

data = {
    "isbn-9781529046137": "The Hitchhiker's Guide to the Galaxy",
    "imdb-tt0371724": "The Hitchhiker's Guide to the Galaxy",
    "isbn-9781439512982": "Isaac Asimov: The Complete Stories, Vol. 2",
}


def check_valid_id(id: str):
    if not id.startswith(("isbn-", "imdb-")):
        raise ValueError(
            'Invalid ID format, it must start with "isbn-" or "imdb-"'
        )
    return id


@app.get("/items/")
async def read_items(
    id: Annotated[
        str | None,
        AfterValidator(check_valid_id)
    ] = None,
):
    if id:
        item = data.get(id)
    else:
        id, item = random.choice(list(data.items()))

    return {"id": id, "name": item}
```

Don't get distracted by the random-selection code.

The **FastAPI concept being taught** is mainly this:

```python
id: Annotated[
    str | None,
    AfterValidator(check_valid_id)
] = None
```

---

# 29. Complete Recap

This section added several capabilities to what you learned previously.

## Default values

```python
q: Annotated[str, Query(min_length=3)] = "fixedquery"
```

A default value means the parameter is **optional**.

---

## Required parameters

```python
q: Annotated[str, Query(min_length=3)]
```

No default value means the parameter is **required**.

---

## Required + `None`

```python
q: Annotated[str | None, Query(min_length=3)]
```

Means:

> The parameter is required, but `None` is an allowed type.

---

## Multiple query values

```python
q: Annotated[list[str] | None, Query()] = None
```

Allows:

```text
?q=foo&q=bar
```

and produces:

```python
["foo", "bar"]
```

---

## List with a default

```python
q: Annotated[list[str], Query()] = ["foo", "bar"]
```

If no values are supplied:

```python
q == ["foo", "bar"]
```

---

## `list` vs `list[str]`

```python
list[str]
```

FastAPI knows the items are strings.

```python
list
```

FastAPI doesn't know the contents' type.

Prefer:

```python
list[str]
```

when possible.

---

## Metadata

```python
Query(
    title="Query string",
    description="Search description..."
)
```

Adds information to the generated OpenAPI documentation.

---

## Alias

```python
Query(alias="item-query")
```

Lets the URL use:

```text
?item-query=hello
```

while Python can use:

```python
q
```

---

## Deprecation

```python
Query(deprecated=True)
```

Marks a parameter as deprecated in the API documentation.

It means:

> "This still works, but clients should stop using it."

---

## Hide from OpenAPI

```python
Query(include_in_schema=False)
```

Removes the parameter from generated API documentation.

**It does not make the parameter secure.**

---

## Custom validation

```python
AfterValidator(check_valid_id)
```

Lets you create your own validation rule.

Example:

```python
def check_valid_id(id: str):
    if not id.startswith(("isbn-", "imdb-")):
        raise ValueError("Invalid ID")
    return id
```

---

# 30. The Big Picture

At this point, you should see `Query()` as more than just validation.

You can use it to control:

```text
                  Query()
                     │
       ┌─────────────┼──────────────┐
       ↓             ↓              ↓
   Validation     Metadata       Behavior
       │             │              │
 min_length       title           alias
 max_length       description     deprecated
 pattern                          include_in_schema
```

And when built-in validation isn't enough:

```text
Annotated
    +
AfterValidator
    +
your function
```

gives you custom validation.

---

# 31. Final Cheat Sheet

| Feature           | Code                      | Purpose                     |
| ----------------- | ------------------------- | --------------------------- |
| Default           | `= "hello"`               | Makes parameter optional    |
| Required          | No default                | Parameter must be provided  |
| Allow `None`      | `str \| None`             | `None` is a valid type      |
| Minimum length    | `min_length=3`            | String must be ≥ 3 chars    |
| Maximum length    | `max_length=50`           | String must be ≤ 50 chars   |
| Pattern           | `pattern="..."`           | String must match a pattern |
| Multiple values   | `list[str]` + `Query()`   | `?q=a&q=b`                  |
| Title             | `title="..."`             | Documentation label         |
| Description       | `description="..."`       | Documentation explanation   |
| Alias             | `alias="item-query"`      | External URL name           |
| Deprecated        | `deprecated=True`         | Mark parameter as old       |
| Hide from docs    | `include_in_schema=False` | Hide from OpenAPI           |
| Custom validation | `AfterValidator(...)`     | Your own validation logic   |

### The most important patterns to remember

**Optional:**

```python
q: Annotated[str | None, Query()] = None
```

**Required:**

```python
q: Annotated[str, Query()]
```

**Required but allows `None`:**

```python
q: Annotated[str | None, Query()]
```

**List/multiple values:**

```python
q: Annotated[list[str], Query()]
```

**Custom validation:**

```python
q: Annotated[str, AfterValidator(my_validator)]
```

And the overall rule remains:

> **Use `Annotated` for FastAPI metadata/validation, and use the normal Python default (`= ...`) for the actual default value.**
