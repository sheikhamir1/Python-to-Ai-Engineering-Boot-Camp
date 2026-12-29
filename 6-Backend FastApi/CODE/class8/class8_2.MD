# FastApi - Body Nested Models

# 1. Start with a simple field

You already know this:

```python
class Item(BaseModel):
    name: str
    price: float
```

Think:

```text
Item
│
├── name  → str
│
└── price → float
```

A JSON request could be:

```json
{
  "name": "Laptop",
  "price": 1200
}
```

So the Pydantic model describes the **shape** of the JSON.

---

# 2. A `list` field

Now suppose an item has tags.

You could write:

```python
class Item(BaseModel):
    name: str
    price: float
    tags: list = []
```

This says:

```text
Item
│
├── name
├── price
└── tags
      ↓
    list
```

The important problem is:

```python
tags: list
```

You have said:

> `tags` must be a list.

But you haven't said **what goes inside the list**.

For example, all of these are technically lists:

```json
["rock", "metal", "jazz"]
```

```json
[1, 2, 3]
```

```json
[true, false]
```

```json
[{ "name": "rock" }]
```

Python doesn't know what you intended.

---

# 3. `list[str]` tells Python what's inside

So you can write:

```python
tags: list[str] = []
```

Now you're saying:

```text
tags
 ↓
list
 ↓
strings
```

Or visually:

```text
tags
│
└── list
     │
     ├── str
     ├── str
     └── str
```

Therefore:

```json
{
  "tags": ["rock", "metal", "jazz"]
}
```

makes sense.

But:

```json
{
  "tags": [10, 20, 30]
}
```

doesn't match the intended type.

---

# 4. The general pattern

This is a very important Python concept:

```python
list[str]
```

means:

> list containing strings

Similarly:

```python
list[int]
```

means:

> list containing integers

```python
list[float]
```

means:

> list containing floats

```python
list[bool]
```

means:

> list containing booleans

You can visualize it as:

```text
list[T]
   │
   └── T = type of each element
```

Examples:

```text
list[str]
   ↓
["hello", "world"]

list[int]
   ↓
[10, 20, 30]

list[float]
   ↓
[10.5, 20.2]

list[bool]
   ↓
[true, false]
```

---

# 5. What about `set[str]`?

A `list` can contain duplicates:

```python
tags = ["python", "fastapi", "python"]
```

But maybe you don't want duplicate tags.

Python has another collection type:

```python
set
```

So:

```python
tags: set[str] = set()
```

means:

```text
tags
 ↓
set
 ↓
strings
```

For example:

```python
tags = {"python", "fastapi", "python"}
```

becomes conceptually:

```text
{
    "python",
    "fastapi"
}
```

The duplicate `"python"` is removed.

So:

```python
tags: list[str]
```

means:

```text
ordered collection
duplicates allowed
```

while:

```python
tags: set[str]
```

means:

```text
unique collection
duplicates removed
```

---

# 6. Now the REALLY important part: nested models

Here's where this chapter gets interesting.

You can make one Pydantic model the **type of another Pydantic model's field**.

For example:

```python
class Image(BaseModel):
    url: str
    name: str
```

We now have:

```text
Image
│
├── url  → str
└── name → str
```

Then:

```python
class Item(BaseModel):
    name: str
    price: float
    image: Image | None = None
```

Now `image` isn't a `str`.

It isn't an `int`.

It's an **entire `Image` model**.

Visualize it:

```text
Item
│
├── name
├── price
│
└── image
     ↓
    Image
     │
     ├── url
     └── name
```

This is called a **nested model**.

---

# 7. What JSON does that create?

Your model:

```python
class Image(BaseModel):
    url: str
    name: str


class Item(BaseModel):
    name: str
    price: float
    image: Image | None = None
```

expects something like:

```json
{
  "name": "Foo",
  "price": 42.0,

  "image": {
    "url": "http://example.com/baz.jpg",
    "name": "The Foo live"
  }
}
```

Look carefully.

`image` is itself an object:

```text
Item
│
├── name
├── price
│
└── image
     │
     ├── url
     └── name
```

That is exactly what the JSON represents:

```json
{
  "image": {
    "url": "...",
    "name": "..."
  }
}
```

---

# 8. Why `Image | None`?

This:

```python
image: Image | None = None
```

means:

> `image` can either contain an `Image` object or be `None`.

So both are acceptable conceptually:

```json
{
  "image": {
    "url": "http://example.com/a.jpg",
    "name": "Photo"
  }
}
```

and:

```json
{
  "image": null
}
```

And because the default is:

```python
= None
```

the field can also be omitted.

---

# 9. Now put multiple Images inside an Item

Instead of:

```python
image: Image
```

you can write:

```python
images: list[Image]
```

This is a very powerful pattern.

It means:

```text
images
  ↓
list
  ↓
Image objects
```

Visualized:

```text
Item
│
├── name
├── price
│
└── images
     │
     ├── Image
     │    ├── url
     │    └── name
     │
     ├── Image
     │    ├── url
     │    └── name
     │
     └── Image
          ├── url
          └── name
```

And the JSON becomes:

```json
{
  "name": "Laptop",
  "price": 1200,

  "images": [
    {
      "url": "http://example.com/front.jpg",
      "name": "Front"
    },
    {
      "url": "http://example.com/back.jpg",
      "name": "Back"
    }
  ]
}
```

This is:

```text
list[Image]
```

not:

```text
list[str]
```

---

# 10. `HttpUrl` makes the nested model even smarter

Instead of:

```python
class Image(BaseModel):
    url: str
    name: str
```

you can use:

```python
from pydantic import HttpUrl

class Image(BaseModel):
    url: HttpUrl
    name: str
```

Now:

```text
Image
│
├── url
│    ↓
│   HttpUrl
│
└── name
     ↓
    str
```

This means Pydantic doesn't merely check:

> "Is `url` a string?"

It also validates that it is a valid HTTP/HTTPS URL according to Pydantic's URL type.

So:

```json
{
  "url": "http://example.com/image.jpg",
  "name": "Photo"
}
```

is appropriate.

---

# 11. Now combine everything

Here's the full example:

```python
class Image(BaseModel):
    url: HttpUrl
    name: str


class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None
    tags: set[str] = set()
    images: list[Image] | None = None
```

Visualize the entire model:

```text
Item
│
├── name
│    └── str
│
├── description
│    └── str | None
│
├── price
│    └── float
│
├── tax
│    └── float | None
│
├── tags
│    └── set[str]
│
└── images
     │
     └── list[Image]
              │
              ├── Image
              │    ├── url → HttpUrl
              │    └── name → str
              │
              ├── Image
              │    ├── url → HttpUrl
              │    └── name → str
              │
              └── Image
                   ├── url → HttpUrl
                   └── name → str
```

That's already a pretty deeply structured request.

---

# 12. Then `Offer` goes one level deeper

Now we create:

```python
class Offer(BaseModel):
    name: str
    description: str | None = None
    price: float
    items: list[Item]
```

Now:

```text
Offer
│
├── name
├── description
├── price
│
└── items
     │
     ├── Item
     │    ├── name
     │    ├── price
     │    ├── tags
     │    └── images
     │         ├── Image
     │         └── Image
     │
     └── Item
          ├── name
          ├── price
          ├── tags
          └── images
               ├── Image
               └── Image
```

This gives you JSON like:

```json
{
  "name": "Big Offer",
  "description": "Gaming bundle",
  "price": 1500,

  "items": [
    {
      "name": "Laptop",
      "price": 1200,

      "tags": ["gaming", "computer"],

      "images": [
        {
          "url": "http://example.com/laptop.jpg",
          "name": "Laptop"
        }
      ]
    },

    {
      "name": "Mouse",
      "price": 300,

      "tags": ["gaming", "mouse"],

      "images": [
        {
          "url": "http://example.com/mouse.jpg",
          "name": "Mouse"
        }
      ]
    }
  ]
}
```

The nesting is:

```text
Offer
  ↓
list[Item]
  ↓
Item
  ↓
list[Image]
  ↓
Image
```

That's the central idea of the whole section.

---

# 13. You can keep going

There's no special "three levels maximum."

You could do:

```python
class Company(BaseModel):
    customers: list[Customer]


class Customer(BaseModel):
    orders: list[Order]


class Order(BaseModel):
    products: list[Product]


class Product(BaseModel):
    images: list[Image]
```

Now:

```text
Company
   ↓
customers
   ↓
Customer
   ↓
orders
   ↓
Order
   ↓
products
   ↓
Product
   ↓
images
   ↓
Image
   ↓
url
```

This is what FastAPI means by:

> **arbitrarily deeply nested models**

You can keep nesting models as your data structure requires.

---

# 14. Pure list body

Here's another concept from the chapter:

```python
@app.post("/images/multiple/")
async def create_multiple_images(images: list[Image]):
    return images
```

Notice something unusual.

There isn't an `Item` or `Offer` model around the list.

The **entire request body is a list**.

So instead of:

```json
{
  "images": [
    {
      "url": "http://example.com/a.jpg",
      "name": "A"
    }
  ]
}
```

the request body itself is:

```json
[
  {
    "url": "http://example.com/a.jpg",
    "name": "A"
  },
  {
    "url": "http://example.com/b.jpg",
    "name": "B"
  }
]
```

The structure is simply:

```text
HTTP Body
   ↓
list[Image]
   ↓
├── Image
├── Image
└── Image
```

So remember:

```python
images: list[Image]
```

can be the **entire body**.

---

# 15. `dict` is different from a Pydantic model

The final concept is important.

Suppose you write:

```python
async def create_index_weights(
    weights: dict[int, float]
):
    return weights
```

This means:

```text
weights
   ↓
dict
 ┌───────┴───────┐
 ↓               ↓
keys            values
 ↓               ↓
int             float
```

So conceptually:

```python
dict[int, float]
```

means:

> A dictionary whose keys are integers and whose values are floats.

---

# 16. Why use `dict` instead of a Pydantic model?

Consider a Pydantic model:

```python
class User(BaseModel):
    name: str
    age: int
```

You know the fields beforehand:

```text
User
├── name
└── age
```

But what if you **don't know the keys ahead of time**?

For example:

```json
{
  "101": 95.5,
  "102": 87.2,
  "103": 91.0
}
```

You don't want to create:

```python
class Something(BaseModel):
    ...
```

for every possible key.

Instead:

```python
dict[int, float]
```

says:

> I don't care what the keys are, as long as they're integers, and the values are floats.

---

# 17. One weird JSON detail: dictionary keys

JSON has a restriction that Python doesn't have:

```text
JSON object keys → strings
```

So the client sends:

```json
{
  "101": 95.5,
  "102": 87.2
}
```

The keys arrive as strings:

```text
"101"
"102"
```

But your annotation says:

```python
dict[int, float]
```

Pydantic can convert them:

```text
JSON
│
├── "101": 95.5
└── "102": 87.2
       ↓
Pydantic
       ↓
Python
│
├── 101: 95.5
└── 102: 87.2
```

So inside your Python function, you can get integer keys.

---

# 18. The whole chapter in one picture

This is probably the best mental model to remember:

```text
Python Type
│
├── str
│    └── "hello"
│
├── int
│    └── 42
│
├── float
│    └── 42.5
│
├── list[str]
│    └── ["a", "b", "c"]
│
├── set[str]
│    └── {"a", "b", "c"}
│
├── dict[int, float]
│    └── {101: 95.5, 102: 87.2}
│
└── Pydantic Model
     │
     └── Item
          │
          ├── name: str
          ├── price: float
          ├── tags: set[str]
          │
          └── images: list[Image]
                       │
                       └── Image
                            ├── url: HttpUrl
                            └── name: str
```

And you can combine these types:

```text
list
 ↓
Pydantic model
 ↓
list
 ↓
Pydantic model
 ↓
nested model
 ↓
etc.
```

---

## 19. The 5 patterns I would memorize

If you're learning FastAPI, these five patterns are the most important from this chapter:

```python
# 1. List of strings
tags: list[str]

# 2. Set of unique strings
tags: set[str]

# 3. One nested model
image: Image

# 4. List of nested models
images: list[Image]

# 5. Dictionary with typed keys and values
weights: dict[int, float]
```

And the big idea behind all five is:

> **The type annotation describes the shape of the data.**

For example:

```python
images: list[Image]
```

isn't just saying "images is a list."

It's saying:

```text
images
  ↓
must be a list
  ↓
whose elements must be Image-shaped objects
  ↓
and each Image has
    ├── url
    └── name
```

That's why FastAPI + Pydantic can automatically give you **parsing, validation, editor support, serialization, and API documentation** from these type declarations.
