# FastAPI - Request Body

## 1. What is a Request Body?

**Section starts: Request Body**
**Section ends: before “Import Pydantic's BaseModel”**

When a client sends data to your API, that data can be sent inside the **request body**.

For example, a client might send:

```json
{
  "name": "Foo",
  "price": 45.2
}
```

That JSON is the **request body**.

### Request body vs response body

There are two directions:

```text
Client  ──────── Request Body ────────>  API
Client  <────── Response Body ─────────  API
```

- **Request body** → data sent **to** your API.
- **Response body** → data sent **from** your API.

Your API will usually send a response body, but a client **doesn't always need to send a request body**.

For example, a client might simply request:

```text
GET /items/123
```

and only use path/query parameters without sending any body.

---

## 2. Which HTTP Methods Usually Use a Request Body?

**Section starts: HTTP methods for request bodies**
**Section ends: before “Import Pydantic's BaseModel”**

When sending data to an API, you normally use:

```text
POST
PUT
PATCH
DELETE
```

### Most common

`POST` is the most common method for sending a request body.

---

### What about GET?

Sending a body with a `GET` request has **undefined behavior according to the specifications**.

FastAPI technically supports it for very complex/extreme use cases, but it is discouraged.

Why?

- Swagger UI won't show the body documentation for a `GET`.
- Some proxies/middleware may not support GET request bodies correctly.

### Remember

> **Use POST, PUT, PATCH, or DELETE for request bodies. Avoid GET request bodies.**

---

# 3. Import Pydantic's `BaseModel`

**Section starts: Import Pydantic's BaseModel**
**Section ends: before “Create your data model”**

FastAPI uses **Pydantic models** to define request bodies.

First import:

```python
from pydantic import BaseModel
```

Then you can create a model:

```python
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None
```

This model describes what data the API expects.

---

# 4. Create Your Data Model

**Section starts: Create your data model**
**Section ends: before “Declare it as a parameter”**

A Pydantic model is simply a Python class that inherits from:

```python
BaseModel
```

Example:

```python
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None
```

Each attribute describes a piece of data.

```text
name
description
price
tax
```

And their types are:

```text
name        → str
description → str | None
price       → float
tax         → float | None
```

---

## 4.1 Required vs Optional Fields

The same rule you saw with query parameters applies here.

### Required field

```python
name: str
```

No default value → **required**.

### Optional field with default

```python
description: str | None = None
```

Has a default value → **not required**.

### Another required field

```python
price: float
```

No default → **required**.

### Optional tax

```python
tax: float | None = None
```

Not required.

So this model means:

```text
Field          Required?
-------------------------
name           Yes
description    No
price          Yes
tax            No
```

---

# 5. What Does the Request Body Look Like?

**Section starts: Request body structure**
**Section ends: before “Declare it as a parameter”**

The Pydantic model above represents a JSON object like:

```json
{
  "name": "Foo",
  "description": "An optional description",
  "price": 45.2,
  "tax": 3.5
}
```

But because `description` and `tax` are optional, this is also valid:

```json
{
  "name": "Foo",
  "price": 45.2
}
```

### Why is the second one valid?

Because:

```python
description: str | None = None
tax: float | None = None
```

both have a default value of `None`.

If they aren't provided, their value becomes:

```python
None
```

---

# 6. Declare the Model as a Parameter

**Section starts: Declare it as a parameter**
**Section ends: before “Results”**

Now you need to tell FastAPI that the request body should use the `Item` model.

Do this:

```python
@app.post("/items/")
async def create_item(item: Item):
    return item
```

The important part is:

```python
item: Item
```

This tells FastAPI:

> `item` is a request body containing data that should follow the `Item` model.

---

### The basic pattern

```text
Client
   │
   │ JSON body
   ↓
FastAPI
   │
   │ validate using Item
   ↓
item: Item
```

---

# 7. What FastAPI Does Automatically

**Section starts: Results**
**Section ends: before “Automatic docs”**

Once you write:

```python
item: Item
```

FastAPI does a lot automatically.

### 1. Reads the request body as JSON

For example:

```json
{
  "name": "Foo",
  "price": 45.2
}
```

FastAPI reads this JSON.

---

### 2. Converts the data types

If necessary, FastAPI converts the incoming values to the types defined by your Pydantic model.

For example:

```python
price: float
```

tells FastAPI that `price` should be a float.

---

### 3. Validates the data

FastAPI checks whether the request body follows the model.

For example:

```python
class Item(BaseModel):
    name: str
    price: float
```

The request needs valid values for:

```text
name
price
```

If something is invalid, FastAPI returns a clear validation error.

It also tells you **where the problem occurred and what was wrong**.

---

### 4. Gives you the data as `item`

Inside your function:

```python
async def create_item(item: Item):
```

you receive:

```python
item
```

as an actual Pydantic `Item` object.

You don't have to manually parse the JSON yourself.

---

### 5. Gives you editor support

Because:

```python
item: Item
```

is properly typed, your editor knows that `item` has:

```text
name
description
price
tax
```

and knows their types.

So you get:

- Autocomplete
- Type hints
- Error checking
- Better development experience

---

### 6. Generates JSON Schema

FastAPI/Pydantic generates a **JSON Schema** describing your model.

That schema can also be used elsewhere in your project when appropriate.

---

### 7. Adds the schema to OpenAPI

The generated JSON Schema becomes part of FastAPI's **OpenAPI schema**.

That schema is then used to generate the automatic API documentation.

So the chain is:

```text
Pydantic Model
      ↓
JSON Schema
      ↓
OpenAPI Schema
      ↓
Automatic API Documentation
```

---

# 8. Automatic Documentation

**Section starts: Automatic docs**
**Section ends: before “Editor support”**

FastAPI automatically includes your Pydantic model in the generated API documentation.

For example:

```python
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None
```

FastAPI knows:

```text
name        → string
description → optional string
price       → number
tax         → optional number
```

The interactive API docs can then show exactly what the request body should look like.

This happens automatically because FastAPI gets the information from your Pydantic model.

---

# 9. Editor Support

**Section starts: Editor support**
**Section ends: before “Use the model”**

One major advantage of using a Pydantic model instead of a plain `dict` is **editor support**.

For example:

```python
async def create_item(item: Item):
```

Your editor knows what `item` contains.

So when you type:

```python
item.
```

your editor can suggest:

```text
name
description
price
tax
```

It also knows their types.

---

## 9.1 Type Checking

Your editor can also detect incorrect operations.

For example, if:

```python
price: float
```

your editor understands that `price` is a number.

So it can warn you if you're doing something that doesn't make sense for that type.

### Why does this work?

Because FastAPI is designed around Python's type declarations and Pydantic.

The FastAPI design was specifically tested with Python editors to make this type-based development experience work well.

The documentation mentions editors such as:

- Visual Studio Code
- PyCharm
- Other Python editors

---

## 9.2 Pydantic Plugin for PyCharm

If you're using PyCharm, there is also a **Pydantic PyCharm Plugin**.

It improves support for Pydantic models, including:

- Autocomplete
- Type checking
- Refactoring
- Searching
- Inspections

---

# 10. Using the Model Inside the Function

**Section starts: Use the model**
**Section ends: before “Request body + path parameters”**

Once FastAPI gives you the Pydantic model, you can access its attributes directly.

For example:

```python
async def create_item(item: Item):
```

You can do:

```python
item.name
item.price
item.tax
```

You don't need to access them like a dictionary:

```python
item["name"]   # ❌
```

Instead:

```python
item.name      # ✅
```

---

## 10.1 Converting the Model to a Dictionary

You can use:

```python
item.model_dump()
```

to convert the Pydantic model into a Python dictionary.

Example:

```python
item_dict = item.model_dump()
```

Then you can work with that dictionary.

---

## 10.2 Example: Calculating Price With Tax

Suppose:

```python
item.price = 100
item.tax = 10
```

You can do:

```python
if item.tax is not None:
    price_with_tax = item.price + item.tax
```

Then add it to the dictionary:

```python
item_dict.update({
    "price_with_tax": price_with_tax
})
```

So the model gives you structured data, and you can use its attributes directly in your business logic.

---

# 11. Request Body + Path Parameters

**Section starts: Request body + path parameters**
**Section ends: before “Request body + path + query parameters”**

You can use **path parameters and a request body together**.

Example:

```python
@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    return {"item_id": item_id, **item.model_dump()}
```

There are two different sources of data here.

### `item_id`

The URL is:

```text
/items/{item_id}
```

Therefore:

```python
item_id: int
```

comes from the **path**.

Example request:

```text
PUT /items/123
```

gives:

```python
item_id = 123
```

---

### `item`

```python
item: Item
```

is a Pydantic model.

Therefore FastAPI gets it from the **request body**.

Example body:

```json
{
  "name": "Foo",
  "price": 45.2
}
```

So:

```text
PUT /items/123

        │
        ├── 123 → Path parameter
        │
        └── JSON body → Request body
```

FastAPI automatically knows which data comes from where.

---

# 12. Request Body + Path + Query Parameters

**Section starts: Request body + path + query parameters**
**Section ends: before “Without Pydantic”**

You can have **all three types of parameters at the same time**:

1. Path parameters
2. Query parameters
3. Request body

Example:

```python
@app.put("/items/{item_id}")
async def update_item(
    item_id: int,
    item: Item,
    q: str | None = None
):
    ...
```

Now look at each parameter.

---

## 12.1 `item_id` → Path Parameter

Because it appears in:

```text
/items/{item_id}
```

FastAPI gets it from the URL.

```text
/items/123
       ↑
   item_id
```

---

## 12.2 `q` → Query Parameter

`q` does not appear in the path.

It is a singular/simple type:

```python
q: str | None = None
```

Therefore FastAPI treats it as a query parameter.

Example:

```text
/items/123?q=phone
```

gives:

```python
q = "phone"
```

---

## 12.3 `item` → Request Body

`item` is declared as:

```python
item: Item
```

and `Item` is a Pydantic model.

Therefore FastAPI treats it as the **request body**.

Example:

```json
{
  "name": "Phone",
  "price": 500
}
```

---

# 13. FastAPI's Rules for Identifying Parameters

**Section starts: How FastAPI decides where data comes from**
**Section ends: before “Without Pydantic”**

This is one of the **most important parts** to remember.

FastAPI determines the source of each parameter using these rules.

### Rule 1 — Parameter is in the path

If the parameter appears in the path:

```text
/items/{item_id}
```

then:

```python
item_id: int
```

is a **path parameter**.

---

### Rule 2 — Singular/simple type

If the parameter is a simple/singular type such as:

```python
int
float
str
bool
```

and it isn't in the path, FastAPI treats it as a **query parameter**.

Example:

```python
q: str | None = None
```

→ Query parameter.

---

### Rule 3 — Pydantic model

If the parameter is a Pydantic model:

```python
item: Item
```

FastAPI treats it as a **request body**.

---

### The rule in one diagram

```text
Function parameter
       │
       ▼
Is it in the URL path?
       │
    ┌──┴──┐
   YES    NO
    │      │
    ▼      ▼
  PATH   Is it a Pydantic model?
             │
          ┌──┴──┐
         YES    NO
          │      │
          ▼      ▼
        BODY   QUERY
```

This is the key concept.

---

# 14. Important Detail About `None`

**Section starts: Why `= None` matters**
**Section ends: before “Without Pydantic”**

Consider:

```python
q: str | None = None
```

Why does FastAPI know that `q` is optional?

**Because of:**

```python
= None
```

Not because of:

```python
str | None
```

The default value is what tells FastAPI:

> This parameter is not required.

The type annotation:

```python
str | None
```

is still useful because it tells your **editor/type checker** that `q` can contain either:

```text
str
```

or:

```text
None
```

### Important distinction

```python
q: str | None = None
```

has two separate pieces of information:

```text
str | None
    ↓
Type information for Python/editor

= None
    ↓
Default value → makes it optional
```

---

# 15. Without Pydantic

**Section starts: Without Pydantic**
**Section ends: END**

You don't absolutely have to use a Pydantic model for every request body.

FastAPI also provides **`Body` parameters** for cases where you don't want to use Pydantic models.

This is useful for more specialized body structures, including cases involving singular values in the request body.

The documentation points to the separate **Body — Multiple Parameters** section for this topic.

---

# 🧠 Request Body — Whole Chapter in One Picture

```text
                    HTTP REQUEST
                         │
          ┌──────────────┼──────────────┐
          │              │              │
          ▼              ▼              ▼
        PATH           QUERY          BODY
          │              │              │
   /items/123       ?q=phone       JSON data
          │              │              │
     item_id=123       q=phone      item: Item
```

For example:

```text
PUT /items/123?q=phone
```

with:

```json
{
  "name": "iPhone",
  "price": 800,
  "tax": 50
}
```

FastAPI sees:

```text
item_id → Path parameter → 123

q → Query parameter → "phone"

item → Request body → Item model
```

---

# ⭐ What You Should Remember

1. **Request body = data sent from the client to your API.**

2. **Response body = data sent from your API back to the client.**

3. Request bodies are commonly used with:
   - `POST`
   - `PUT`
   - `PATCH`
   - `DELETE`

4. Avoid request bodies with `GET`; FastAPI supports them only for unusual/extreme cases.

5. Use **Pydantic's `BaseModel`** to define the structure of your request body.

6. Example:

```python
class Item(BaseModel):
    name: str
    price: float
```

7. A model field with **no default** is required:

```python
name: str
```

8. A field with a default is not required:

```python
description: str | None = None
```

9. Declare the model in your endpoint:

```python
async def create_item(item: Item):
```

10. FastAPI automatically:
    - Reads JSON
    - Converts types
    - Validates data
    - Gives you the Pydantic object
    - Provides editor support
    - Generates JSON Schema
    - Adds it to OpenAPI
    - Generates automatic API documentation

11. Access model data using attributes:

```python
item.name
item.price
```

12. Convert the model into a dictionary with:

```python
item.model_dump()
```

13. You can combine **path + query + body** parameters in one endpoint.

14. FastAPI determines where parameters come from automatically:

```text
In path       → Path parameter
Simple type   → Query parameter
Pydantic model → Request body
```

15. `= None` is what makes a parameter optional from FastAPI's perspective.

---

# 🔥 Path vs Query vs Body — Don't Confuse These

This is the most useful mental model from the last three FastAPI chapters:

### Path parameter

Used to identify **which resource** you're working with.

```text
/items/123
       ↑
     ID
```

```python
item_id: int
```

---

### Query parameter

Used for **extra options, filtering, searching, pagination, etc.**

```text
/items/123?short=true&limit=10
```

```python
short: bool = False
limit: int = 10
```

---

### Request body

Used when you need to **send structured data** to the API.

```json
{
  "name": "Phone",
  "price": 500
}
```

```python
item: Item
```

### The complete picture

```text
PUT /items/123?notify=true
     │       │
     │       └──────── Query parameter
     │
     └──────────────── Path parameter

Request Body:
{
    "name": "Phone",
    "price": 500
}
        ↑
     Pydantic model
```

**In one sentence:**

> **Path tells FastAPI what resource, query tells it how/which options, and the request body tells it what data you're sending.**
