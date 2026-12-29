# FastAPI - Response Model / Return Type

## 1. What is a Response Model?

A **response model** tells FastAPI:

> “This is the shape/type of data my API endpoint will return.”

You can specify it using the **return type annotation** of your path operation function.

For example:

```python
@app.get("/items/")
async def read_items() -> list[Item]:
    return [
        Item(name="Portal Gun", price=42.0),
        Item(name="Plumbus", price=32.0),
    ]
```

Here:

```python
-> list[Item]
```

means:

> This endpoint returns a list of `Item` objects.

You can use normal Python types such as:

- `int`
- `float`
- `str`
- `bool`
- `list`
- `dict`

and Pydantic models.

### What does FastAPI do with this type?

FastAPI uses the return type for **four important things**:

### 1. Validate the response

FastAPI checks whether your function actually returned data matching the declared type.

If your function is supposed to return:

```python
Item
```

but returns invalid data, FastAPI treats that as an **error in your application code**.

This prevents your API from accidentally sending incorrectly shaped data to clients.

---

### 2. Generate JSON Schema

FastAPI uses the response type to create a **JSON Schema** in OpenAPI.

That schema is used by:

- FastAPI's automatic documentation
- API client code generators

So your API documentation knows exactly what the endpoint returns.

---

### 3. Serialize the response to JSON

FastAPI uses Pydantic to convert the returned data into JSON-compatible data.

Pydantic's serialization is implemented in Rust, making it very fast.

---

### 4. Filter the returned data

This is extremely important.

FastAPI will make sure that the response contains **only the fields defined by the response type**.

For example, if your response model contains:

```python
class User(BaseModel):
    username: str
    email: str
```

but your function returns:

```python
{
    "username": "john",
    "email": "john@example.com",
    "password": "secret"
}
```

the `password` can be removed from the API response because it isn't part of the response model.

### Why is this important?

**Security.**

It prevents accidentally exposing private or sensitive data.

---

# 2. `response_model` Parameter

Sometimes the data your function returns doesn't exactly match the type you want your API to expose.

For example, your function might return:

```python
dict
```

or a database object, but you want the API response to follow a Pydantic model.

You can use:

```python
response_model=Item
```

inside the path operation decorator.

Example:

```python
@app.post("/items/", response_model=Item)
async def create_item(item: Item) -> Any:
    return item
```

You can use `response_model` with:

```python
@app.get()
@app.post()
@app.put()
@app.delete()
```

and other path operations.

### Important

`response_model` belongs to the **decorator**:

```python
@app.get("/items/", response_model=Item)
```

It is NOT a parameter of your Python function.

---

## What can `response_model` contain?

It accepts the same kinds of types that you can use for Pydantic fields.

For example:

```python
response_model=Item
```

or:

```python
response_model=list[Item]
```

FastAPI will then use that model for:

- documentation
- validation
- serialization
- output filtering

---

## Why use `Any` as the return type?

Sometimes your editor or `mypy` complains because the actual returned Python object doesn't match the declared response type.

You can write:

```python
@app.get("/items/", response_model=Item)
async def read_item() -> Any:
    return some_database_object
```

Here:

```python
-> Any
```

tells Python's type-checking tools:

> “I intentionally return something whose exact Python type isn't specified here.”

But FastAPI still uses:

```python
response_model=Item
```

for:

- validation
- documentation
- serialization
- filtering

So `Any` does **not** disable FastAPI's response handling.

---

# 3. `response_model` Priority

What happens if you specify both?

```python
@app.get("/items/", response_model=Item)
async def read_items() -> list[Something]:
    ...
```

The answer is:

> **`response_model` wins.**

FastAPI will use `response_model` as the actual response model.

This is useful when:

- your Python function returns one type
- but you want FastAPI to expose another type

You can still keep the correct Python return annotation for your editor and type-checker.

---

## `response_model=None`

You can completely disable FastAPI's response-model generation:

```python
@app.get("/items/", response_model=None)
```

This is useful when your return type annotation contains something that FastAPI cannot turn into a Pydantic response model.

We'll see this situation later.

---

# 4. Returning the Same Input Data

Consider a user model:

```python
class UserIn(BaseModel):
    username: str
    password: str
    email: EmailStr
    full_name: str | None = None
```

Notice that it contains:

```python
password: str
```

Now imagine:

```python
@app.post("/user/")
async def create_user(user: UserIn) -> UserIn:
    return user
```

The input model and output model are the **same**.

So if the client sends:

```json
{
  "username": "john",
  "password": "secret123",
  "email": "john@example.com"
}
```

the API can return the password too.

That's dangerous.

Even though the user who created the account knows their own password, using the same model elsewhere could accidentally expose passwords to other clients.

### Important security rule

**Never store plaintext passwords or return plaintext passwords from your API.**

Passwords should be securely hashed before storage.

---

## `EmailStr`

The example uses:

```python
from pydantic import EmailStr
```

`EmailStr` validates email addresses.

To use it, install `email-validator`:

```bash
uv add email-validator
```

or:

```bash
uv add "pydantic[email]"
```

---

# 5. Add a Separate Output Model

The better approach is to use **different models for input and output**.

Input:

```python
class UserIn(BaseModel):
    username: str
    password: str
    email: EmailStr
    full_name: str | None = None
```

Output:

```python
class UserOut(BaseModel):
    username: str
    email: EmailStr
    full_name: str | None = None
```

Notice:

```python
UserIn
```

has `password`.

But:

```python
UserOut
```

doesn't.

Then:

```python
@app.post("/user/", response_model=UserOut)
async def create_user(user: UserIn) -> Any:
    return user
```

The function can return the original `UserIn`, including the password.

But FastAPI sees:

```python
response_model=UserOut
```

and says:

> “Only return the fields defined by `UserOut`.”

Therefore the password is removed.

### Result

Input may contain:

```text
username
password
email
full_name
```

Output contains only:

```text
username
email
full_name
```

This is one of the most important uses of response models:

> **Use the response model as a security boundary for your API output.**

---

# 6. `response_model` vs Return Type

In the previous example, you could theoretically try:

```python
async def create_user(user: UserIn) -> UserOut:
    return user
```

But your editor/type checker will complain.

Why?

Because:

```python
UserIn
```

and:

```python
UserOut
```

are different classes.

You're saying:

> “This function returns `UserOut`.”

but actually returning:

> `UserIn`

So the Python type annotation is incorrect.

That's why this situation is better handled with:

```python
@app.post("/user/", response_model=UserOut)
async def create_user(user: UserIn) -> Any:
    return user
```

---

# 7. Return Type + Data Filtering

There is another useful approach.

Suppose you want:

1. correct Python type annotations
2. editor/mypy support
3. FastAPI output filtering

You can use **inheritance**.

Create a base model:

```python
class BaseUser(BaseModel):
    username: str
    email: EmailStr
    full_name: str | None = None
```

Then:

```python
class UserIn(BaseUser):
    password: str
```

So `UserIn` contains:

```text
username
email
full_name
password
```

while `BaseUser` contains:

```text
username
email
full_name
```

Now:

```python
@app.post("/user/")
async def create_user(user: UserIn) -> BaseUser:
    return user
```

---

## 7.1 Why does the type checker accept this?

`UserIn` inherits from `BaseUser`.

Therefore:

```text
UserIn IS-A BaseUser
```

So returning a `UserIn` where a `BaseUser` is expected is valid from Python's typing perspective.

The editor and `mypy` won't complain.

---

## 7.2 What does FastAPI do?

FastAPI sees:

```python
-> BaseUser
```

and uses that as the response shape.

Therefore it filters the returned `UserIn`.

The returned object contains:

```text
username
email
full_name
password
```

but the response type only allows:

```text
username
email
full_name
```

So `password` is removed.

### The result

You get both:

**Python tooling support**

and

**FastAPI response filtering**

This is why the inheritance approach can be very useful.

---

# 8. Type Annotations and Tooling

Let's look at this from the type-checker's perspective.

```python
class BaseUser(BaseModel):
    username: str
    email: EmailStr
    full_name: str | None = None


class UserIn(BaseUser):
    password: str
```

`UserIn` contains everything from `BaseUser`, plus `password`.

Then:

```python
async def create_user(user: UserIn) -> BaseUser:
```

means:

> The function promises to return a `BaseUser`.

It actually returns a `UserIn`.

That's okay because `UserIn` is a subclass of `BaseUser`.

Therefore:

- editors are happy
- `mypy` is happy
- type checking is correct

---

# 9. FastAPI Data Filtering

FastAPI does **not** simply apply normal Python inheritance rules when deciding which response fields to expose.

Instead, it uses Pydantic to make sure the response follows the declared return type.

This is important because otherwise subclass fields could accidentally leak into the response.

So:

```python
UserIn
```

may have:

```text
username
email
full_name
password
```

but the declared return type:

```python
BaseUser
```

only exposes:

```text
username
email
full_name
```

### Key idea

> **Python inheritance gives you type-checking support; FastAPI/Pydantic gives you response filtering.**

---

# 10. See It in the Automatic Docs

FastAPI's automatic documentation will show the input and output models separately.

Each model gets its own JSON Schema.

So the documentation can clearly show:

### Input

```text
UserIn
├── username
├── password
├── email
└── full_name
```

### Output

```text
BaseUser
├── username
├── email
└── full_name
```

The interactive API documentation also uses these models.

This helps API users understand:

> “What do I send?”

and:

> “What do I receive?”

---

# 11. Other Return Type Annotations

Not every endpoint returns a normal Pydantic model.

Sometimes you return something like a FastAPI `Response` directly.

For example:

```python
@app.get("/portal")
async def get_portal(teleport: bool = False) -> Response:
    if teleport:
        return RedirectResponse(
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        )

    return JSONResponse(
        content={"message": "Here's your interdimensional portal."}
    )
```

Here the return type is:

```python
Response
```

But the actual returned objects are:

```python
RedirectResponse
```

or:

```python
JSONResponse
```

That's fine because both are subclasses of:

```python
Response
```

FastAPI recognizes this special case automatically.

---

# 12. Annotate a Response Subclass

You can also directly use a `Response` subclass as the return type.

For example:

```python
@app.get("/teleport")
async def get_teleport() -> RedirectResponse:
    return RedirectResponse(
        url="https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )
```

This works because:

```text
RedirectResponse
        ↓
     Response
```

`RedirectResponse` is a subclass of `Response`.

FastAPI understands this automatically.

---

# 13. Invalid Return Type Annotations

Now consider an arbitrary object, such as a database object.

If you write a return annotation like:

```python
-> SomeDatabaseObject
```

FastAPI may try to create a Pydantic response model from that type.

If the type isn't a valid Pydantic field type, this can fail.

---

## Union types can also cause problems

For example:

```python
@app.get("/portal")
async def get_portal(teleport: bool = False) -> Response | dict:
    ...
```

This can fail.

Why?

Because the return type is:

```python
Response | dict
```

That means:

> The function can return either a `Response` or a `dict`.

The problem is that this isn't simply:

```python
Response
```

or a normal Pydantic-compatible model.

It's a union containing a `Response` and a `dict`.

FastAPI cannot automatically create the required response model from this annotation.

---

# 14. Disable Response Model

If you need a return type that FastAPI cannot use as a response model, but you still want the Python type annotation for your editor/type checker, use:

```python
response_model=None
```

Example:

```python
@app.get("/portal", response_model=None)
async def get_portal(teleport: bool = False) -> Response | dict:
    if teleport:
        return RedirectResponse(
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        )

    return {"message": "Here's your interdimensional portal."}
```

Now FastAPI won't try to generate a response model from:

```python
Response | dict
```

### What does this disable?

FastAPI skips the response-model processing for that endpoint, including the normal:

- response validation
- response documentation/model generation
- response filtering
- response-model serialization behavior

But your Python return annotation remains available to:

- your editor
- `mypy`
- other type-checking tools

### Simple rule

If FastAPI cannot/shouldn't create a response model from your return annotation:

```python
response_model=None
```

---

# 15. Response Model Encoding Parameters

Response models can contain **default values**.

Example:

```python
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float = 10.5
    tags: list[str] = []
```

There are three fields with defaults:

```python
description = None
tax = 10.5
tags = []
```

Suppose the database contains:

```python
{
    "name": "Foo",
    "price": 50.2
}
```

When Pydantic creates the model, it could fill in:

```text
description = None
tax = 10.5
tags = []
```

But maybe you don't want those default values in your API response.

This is especially useful when working with databases such as NoSQL databases where many fields may be optional.

---

# 16. `response_model_exclude_unset=True`

Use:

```python
response_model_exclude_unset=True
```

Example:

```python
@app.get(
    "/items/{item_id}",
    response_model=Item,
    response_model_exclude_unset=True
)
async def read_item(item_id: str):
    return items[item_id]
```

This tells FastAPI:

> Only include values that were actually provided/set. Don't include fields that only received their model defaults.

For:

```python
{
    "name": "Foo",
    "price": 50.2
}
```

the response becomes:

```json
{
  "name": "Foo",
  "price": 50.2
}
```

Instead of:

```json
{
  "name": "Foo",
  "description": null,
  "price": 50.2,
  "tax": 10.5,
  "tags": []
}
```

### Simple meaning

```python
response_model_exclude_unset=True
```

means:

> **Return only fields that were actually set.**

---

# 17. Other Exclude Options

FastAPI also provides:

```python
response_model_exclude_defaults=True
```

and:

```python
response_model_exclude_none=True
```

They have different meanings.

### `response_model_exclude_unset=True`

Exclude fields that weren't explicitly set.

### `response_model_exclude_defaults=True`

Exclude fields whose value is the model's default value.

### `response_model_exclude_none=True`

Exclude fields whose value is:

```python
None
```

These options are based on Pydantic's serialization behavior.

---

# 18. Values Provided for Default Fields

Suppose your model has:

```python
tax: float = 10.5
```

but your actual database data contains:

```json
{
  "name": "Bar",
  "description": "The bartenders",
  "price": 62,
  "tax": 20.2
}
```

Then:

```text
tax = 20.2
```

is different from the default:

```text
tax = 10.5
```

So it is included in the response.

In other words:

> A field having a default does NOT mean the field will always be removed.

If the actual data has a value, it can be returned.

---

# 19. What if the Actual Value Equals the Default?

This is an important detail.

Suppose:

```python
tax: float = 10.5
```

and your data explicitly contains:

```python
tax = 10.5
```

You might think:

> “Because 10.5 is the default, FastAPI will remove it.”

Not necessarily.

Pydantic knows the difference between:

### Not provided

```text
tax wasn't set
```

and:

### Explicitly provided

```text
tax was explicitly set to 10.5
```

So with `response_model_exclude_unset=True`, an explicitly provided value can still appear even if it happens to equal the default.

The same idea applies to:

```python
description = None
```

and:

```python
tags = []
```

If they were explicitly set, they can be included.

### Important distinction

**Default value** and **explicitly set value equal to the default** are not necessarily the same thing.

---

# 20. Defaults Can Be Any Value

A default doesn't have to be:

```python
None
```

It can be:

```python
10.5
```

or:

```python
[]
```

or other valid values.

For example:

```python
tax: float = 10.5
tags: list[str] = []
```

So don't think of "default" as meaning only `None`.

---

# 21. `response_model_include`

You can tell FastAPI to include only certain fields.

Example:

```python
@app.get(
    "/items/{item_id}/name",
    response_model=Item,
    response_model_include={"name", "description"}
)
async def read_item_name(item_id: str):
    return items[item_id]
```

The response will contain only:

```text
name
description
```

Everything else is omitted.

---

# 22. `response_model_exclude`

You can also tell FastAPI to exclude specific fields.

Example:

```python
@app.get(
    "/items/{item_id}/public",
    response_model=Item,
    response_model_exclude={"tax"}
)
async def read_item_public_data(item_id: str):
    return items[item_id]
```

This means:

> Return everything defined in `Item`, except `tax`.

So if the model contains:

```text
name
description
price
tax
```

the response contains:

```text
name
description
price
```

but not:

```text
tax
```

---

# 23. `set` Syntax

This:

```python
{"name", "description"}
```

creates a Python `set`.

It is equivalent to:

```python
set(["name", "description"])
```

So:

```python
response_model_include={"name", "description"}
```

means:

> Include these two fields.

---

# 24. Can You Use a List Instead of a Set?

Yes.

Although FastAPI expects a set conceptually, it will also convert a list or tuple to a set.

So this:

```python
response_model_include=["name", "description"]
```

also works.

Likewise:

```python
response_model_exclude=["tax"]
```

works.

However, using a set is the intended form:

```python
{"name", "description"}
```

---

# 25. Why `include` / `exclude` Are Not Usually Recommended

`response_model_include` and `response_model_exclude` are useful shortcuts.

But FastAPI recommends a better approach:

> **Create separate Pydantic models for different response shapes.**

For example, instead of:

```python
response_model=Item,
response_model_exclude={"tax"}
```

you could create:

```python
class PublicItem(BaseModel):
    name: str
    description: str | None = None
    price: float
```

and use:

```python
response_model=PublicItem
```

### Why is this better?

Because FastAPI's generated OpenAPI/JSON Schema still describes the **complete `Item` model** when you use:

```python
response_model_include
```

or:

```python
response_model_exclude
```

The documentation doesn't fully represent the smaller filtered response model.

So the API documentation may say the response contains `tax`, even though your endpoint removes it.

Separate models make the API contract much clearer.

---

# 26. `response_model_by_alias`

The same general issue applies to:

```python
response_model_by_alias
```

It can control how aliases are used in the response, but the recommendation remains:

> Prefer properly designed separate Pydantic models when you need different response shapes.

---

# 27. Final Recap

The most important things to remember:

### 1. Return type can define the response

```python
async def read_items() -> list[Item]:
```

FastAPI uses it for:

- validation
- documentation
- serialization
- filtering

---

### 2. `response_model` is the explicit FastAPI way

```python
@app.get("/items/", response_model=Item)
```

Use it when the actual Python return type and API response type are different.

---

### 3. `response_model` takes priority

If both exist:

```python
async def something() -> Something:
```

and:

```python
response_model=Item
```

FastAPI uses:

```python
Item
```

---

### 4. Response models are important for security

Don't expose sensitive fields accidentally.

For example:

```text
UserIn
├── username
├── password
└── email

UserOut
├── username
└── email
```

Use:

```python
response_model=UserOut
```

to make sure the password isn't returned.

---

### 5. Inheritance can give you both typing and filtering

```python
class BaseUser(BaseModel):
    username: str
    email: EmailStr


class UserIn(BaseUser):
    password: str
```

Then:

```python
async def create_user(user: UserIn) -> BaseUser:
    return user
```

You get:

- correct type-checking
- editor support
- FastAPI response filtering

---

### 6. `Response` is a special case

This works:

```python
async def endpoint() -> Response:
```

and this works:

```python
async def endpoint() -> RedirectResponse:
```

because `RedirectResponse` is a subclass of `Response`.

---

### 7. `response_model=None` disables response-model generation

Use:

```python
@app.get(..., response_model=None)
```

when you need a return annotation that FastAPI shouldn't treat as a Pydantic response model.

---

### 8. `response_model_exclude_unset=True`

Use this when you want:

> **Only fields that were actually set.**

```python
response_model_exclude_unset=True
```

---

### 9. Other useful filtering options

```python
response_model_exclude_defaults=True
```

→ exclude values equal to defaults.

```python
response_model_exclude_none=True
```

→ exclude `None` values.

---

### 10. Include/exclude specific fields

```python
response_model_include={"name", "description"}
```

→ include only these fields.

```python
response_model_exclude={"tax"}
```

→ exclude this field.

These are convenient shortcuts, but **separate Pydantic models are generally better**, especially because they give more accurate API documentation.

---

# The Big Picture

Think of FastAPI's response model like a **filter between your Python code and the API client**:

```text
Your Python code
       │
       │ returns data
       ▼
┌─────────────────────┐
│   Response Model    │
│                     │
│  Validate           │
│  Serialize          │
│  Filter             │
│  Document           │
└─────────────────────┘
       │
       │ safe, expected data
       ▼
    API Client
```

Your function may internally have **more data** than you want to expose.

The response model defines:

> **“What is allowed to leave my API?”**

That is why response models are not just about documentation—they are also an important **security and data-control mechanism**.

This covers the documentation section-by-section, including the less obvious details like inheritance, `Response` subclasses, `response_model=None`, `exclude_unset` vs defaults, explicitly-set default values, and why separate output models are preferred.
