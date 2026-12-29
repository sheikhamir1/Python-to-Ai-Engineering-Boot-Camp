# JSON Compatible Encoder And PUT vs PATCH In FastAPI

# 1. `jsonable_encoder()`

### The problem

A Pydantic model is a Python object:

```python
item = Item(
    name="Laptop",
    price=1000,
    created_at=datetime.now()
)
```

But a database or JSON system usually wants simple data such as:

```python
{
    "name": "Laptop",
    "price": 1000,
    "created_at": "2026-08-13T22:00:00"
}
```

Notice:

```text
Pydantic object ──────► Python dict
datetime object ──────► string
```

That's what `jsonable_encoder()` helps with.

```python
from fastapi.encoders import jsonable_encoder

data = jsonable_encoder(item)
```

### Important

It does **not** give you a JSON string.

It gives you a normal Python `dict`/`list` containing values that can be converted to JSON.

So:

```python
jsonable_encoder(item)
```

might produce:

```python
{
    "name": "Laptop",
    "price": 1000,
    "created_at": "2026-08-13T22:00:00"
}
```

---

# 2. Why would you need it?

Imagine your database is:

```python
fake_db = {}
```

and you receive:

```python
class Item(BaseModel):
    name: str
    price: float
    created_at: datetime
```

Your API receives an `Item` object.

But your database wants JSON-compatible data.

So:

```python
@app.put("/items/{item_id}")
def update_item(item_id: str, item: Item):

    data = jsonable_encoder(item)

    fake_db[item_id] = data
```

The important flow is:

```text
Request JSON
     ↓
Pydantic model
     ↓
jsonable_encoder()
     ↓
JSON-compatible dict
     ↓
Database
```

---

# 3. Now the second topic: Updating data

The next section teaches **PUT vs PATCH**.

Imagine your database contains:

```python
items = {
    "1": {
        "name": "Laptop",
        "price": 1000,
        "tax": 100,
        "description": "Gaming laptop"
    }
}
```

You want to update the laptop.

There are two common approaches.

---

# 4. `PUT` = replace the data

With `PUT`, you're basically saying:

> **"Here is the new version of this item. Replace the old one."**

For example:

```http
PUT /items/1
```

with:

```json
{
  "name": "MacBook",
  "price": 1500,
  "description": "Apple laptop",
  "tax": 150
}
```

The old object gets replaced with the new data.

Think:

```text
OLD ITEM
────────────
name
price
tax
description

       ↓ PUT

NEW ITEM
────────────
name
price
tax
description
```

---

# 5. Why can PUT cause a problem?

Suppose your model is:

```python
class Item(BaseModel):
    name: str | None = None
    price: float | None = None
    tax: float = 10.5
```

Your database currently has:

```python
{
    "name": "Laptop",
    "price": 1000,
    "tax": 20
}
```

Now you send:

```json
{
  "name": "MacBook",
  "price": 1500
}
```

You didn't send `tax`.

But your Pydantic model has:

```python
tax: float = 10.5
```

So Pydantic creates:

```python
{
    "name": "MacBook",
    "price": 1500,
    "tax": 10.5
}
```

Now the old:

```text
tax = 20
```

gets replaced by:

```text
tax = 10.5
```

That's why the documentation warns about replacing data with `PUT`.

---

# 6. `PATCH` = partially update

`PATCH` is useful when you only want to change **some fields**.

Suppose the database has:

```python
{
    "name": "Laptop",
    "price": 1000,
    "tax": 20,
    "description": "Gaming laptop"
}
```

You only want to change the price.

You send:

```http
PATCH /items/1
```

with:

```json
{
  "price": 1200
}
```

You want the result to be:

```python
{
    "name": "Laptop",
    "price": 1200,
    "tax": 20,
    "description": "Gaming laptop"
}
```

Only `price` changed.

---

# 7. The important part: `exclude_unset=True`

This is probably the **most important concept in this section**.

Suppose:

```python
class Item(BaseModel):
    name: str | None = None
    price: float | None = None
    tax: float = 10.5
```

Client sends:

```json
{
  "price": 1200
}
```

Pydantic internally has:

```python
Item(
    name=None,
    price=1200,
    tax=10.5
)
```

But we don't want to update all of those fields.

We only want to know:

> **"Which fields did the user actually send?"**

That's what:

```python
item.model_dump(exclude_unset=True)
```

does.

It gives:

```python
{
    "price": 1200
}
```

Instead of:

```python
{
    "name": None,
    "price": 1200,
    "tax": 10.5
}
```

So:

```text
Client sends
    ↓
{"price": 1200}
    ↓
Pydantic model
    ↓
model_dump(exclude_unset=True)
    ↓
{"price": 1200}
```

This is extremely useful for PATCH.

---

# 8. `model_copy(update=...)`

Now we have:

### Existing data:

```python
{
    "name": "Laptop",
    "price": 1000,
    "tax": 20
}
```

### User's update:

```python
{
    "price": 1200
}
```

We want to combine them.

That's what this does:

```python
updated_item = stored_item_model.model_copy(
    update=update_data
)
```

Conceptually:

```text
Existing:
name = Laptop
price = 1000
tax = 20

        +

Update:
price = 1200

        ↓

Result:
name = Laptop
price = 1200
tax = 20
```

Only the supplied field changes.

---

# 9. Complete PATCH flow

The documentation's code can be understood as these steps:

```python
@app.patch("/items/{item_id}")
async def update_item(item_id: str, item: Item):

    # 1. Get existing data
    stored_item_data = items[item_id]

    # 2. Convert database data into Pydantic model
    stored_item_model = Item(**stored_item_data)

    # 3. Get only fields the user actually sent
    update_data = item.model_dump(
        exclude_unset=True
    )

    # 4. Apply those changes to existing data
    updated_item = stored_item_model.model_copy(
        update=update_data
    )

    # 5. Convert it to JSON-compatible data
    items[item_id] = jsonable_encoder(updated_item)

    # 6. Return updated item
    return updated_item
```

The whole process is:

```text
             DATABASE
                 │
                 ▼
        Existing Item
                 │
                 ▼
          Pydantic Model
                 │
                 │
Client ──► PATCH request
                 │
                 ▼
     model_dump(exclude_unset=True)
                 │
                 ▼
       Only changed fields
                 │
                 ▼
   model_copy(update=update_data)
                 │
                 ▼
          Updated Item
                 │
                 ▼
       jsonable_encoder()
                 │
                 ▼
             DATABASE
```

---

# 10. The three functions you should remember

This page becomes much easier if you remember these three:

### `jsonable_encoder()`

**Purpose:** Convert Pydantic/Python objects into JSON-compatible data.

```python
jsonable_encoder(item)
```

Think:

> **"Make this safe to store as JSON."**

---

### `model_dump(exclude_unset=True)`

**Purpose:** Get only the fields the client actually provided.

```python
item.model_dump(exclude_unset=True)
```

Think:

> **"Tell me only what the user changed."**

---

### `model_copy(update=...)`

**Purpose:** Create a new model with the specified fields updated.

```python
stored_item.model_copy(update=update_data)
```

Think:

> **"Take the old item and apply these changes."**

---

# PUT vs PATCH — easiest way to remember

|                            | PUT                    | PATCH               |
| -------------------------- | ---------------------- | ------------------- |
| Meaning                    | Replace                | Partially update    |
| Send all fields?           | Usually yes            | No                  |
| Existing fields preserved? | Not necessarily        | Yes                 |
| Common use                 | Replace whole resource | Change a few fields |

### Example

Current:

```json
{
  "name": "Laptop",
  "price": 1000,
  "tax": 20
}
```

**PUT:**

```json
{
  "name": "MacBook",
  "price": 1500,
  "tax": 15
}
```

→ Replace the item.

**PATCH:**

```json
{
  "price": 1500
}
```

→ Change only the price.

---

## The big picture

This FastAPI documentation is essentially teaching:

> **How to safely convert Pydantic models into database-friendly data, and how to update existing records either completely with `PUT` or partially with `PATCH`.**

The most important concept to understand deeply is:

```python
item.model_dump(exclude_unset=True)
```

because that's what lets you distinguish between **"the user didn't send this field"** and **"the user sent this field with a value."**
