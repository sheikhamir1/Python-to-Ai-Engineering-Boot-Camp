# FastApi - Body Fields

## 1. The main idea

`Field()` is basically how you tell Pydantic:

> "This attribute has a type, but I also want extra rules or information about it."

Without `Field()`:

```python
class Item(BaseModel):
    name: str
    price: float
```

You are saying:

```text
name  → must be a string
price → must be a float
```

With `Field()`:

```python
class Item(BaseModel):
    name: str
    price: float = Field(gt=0)
```

you are saying:

```text
price
  ↓
must be a float
  ↓
AND
must be greater than 0
```

---

# 2. Let's look at your model

```python
class Item(BaseModel):
    name: str

    description: str | None = Field(
        default=None,
        title="The description of the item",
        max_length=300
    )

    price: float = Field(
        gt=0,
        description="The price must be greater than zero"
    )

    tax: float | None = None
```

Think of it as:

```text
Item
│
├── name
│    └── str
│
├── description
│    ├── str
│    ├── optional
│    ├── default = None
│    ├── title = "The description of the item"
│    └── max_length = 300
│
├── price
│    ├── float
│    ├── must be > 0
│    └── description = "The price must be greater than zero"
│
└── tax
     ├── float
     └── optional
```

So `Field()` is attached to an individual **model attribute**.

---

# 3. Understanding this syntax

This is probably the most important part:

```python
price: float = Field(gt=0)
```

Break it into pieces:

```text
price
  ↓
attribute name

:
  ↓
type annotation

float
  ↓
the expected type

=
  ↓
default/value configuration

Field(gt=0)
  ↓
additional validation + metadata
```

So:

```python
price: float = Field(gt=0)
```

means:

> `price` should be a float, and its value must be greater than 0.

---

# 4. What does `gt=0` mean?

`gt` means:

**greater than**

```python
price: float = Field(gt=0)
```

allows:

```json
{
  "price": 10
}
```

but rejects:

```json
{
  "price": 0
}
```

and:

```json
{
  "price": -5
}
```

Because:

```text
10 > 0  ✅

0 > 0   ❌

-5 > 0  ❌
```

There are other useful constraints too:

```python
Field(gt=0)       # greater than
Field(ge=0)       # greater than or equal to
Field(lt=100)     # less than
Field(le=100)     # less than or equal to
Field(min_length=3)
Field(max_length=300)
```

For example:

```python
age: int = Field(ge=18)
```

means:

```text
age must be >= 18
```

---

# 5. `Field()` can contain metadata too

Look at this:

```python
description: str | None = Field(
    default=None,
    title="The description of the item",
    max_length=300
)
```

There are **two different kinds of things** happening here.

### Validation

```python
max_length=300
```

This is a rule:

```text
description
    ↓
must not be longer than 300 characters
```

### Metadata

```python
title="The description of the item"
```

This isn't really changing your Python object's behavior.

It's information that FastAPI/Pydantic can put into the generated **JSON Schema/OpenAPI documentation**.

So you can think:

```text
Field
│
├── validation
│     └── max_length=300
│
└── metadata
      └── title="The description of the item"
```

---

# 6. `Field` vs `Query` vs `Path` vs `Body`

This is an important FastAPI concept.

You might already have seen:

```python
async def get_items(
    limit: int = Query(10, gt=0)
):
```

Here:

```text
Query()
  ↓
validates a function parameter
```

With a Pydantic model:

```python
class Item(BaseModel):
    price: float = Field(gt=0)
```

Here:

```text
Field()
  ↓
validates a model attribute
```

So conceptually:

```text
FastAPI function
│
├── Query()
├── Path()
└── Body()
       ↓
    parameters
```

while:

```text
Pydantic model
│
└── Field()
       ↓
    attributes
```

That's why the docs say `Field` works similarly to `Query`, `Path`, and `Body`.

---

# 7. Now the `Body(embed=True)` part

Your endpoint has:

```python
@app.put("/items/{item_id}")
async def update_item(
    item_id: int,
    item: Annotated[Item, Body(embed=True)]
):
    ...
```

This has **nothing to do with `Field()` itself**.

It's controlling how the request body is structured.

Without embedding, the body can look like:

```json
{
  "name": "Foo",
  "description": "The pretender",
  "price": 42,
  "tax": 3.2
}
```

With:

```python
Body(embed=True)
```

FastAPI expects the model to be wrapped under the parameter name:

```json
{
  "item": {
    "name": "Foo",
    "description": "The pretender",
    "price": 42,
    "tax": 3.2
  }
}
```

Visualize it:

```text
HTTP Request Body
│
└── item
     │
     └── Item
          │
          ├── name
          ├── description
          ├── price
          └── tax
```

So:

```python
Body(embed=True)
```

controls the **outer structure**.

While:

```python
Field(...)
```

controls the **fields inside the Pydantic model**.

---

# 8. Why `Annotated`?

You have:

```python
item: Annotated[Item, Body(embed=True)]
```

Read this as:

```text
item
│
├── type = Item
│
└── additional FastAPI information
       └── Body(embed=True)
```

`Annotated` lets you keep the type and additional information together.

Compare:

```python
item: Annotated[Item, Body(embed=True)]
```

with the older style:

```python
item: Item = Body(embed=True)
```

The first one separates the concepts more clearly:

```text
Item
 ↓
TYPE

Body(embed=True)
 ↓
FastAPI metadata/configuration
```

That's why FastAPI recommends the `Annotated` version when possible.

---

# 9. The entire example visually

Put everything together:

```text
HTTP Request
│
└── Body
     │
     └── item
          │
          │  Body(embed=True)
          │
          ▼
       Item (Pydantic)
          │
          ├── name: str
          │
          ├── description: str | None
          │      │
          │      ├── default = None
          │      ├── title = "The description of the item"
          │      └── max_length = 300
          │
          ├── price: float
          │      │
          │      ├── gt = 0
          │      └── description = "The price must be greater than zero"
          │
          └── tax: float | None
```

That's the whole concept.

---

# 10. What happens when the request arrives?

Suppose the client sends:

```json
{
  "item": {
    "name": "Laptop",
    "description": "Gaming laptop",
    "price": 1200,
    "tax": 100
  }
}
```

FastAPI/Pydantic processes it roughly like:

```text
JSON
 ↓
FastAPI
 ↓
find "item"
 ↓
create Item model
 ↓
validate name
 ↓
validate description
 ↓
validate price
      ↓
   float?
      ↓
   > 0?
 ↓
validate tax
 ↓
Item object
 ↓
endpoint function
```

If the client sends:

```json
{
  "item": {
    "name": "Laptop",
    "price": -500
  }
}
```

then:

```text
price = -500
     ↓
float?       ✅
     ↓
gt=0?        ❌
     ↓
validation error
```

Your endpoint doesn't receive the invalid model.

---

# 11. And the documentation gets the rules too

This is another important benefit.

When you write:

```python
price: float = Field(
    gt=0,
    description="The price must be greater than zero"
)
```

you're not only telling Pydantic:

> Validate `price`.

You're also giving FastAPI information it can use when generating its OpenAPI/JSON Schema documentation.

Conceptually, the documentation can understand:

```text
price
├── type: number
├── minimum: 0
├── exclusive: true
└── description:
      "The price must be greater than zero"
```

So one declaration serves multiple purposes:

```text
                 Field()
                    │
          ┌─────────┴─────────┐
          ↓                   ↓
     Validation           Documentation
          │                   │
       gt=0              description
     max_length           title
     min_length           etc.
```

---

## 12. The simplest mental model

If you're learning FastAPI, remember this:

```text
Pydantic BaseModel
       │
       ├── type information
       │       ↓
       │    price: float
       │
       └── extra rules
               ↓
            Field(gt=0)
```

And at the FastAPI level:

```text
Endpoint parameter
       │
       ├── where does it come from?
       │       ↓
       │    Body()
       │    Query()
       │    Path()
       │
       └── how should it be validated?
               ↓
            constraints
```

**In one sentence:** `Field()` lets you add **validation rules and documentation metadata to individual attributes inside a Pydantic model**, while `Body()`, `Query()`, and `Path()` describe parameters at the FastAPI endpoint level.
