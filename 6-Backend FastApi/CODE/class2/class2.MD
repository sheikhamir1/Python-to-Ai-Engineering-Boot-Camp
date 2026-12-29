# FastAPI — Path Parameters

## 1. What are Path Parameters?

**Section starts: Path Parameters**
**Section ends: before “Path parameters with types”**

A **path parameter** is a variable inside the URL.

For example:

```python
@app.get("/items/{item_id}")
async def read_item(item_id):
    return {"item_id": item_id}
```

Here:

```text
/items/{item_id}
```

`item_id` is the **path parameter**.

If you visit:

```text
/items/foo
```

FastAPI passes `"foo"` to:

```python
item_id
```

So the response is:

```json
{
  "item_id": "foo"
}
```

### Simple idea

```text
URL:       /items/123
                  ↑
             item_id
```

The value from the URL is automatically given to your Python function.

---

# 2. Path Parameters with Types

**Section starts: Path parameters with types**
**Section ends: before “Data conversion”**

You can tell FastAPI what **type** the path parameter should have.

```python
@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return {"item_id": item_id}
```

Here:

```python
item_id: int
```

means:

> `item_id` must be an integer.

This uses normal Python type annotations.

### Why is this useful?

You get:

- Editor/autocomplete support
- Error checking
- Better code completion
- Automatic FastAPI validation

So instead of simply:

```python
item_id
```

you write:

```python
item_id: int
```

---

# 3. Data Conversion

**Section starts: Data conversion**
**Section ends: before “Data validation”**

Suppose the URL is:

```text
/items/3
```

and you declared:

```python
item_id: int
```

FastAPI converts `"3"` from the URL into the Python integer:

```python
3
```

So your function receives:

```python
item_id == 3
```

not:

```python
item_id == "3"
```

### Important

FastAPI automatically performs **data parsing/conversion** based on your type declaration.

```text
URL
 ↓
"3"   ← string coming from HTTP
 ↓
int conversion
 ↓
3     ← Python integer
```

---

# 4. Data Validation

**Section starts: Data validation**
**Section ends: before “Documentation”**

Type declarations don't just convert data — they also **validate** it.

Suppose:

```python
item_id: int
```

but the user visits:

```text
/items/foo
```

`"foo"` cannot be converted to an integer.

FastAPI automatically returns a validation error.

For example:

```json
{
  "detail": [
    {
      "type": "int_parsing",
      "loc": ["path", "item_id"],
      "msg": "Input should be a valid integer",
      "input": "foo"
    }
  ]
}
```

The same problem happens with:

```text
/items/4.2
```

because `4.2` is a float, not an integer.

### The important concept

By writing:

```python
item_id: int
```

you get **two things automatically**:

```text
Type declaration
      ↓
Data conversion
      +
Data validation
```

The error also tells you **where the validation failed**, which is very useful during development and debugging.

---

# 5. Automatic API Documentation

**Section starts: Documentation**
**Section ends: before “Standards-based benefits”**

FastAPI automatically generates interactive API documentation.

Run your application and open:

```text
http://127.0.0.1:8000/docs
```

FastAPI uses **Swagger UI** for this documentation.

Because you wrote:

```python
item_id: int
```

the documentation knows that:

```text
item_id → integer
```

### Key point

You don't separately write documentation for this information.

Your Python type declaration gives FastAPI the information it needs.

---

# 6. Standards-Based Benefits & Alternative Documentation

**Section starts: Standards-based benefits, alternative documentation**
**Section ends: before “Pydantic”**

FastAPI generates its API schema using the **OpenAPI standard**.

Because OpenAPI is a standard, many external tools can understand FastAPI's API definition.

This includes tools that can generate code for different programming languages.

### ReDoc

FastAPI also provides another documentation interface called **ReDoc**.

Open:

```text
http://127.0.0.1:8000/redoc
```

So FastAPI gives you two documentation interfaces:

```text
/docs
   ↓
Swagger UI

/redoc
   ↓
ReDoc
```

Both are generated automatically from the OpenAPI schema.

---

# 7. Pydantic

**Section starts: Pydantic**
**Section ends: before “Order matters”**

FastAPI uses **Pydantic internally for data validation**.

So when you write:

```python
item_id: int
```

Pydantic helps FastAPI validate and process the data.

You can use the same style of type declarations for many types:

```python
str
float
bool
```

and more complex data types.

### Main idea

You describe your data using Python types, and FastAPI + Pydantic handle much of the validation for you.

---

# 8. Order Matters

**Section starts: Order matters**
**Section ends: before “Predefined values”**

This is a **very important FastAPI rule**.

FastAPI checks path operations **in the order they are declared**.

Suppose you have:

```python
@app.get("/users/me")
async def read_user_me():
    return {"user_id": "the current user"}
```

and:

```python
@app.get("/users/{user_id}")
async def read_user(user_id: str):
    return {"user_id": user_id}
```

You must put:

```text
/users/me
```

**before**

```text
/users/{user_id}
```

### Why?

Because:

```text
/users/{user_id}
```

can also match:

```text
/users/me
```

FastAPI could interpret:

```text
me
```

as:

```python
user_id = "me"
```

So the correct order is:

```python
@app.get("/users/me")
async def read_user_me():
    ...


@app.get("/users/{user_id}")
async def read_user(user_id: str):
    ...
```

### Rule to remember

> **More specific/fixed paths should come before variable paths that could match them.**

---

## 8.1 You Cannot Redefine the Same Path Operation

You also cannot effectively define the same HTTP method + path twice.

For example:

```python
@app.get("/users")
async def read_users():
    return ["Rick", "Morty"]


@app.get("/users")
async def read_users2():
    return ["Bean", "Elfo"]
```

Both are:

```text
GET /users
```

The first one is matched first, so it will always be used.

### Remember

Don't define two identical path operations expecting FastAPI to choose between them.

---

# 9. Predefined Path Parameter Values

**Section starts: Predefined values**
**Section ends: before “Path parameters containing paths”**

Sometimes a path parameter should only accept a **fixed set of values**.

For example:

```text
/models/alexnet
/models/resnet
/models/lenet
```

You don't want:

```text
/models/anything
```

to be valid.

For this, FastAPI can use Python's `Enum`.

---

# 10. Creating an Enum

**Section starts: Create an Enum class**
**Section ends: before “Declare a path parameter”**

First import `Enum`:

```python
from enum import Enum
```

Then create your enum:

```python
class ModelName(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"
```

Notice:

```python
class ModelName(str, Enum):
```

It inherits from both:

```text
str
+
Enum
```

### Why `str`?

It tells FastAPI/OpenAPI that these enum values are strings.

The available values are:

```text
alexnet
resnet
lenet
```

These are the **only allowed values**.

---

# 11. Using the Enum as a Path Parameter

**Section starts: Declare a path parameter**
**Section ends: before “Check the docs”**

Now use the enum as the parameter's type:

```python
@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
    ...
```

Instead of:

```python
model_name: str
```

you use:

```python
model_name: ModelName
```

Now FastAPI knows:

> `model_name` can only be one of the values defined in `ModelName`.

For example:

```text
/models/alexnet      ✅
/models/resnet       ✅
/models/lenet        ✅
/models/something    ❌
```

The example's model names — AlexNet, ResNet, and LeNet — are simply names of machine-learning models.

---

# 12. Enum Values Appear in the Docs

**Section starts: Check the docs**
**Section ends: before “Working with Python enumerations”**

Because FastAPI knows the predefined values, the interactive API documentation can display the allowed choices.

So instead of the user having to guess what values are accepted, the documentation can show:

```text
alexnet
resnet
lenet
```

---

# 13. Working with Python Enumerations

**Section starts: Working with Python enumerations**
**Section ends: before “Path parameters containing paths”**

When FastAPI receives the path parameter, it converts it into an **Enum member**.

For example:

```text
/models/alexnet
```

results in:

```python
model_name == ModelName.alexnet
```

It isn't simply treated as an arbitrary string.

---

## 13.1 Comparing Enum Members

**Section starts: Compare enumeration members**
**Section ends: before “Get the enumeration value”**

You can compare the received value with an enum member:

```python
if model_name is ModelName.alexnet:
    ...
```

This checks whether the received enum member is specifically:

```python
ModelName.alexnet
```

---

## 13.2 Getting the Actual Enum Value

**Section starts: Get the enumeration value**
**Section ends: before “Return enumeration members”**

To get the actual value stored inside the enum, use:

```python
model_name.value
```

For example:

```python
ModelName.lenet.value
```

returns:

```text
"lenet"
```

So:

```python
model_name
```

is the enum member, while:

```python
model_name.value
```

gives you its actual value.

---

## 13.3 Returning Enum Members

**Section starts: Return enumeration members**
**Section ends: before “Path parameters containing paths”**

You can return an enum member directly from your FastAPI function.

For example:

```python
return {
    "model_name": model_name,
    "message": "..."
}
```

FastAPI converts the enum member into its corresponding value when producing the JSON response.

So the client receives:

```json
{
  "model_name": "alexnet",
  "message": "Deep Learning FTW!"
}
```

rather than some Python-specific enum representation.

---

# 14. Path Parameters Containing Paths

**Section starts: Path parameters containing paths**
**Section ends: before “OpenAPI support”**

Normally you might have:

```python
/files/{file_path}
```

and expect:

```text
/files/myfile.txt
```

But what if the parameter itself needs to contain a path?

For example:

```text
home/johndoe/myfile.txt
```

You want a URL like:

```text
/files/home/johndoe/myfile.txt
```

The problem is that `/` normally separates different parts of a URL path.

---

# 15. OpenAPI Support for Path Parameters Containing Paths

**Section starts: OpenAPI support**
**Section ends: before “Path convertor”**

OpenAPI doesn't have a standard way to describe a path parameter that itself contains multiple `/`-separated path segments.

However, FastAPI still allows this functionality using a feature from **Starlette**, which FastAPI is built on.

The API will still work, although the automatically generated documentation won't specifically explain that the parameter contains a path.

---

# 16. Path Converter

**Section starts: Path convertor**
**Section ends: before “Recap”**

To tell FastAPI that a parameter should capture an entire path, use:

```python
/files/{file_path:path}
```

The important part is:

```text
:path
```

So:

```text
{file_path:path}
```

means:

> Capture the parameter as a path, including `/`.

Example:

```python
@app.get("/files/{file_path:path}")
async def read_file(file_path: str):
    return {"file_path": file_path}
```

Now a request like:

```text
/files/home/johndoe/myfile.txt
```

can give:

```python
file_path = "home/johndoe/myfile.txt"
```

### Important detail: leading `/`

If you need the value itself to start with `/`, for example:

```text
/home/johndoe/myfile.txt
```

then the URL becomes:

```text
/files//home/johndoe/myfile.txt
```

Notice the **double slash**:

```text
/files//home/...
       ^^
```

That's because one `/` separates `files` from the parameter, and the second `/` belongs to the parameter's value.

---

# 17. Recap — What FastAPI Gives You

**Section starts: Recap**
**Section ends: END**

The main lesson of this entire chapter is:

> **Use normal Python type declarations, and FastAPI gives you a lot automatically.**

For example:

```python
@app.get("/items/{item_id}")
async def read_item(item_id: int):
    ...
```

That single:

```python
item_id: int
```

gives you several benefits.

### 1. Editor support

Your IDE can provide:

- Error checking
- Autocomplete
- Better development assistance

### 2. Data parsing

FastAPI converts incoming data into the declared Python type.

```text
"3" → 3
```

### 3. Data validation

FastAPI checks whether the incoming data actually matches the declared type.

```text
"foo" → ❌ not an int
```

### 4. API annotation

Your Python type declarations describe what your API expects.

### 5. Automatic documentation

FastAPI uses those declarations to automatically generate API documentation.

---

# 🧠 The Whole Chapter in One Picture

```text
                 FASTAPI PATH PARAMETERS
                         │
          ┌──────────────┴──────────────┐
          │                             │
     Basic parameter              Typed parameter
          │                             │
   /items/{item_id}             item_id: int
                                        │
                         ┌──────────────┼──────────────┐
                         │              │              │
                      Parsing       Validation      Docs
                         │              │              │
                       "3" → 3      "foo" → ❌      /docs
```

Then there are some important special cases:

```text
Path parameters
│
├── Basic parameters
│
├── Type declarations
│   ├── Conversion
│   └── Validation
│
├── Automatic documentation
│   ├── Swagger UI → /docs
│   └── ReDoc → /redoc
│
├── Pydantic
│   └── Handles validation internally
│
├── Order matters
│   ├── /users/me
│   └── /users/{user_id}
│
├── Enum values
│   ├── alexnet
│   ├── resnet
│   └── lenet
│
└── Path inside a path parameter
    └── /files/{file_path:path}
```

## ⭐ What you should remember

If you're learning FastAPI, these are the **core takeaways** from this chapter:

1. **`{item_id}` creates a path parameter.**
2. **`item_id: int` tells FastAPI its expected type.**
3. FastAPI automatically **converts** the incoming value.
4. FastAPI automatically **validates** the value.
5. The same type information helps generate **API documentation**.
6. **`/docs` = Swagger UI**, and **`/redoc` = ReDoc**.
7. FastAPI uses **Pydantic** for data validation.
8. **Path operation order matters.**
9. Put fixed/specific paths like `/users/me` **before** `/users/{user_id}`.
10. Don't define the same path operation twice.
11. Use **`Enum`** when only certain values are allowed.
12. Use **`{file_path:path}`** when a path parameter itself needs to contain `/`.
13. The big FastAPI idea is: **declare your data types once, and FastAPI uses them for parsing, validation, editor support, and documentation.**
