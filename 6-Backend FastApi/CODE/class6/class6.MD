# FastAPI - Path Parameters & Numeric Validations

---

# 1. What is this section about?

Previously, you learned how to add validation and metadata to **query parameters** using:

```python
Query()
```

For example:

```text
/items/?q=hello
```

Now we're going to do the same thing for **path parameters** using:

```python
Path()
```

For example:

```text
/items/123
```

where:

```python
item_id = 123
```

The basic idea is:

```text
Query parameter → Query()
Path parameter  → Path()
```

Both can have validation and metadata.

---

# 2. Import `Path`

You import:

```python
from typing import Annotated

from fastapi import FastAPI, Path, Query
```

Then you can write:

```python
@app.get("/items/{item_id}")
async def read_items(
    item_id: Annotated[
        int,
        Path(title="The ID of the item to get")
    ],
    q: Annotated[
        str | None,
        Query(alias="item-query")
    ] = None,
):
    ...
```

There are two parameters here:

### `item_id`

A **path parameter**:

```text
/items/{item_id}
```

and:

```python
Path(...)
```

is used for its metadata/validation.

### `q`

A **query parameter**:

```text
/items/123?q=hello
```

and:

```python
Query(...)
```

is used for it.

---

# 3. `Path()` is Like `Query()`

This is the main idea.

You already know:

```python
Query(
    min_length=3,
    max_length=50
)
```

You can use similar metadata and validation with:

```python
Path(
    ...
)
```

For example:

```python
item_id: Annotated[
    int,
    Path(title="The ID of the item to get")
]
```

The `title` doesn't change the actual value.

It simply provides information for the generated API documentation.

---

# 4. Why Use `Path()`?

Suppose you have:

```python
@app.get("/items/{item_id}")
async def read_items(item_id: int):
    ...
```

FastAPI already knows:

> `item_id` is a path parameter because `{item_id}` appears in the URL.

But maybe you want to add:

- validation
- title
- description
- numeric constraints
- other metadata

That's when you use:

```python
Path()
```

For example:

```python
item_id: Annotated[
    int,
    Path(title="The ID of the item to get")
]
```

---

# 5. Old Style vs `Annotated`

Just like with `Query()`, there are two styles.

### Recommended

```python
item_id: Annotated[
    int,
    Path(title="The ID of the item to get")
]
```

### Older/non-`Annotated` style

```python
item_id: int = Path(
    title="The ID of the item to get"
)
```

FastAPI recommends the `Annotated` version.

Support for `Annotated` was added in FastAPI **0.95.0**, and the documentation recommends using at least **0.95.1** if you want to use it.

---

# 6. Path Parameters Are Always Required

This is **very important**.

A path parameter is always required.

Why?

Because it's literally part of the URL structure.

If your route is:

```python
@app.get("/items/{item_id}")
```

then:

```text
/items/123
```

is valid.

But:

```text
/items/
```

doesn't match that route.

Therefore `item_id` is automatically required.

---

## Even this doesn't make it optional

You might think:

```python
item_id: int | None = None
```

would make it optional.

It doesn't.

If the route is:

```python
/items/{item_id}
```

then `item_id` is still required.

The URL structure itself requires it.

### Remember

```text
Query parameter:
can be optional

Path parameter:
always required
```

---

# 7. Ordering Function Parameters

This section is mostly about a **Python issue**, not a FastAPI issue.

Suppose you have:

```python
q: str
```

and:

```python
item_id: int = Path(...)
```

Python normally doesn't allow a parameter without a default to come **after** one with a default.

For example, Python doesn't like:

```python
def example(
    item_id: int = something,
    q: str
):
    ...
```

because:

```text
item_id → has a default
q       → doesn't have a default
```

Python's rule normally requires required parameters to come before parameters with defaults.

---

# 8. FastAPI Doesn't Care About Parameter Order

FastAPI identifies parameters using things like:

- parameter name
- type
- `Query()`
- `Path()`
- other parameter declarations

So FastAPI doesn't care whether you write:

```python
q, item_id
```

or:

```python
item_id, q
```

The problem is mainly **Python's function syntax rules**.

---

# 9. Solution: Reorder the Parameters

You can simply put the required parameter first.

For example:

```python
@app.get("/items/{item_id}")
async def read_items(
    q: str,
    item_id: int = Path(
        title="The ID of the item to get"
    )
):
    ...
```

Now:

```text
q
↓
required, no default

item_id
↓
has a default because Path(...) is being used
```

Python is happy.

FastAPI still correctly understands:

```text
q → query parameter
item_id → path parameter
```

---

# 10. `Annotated` Makes This Easier

This is another reason `Annotated` is recommended.

With:

```python
item_id: Annotated[
    int,
    Path(title="The ID of the item to get")
]
```

`Path()` is no longer being used as the function parameter's actual default value.

So you don't have the same ordering problem.

You can write:

```python
@app.get("/items/{item_id}")
async def read_items(
    item_id: Annotated[
        int,
        Path(title="The ID of the item to get")
    ],
    q: str,
):
    ...
```

Both parameters are required, and Python has no problem.

---

# 11. A Python Trick: `*`

There's another way to solve the ordering issue when you're using the old/non-`Annotated` style.

You can put:

```python
*
```

at the beginning of the function parameters:

```python
async def read_items(
    *,
    item_id: int = Path(
        title="The ID of the item to get"
    ),
    q: str
):
```

---

# 12. What Does `*` Mean in Python?

In this position:

```python
def example(*, a, b):
```

the `*` tells Python:

> Everything after this must be passed as a keyword argument.

These are called **keyword arguments (`kwargs`)**.

FastAPI can handle this perfectly.

The important thing here is that the `*` allows you to have:

```python
item_id: int = Path(...)
```

before:

```python
q: str
```

without Python complaining.

---

# 13. Why You Probably Won't Need `*`

If you use:

```python
Annotated
```

you generally don't need this trick.

For example:

```python
@app.get("/items/{item_id}")
async def read_items(
    item_id: Annotated[
        int,
        Path(title="The ID of the item to get")
    ],
    q: str,
):
    ...
```

This is cleaner.

So the practical advice is:

> **Use `Annotated` and don't worry about the `*` trick unless you're working with older/non-`Annotated` code.**

---

# 14. Numeric Validation

Now we get to the main new concept:

**numeric validation**.

With `Path()` and `Query()`, you can put restrictions on numbers.

For example:

```python
item_id: Annotated[
    int,
    Path(
        title="The ID of the item to get",
        ge=1
    )
]
```

Here:

```python
ge=1
```

means:

> Greater than or equal to 1.

So:

```text
1   ✅
2   ✅
100 ✅
```

But:

```text
0   ❌
-1  ❌
```

---

# 15. Understanding `ge`

`ge` stands for:

```text
greater than or equal
```

So:

```python
ge=1
```

means:

```text
value >= 1
```

Examples:

```text
1    ✅
1.5  ✅ (if the type allows it)
2    ✅
0.9  ❌ for integer type anyway
0    ❌
-5   ❌
```

For an `int`, the practical valid values are:

```text
1, 2, 3, 4, ...
```

---

# 16. `gt` — Greater Than

You also have:

```python
gt
```

which means:

> Greater than.

For example:

```python
Path(gt=0)
```

means:

```text
value > 0
```

Notice the difference:

### `ge=0`

```text
value >= 0
```

So `0` is allowed.

### `gt=0`

```text
value > 0
```

So `0` is **not** allowed.

---

# 17. `le` — Less Than or Equal

`le` means:

> Less than or equal.

Example:

```python
Path(le=1000)
```

means:

```text
value <= 1000
```

Therefore:

```text
1000 ✅
999  ✅
1    ✅
1001 ❌
```

---

# 18. `lt` — Less Than

`lt` means:

> Less than.

Example:

```python
Path(lt=1000)
```

means:

```text
value < 1000
```

Therefore:

```text
999  ✅
500  ✅
1000 ❌
1001 ❌
```

---

# 19. The Four Numeric Validators

These four are extremely important.

| Validator | Meaning               | Example               |
| --------- | --------------------- | --------------------- |
| `gt`      | greater than          | `gt=0` → `x > 0`      |
| `ge`      | greater than or equal | `ge=0` → `x >= 0`     |
| `lt`      | less than             | `lt=100` → `x < 100`  |
| `le`      | less than or equal    | `le=100` → `x <= 100` |

### Easy memory trick

```text
g = greater
l = less

t = than
e = equal
```

So:

```text
gt → greater than
ge → greater/equal
lt → less than
le → less/equal
```

---

# 20. Combining Numeric Validations

You can combine them.

For example:

```python
item_id: Annotated[
    int,
    Path(
        title="The ID of the item to get",
        gt=0,
        le=1000
    )
]
```

This means:

```text
item_id > 0
AND
item_id <= 1000
```

So the valid range is:

```text
1 → 1000
```

for an integer.

---

## Examples

```text
0       ❌
1       ✅
500     ✅
1000    ✅
1001    ❌
```

This is a very common pattern for IDs.

---

# 21. Numeric Validation Works with Query Parameters Too

These rules aren't limited to `Path()`.

You can also use them with:

```python
Query()
```

For example:

```python
size: Annotated[
    float,
    Query(gt=0, lt=10.5)
]
```

This means:

```text
size > 0
AND
size < 10.5
```

---

# 22. Numeric Validation with `float`

This is where `gt` becomes particularly useful.

Suppose you want:

> The number must be greater than 0.

You might think:

```python
ge=0
```

But that allows:

```text
0
```

If you use:

```python
gt=0
```

then:

```text
0.0 ❌
0   ❌
0.5 ✅
1.0 ✅
10.4 ✅
```

This matters with floats because values can exist **between** integers.

---

# 23. `lt` with Floats

The same idea applies to:

```python
lt=10.5
```

This means:

```text
value < 10.5
```

So:

```text
10.4  ✅
10.49 ✅
10.5  ❌
10.6  ❌
```

---

# 24. Full Example with Path + Query + Float

Here's the documentation's more complete example:

```python
from typing import Annotated

from fastapi import FastAPI, Path, Query

app = FastAPI()


@app.get("/items/{item_id}")
async def read_items(
    *,
    item_id: Annotated[
        int,
        Path(
            title="The ID of the item to get",
            ge=0,
            le=1000
        )
    ],
    q: str,
    size: Annotated[
        float,
        Query(gt=0, lt=10.5)
    ],
):
    results = {"item_id": item_id}

    if q:
        results.update({"q": q})

    if size:
        results.update({"size": size})

    return results
```

Let's break down the parameters.

---

## `item_id`

```python
item_id: Annotated[
    int,
    Path(ge=0, le=1000)
]
```

Means:

```text
Type → int
Minimum → 0
Maximum → 1000
```

So:

```text
0 → 1000
```

is allowed.

---

## `q`

```python
q: str
```

Means:

> Required string query parameter.

There is no default.

---

## `size`

```python
size: Annotated[
    float,
    Query(gt=0, lt=10.5)
]
```

Means:

> Required floating-point query parameter between 0 and 10.5, excluding both boundaries.

So:

```text
0       ❌
0.1     ✅
5.5     ✅
10.4    ✅
10.5    ❌
```

---

# 25. What Does the URL Look Like?

With this route:

```python
@app.get("/items/{item_id}")
```

and:

```python
q: str
size: float
```

a request could look like:

```text
/items/50?q=hello&size=5.5
```

FastAPI extracts:

```python
item_id = 50
q = "hello"
size = 5.5
```

Then it validates:

```text
item_id
50 >= 0       ✅
50 <= 1000    ✅

size
5.5 > 0       ✅
5.5 < 10.5    ✅
```

Everything passes.

---

# 26. What Happens if Validation Fails?

FastAPI automatically rejects invalid values.

For example:

```text
/items/2000?q=hello&size=5
```

Here:

```text
item_id = 2000
```

but the maximum is:

```text
1000
```

So validation fails.

Similarly:

```text
/items/50?q=hello&size=15
```

fails because:

```text
15 < 10.5
```

is false.

You don't have to manually write:

```python
if item_id > 1000:
    ...
```

FastAPI handles it.

---

# 27. `Path()` and `Query()` Share Many Features

At this point, you can see the pattern:

```python
Query(...)
```

and:

```python
Path(...)
```

both support metadata and validation.

For example:

```python
Query(
    title="...",
    description="...",
    gt=0,
    le=100
)
```

and:

```python
Path(
    title="...",
    description="...",
    gt=0,
    le=100
)
```

The exact options depend somewhat on the type, but the general idea is shared.

---

# 28. Why This Is Useful

Instead of writing validation manually:

```python
if item_id < 1:
    raise ...
```

you can declare it directly:

```python
item_id: Annotated[
    int,
    Path(ge=1)
]
```

This gives you:

```text
Validation
+
Automatic error handling
+
OpenAPI documentation
```

all from the parameter declaration.

---

# 29. Recap — Everything in This Section

The section teaches two major things:

## A. `Path()`

Use:

```python
Path(...)
```

for **path parameter** metadata and validation.

Example:

```python
item_id: Annotated[
    int,
    Path(title="The ID of the item")
]
```

---

## B. Numeric validation

You can restrict numbers with:

```python
gt
ge
lt
le
```

For example:

```python
Path(
    ge=1,
    le=1000
)
```

means:

```text
1 <= value <= 1000
```

---

# 30. Numeric Validation Cheat Sheet

```python
gt=0
```

means:

```text
x > 0
```

---

```python
ge=0
```

means:

```text
x >= 0
```

---

```python
lt=10
```

means:

```text
x < 10
```

---

```python
le=10
```

means:

```text
x <= 10
```

---

### Combine them

```python
gt=0, lt=10
```

means:

```text
0 < x < 10
```

```python
ge=0, le=10
```

means:

```text
0 <= x <= 10
```

---

# 31. Important `Annotated` Pattern

For modern FastAPI code, remember:

```python
item_id: Annotated[
    int,
    Path(
        title="The ID of the item",
        ge=1,
        le=1000
    )
]
```

Think of it as:

```text
item_id
   │
   ├── int
   │    └── Python type
   │
   └── Path(...)
        ├── title
        ├── ge
        └── le
```

The actual parameter doesn't get a default value here, so it's required.

---

# 32. One Important Technical Detail

The documentation mentions that:

```python
Query
Path
```

and similar FastAPI parameter functions are actually **functions that return objects of classes with the same names**.

In simple terms, when you write:

```python
Query(...)
```

you're calling a function.

That function returns a `Query` object.

Same idea with:

```python
Path(...)
```

Why does FastAPI do this instead of just exposing the classes directly?

One reason is **better editor/type-checking support**.

It helps your normal Python editor understand the code without requiring special configuration to suppress type-related warnings.

You don't need to worry about this detail when building APIs. Just remember:

> `Query()` and `Path()` are the tools you use to attach FastAPI parameter information.

---

# 33. Final Mental Model

You now have this hierarchy:

```text
FastAPI parameter
       │
       ├── Query parameter
       │       └── Query(...)
       │
       └── Path parameter
               └── Path(...)
```

Both can provide:

```text
        Validation
            +
        Metadata
            +
      OpenAPI docs
```

And for numbers:

```text
gt → >
ge → >=
lt → <
le → <=
```

### The one sentence to remember

> **`Path()` does for path parameters what `Query()` does for query parameters, and `gt/ge/lt/le` let you put numeric boundaries on those values.**
