# FastAPI - Error Handling

Imagine you are building an **online shopping API**.

A user sends:

```text
GET /products/123
```

Your API needs to answer one of two things:

- ✅ Product 123 exists → return the product.
- ❌ Product 123 doesn't exist → tell the user that it doesn't exist.

This is what **error handling** in FastAPI is about.

---

## 1. What is an HTTP error?

When an API request succeeds, we usually return a **2xx status code**.

For example:

```text
200 OK
```

means:

> "Your request was successful."

But sometimes the **client has done something wrong** or requested something that doesn't exist.

Then we commonly use **4xx status codes**.

For example:

| Status | Meaning          | Real example                            |
| ------ | ---------------- | --------------------------------------- |
| `400`  | Bad Request      | Request is malformed                    |
| `401`  | Unauthorized     | User isn't logged in                    |
| `403`  | Forbidden        | User is logged in but has no permission |
| `404`  | Not Found        | Product doesn't exist                   |
| `422`  | Validation Error | Wrong data type/format                  |

Think of it like this:

```text
Client
   |
   | "Give me product 999"
   ↓
FastAPI
   |
   | Product 999 doesn't exist
   ↓
404 Not Found
```

---

# 2. `HTTPException`

This is the most important concept in this section.

FastAPI gives you:

```python
from fastapi import HTTPException
```

You use it when you want to **stop the request and send an error response**.

For example:

```python
@app.get("/products/{product_id}")
async def get_product(product_id: int):

    if product_id not in products:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return products[product_id]
```

The important part is:

```python
raise HTTPException(...)
```

### Why `raise` instead of `return`?

Because an error isn't a normal result.

You don't want this:

```python
return HTTPException(...)
```

You want:

```python
raise HTTPException(...)
```

`raise` means:

> "Stop executing this request right now and send this error to the client."

---

# 3. Real-world example

Suppose your database contains:

```python
products = {
    1: "iPhone",
    2: "Laptop",
    3: "Keyboard"
}
```

The client asks:

```text
GET /products/2
```

Your code finds product `2`.

Response:

```json
{
  "product": "Laptop"
}
```

Status:

```text
200 OK
```

But the client asks:

```text
GET /products/99
```

There is no product `99`.

So you do:

```python
raise HTTPException(
    status_code=404,
    detail="Product not found"
)
```

FastAPI automatically sends:

```json
{
  "detail": "Product not found"
}
```

with:

```text
404 Not Found
```

So the client knows exactly what happened.

---

# 4. `HTTPException` immediately stops the request

This is an important point from the documentation.

Suppose you have:

```python
@app.get("/products/{product_id}")
async def get_product(product_id: int):

    if product_id not in products:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    print("This will run only if product exists")

    return products[product_id]
```

If the product doesn't exist:

```python
raise HTTPException(...)
```

happens.

The function effectively stops there.

The following code isn't executed.

Think:

```text
Request
  ↓
Check product
  ↓
Doesn't exist
  ↓
raise HTTPException
  ↓
STOP ❌
  ↓
Send 404 to client
```

---

# 5. `detail` doesn't have to be a string

You might normally write:

```python
detail="Product not found"
```

But FastAPI can also accept JSON-compatible data.

For example:

```python
raise HTTPException(
    status_code=400,
    detail={
        "message": "Invalid product",
        "product_id": 99
    }
)
```

FastAPI can turn that into JSON:

```json
{
  "detail": {
    "message": "Invalid product",
    "product_id": 99
  }
}
```

You can also use lists, dictionaries, etc.

---

# 6. Custom headers

Sometimes an error response needs extra information in the **HTTP headers**.

For example:

```python
raise HTTPException(
    status_code=404,
    detail="Product not found",
    headers={
        "X-Error": "Product lookup failed"
    }
)
```

Now the response has:

```text
Status: 404

Header:
X-Error: Product lookup failed
```

This is mostly useful for **advanced cases**, especially security-related situations.

As a beginner, you probably won't need this very often.

---

# 7. Custom Exception Handlers

Now we get to a more advanced concept.

Normally, FastAPI already knows how to handle exceptions.

For example:

```python
raise HTTPException(
    status_code=404,
    detail="Product not found"
)
```

FastAPI automatically turns that into a JSON response.

But sometimes **you want to control how errors look**.

That's where an **exception handler** comes in.

Think of an exception handler as:

> "Whenever this particular error happens, use this function to deal with it."

For example:

```python
@app.exception_handler(MyException)
async def my_exception_handler(request, exc):
    ...
```

This means:

> "Whenever `MyException` happens, call `my_exception_handler`."

---

# 8. Real-world custom exception

Imagine your shopping application has a special error:

```python
class OutOfStockException(Exception):
    def __init__(self, product_name):
        self.product_name = product_name
```

Your endpoint might do:

```python
if product.stock == 0:
    raise OutOfStockException(product.name)
```

Now FastAPI needs to know:

> "What should I do when `OutOfStockException` happens?"

So you create a handler:

```python
@app.exception_handler(OutOfStockException)
async def out_of_stock_handler(request, exc):
    return JSONResponse(
        status_code=409,
        content={
            "message": f"{exc.product_name} is out of stock"
        }
    )
```

Now the flow is:

```text
User requests product
        ↓
Product has no stock
        ↓
raise OutOfStockException
        ↓
FastAPI finds the handler
        ↓
out_of_stock_handler()
        ↓
HTTP 409 response
```

The client receives:

```json
{
  "message": "iPhone is out of stock"
}
```

---

# 9. What is `RequestValidationError`?

This is another important FastAPI concept.

FastAPI automatically validates incoming data.

Suppose you define:

```python
class Product(BaseModel):
    name: str
    price: float
    quantity: int
```

And your API expects:

```json
{
  "name": "Keyboard",
  "price": 50,
  "quantity": 10
}
```

That's valid.

But suppose someone sends:

```json
{
  "name": "Keyboard",
  "price": 50,
  "quantity": "ten"
}
```

Your model says:

```python
quantity: int
```

but the client sent:

```text
"ten"
```

which isn't an integer.

FastAPI detects this automatically.

It creates a:

```python
RequestValidationError
```

and returns an error response.

So you don't have to manually write:

```python
if not isinstance(quantity, int):
    ...
```

FastAPI/Pydantic handles that validation for you.

---

# 10. Why would we customize validation errors?

FastAPI normally gives you a detailed JSON response.

For example:

```json
{
  "detail": [
    {
      "loc": ["body", "quantity"],
      "msg": "Input should be a valid integer"
    }
  ]
}
```

That's useful.

But perhaps your company wants every API error to have this format:

```json
{
  "success": false,
  "error": "VALIDATION_ERROR",
  "message": "Invalid product data"
}
```

You can create your own exception handler for `RequestValidationError`.

Conceptually:

```python
@app.exception_handler(RequestValidationError)
async def validation_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": "VALIDATION_ERROR",
            "message": "Invalid product data"
        }
    )
```

Now you control the format of validation errors.

---

# 11. `RequestValidationError.body`

This part is particularly useful when **debugging**.

Suppose the client sends:

```json
{
  "name": "Keyboard",
  "quantity": "ten"
}
```

FastAPI knows the request body was:

```json
{
  "name": "Keyboard",
  "quantity": "ten"
}
```

even though it was invalid.

You can access it through:

```python
exc.body
```

For example:

```python
@app.exception_handler(RequestValidationError)
async def validation_handler(request, exc):

    print("Bad request body:", exc.body)

    ...
```

This can be useful during development.

### Important warning

Be careful about returning the entire request body to users.

It might contain sensitive information such as:

```json
{
  "username": "john",
  "password": "secret123"
}
```

You don't want to accidentally put that into an error response.

So the documentation warns you to be careful with what you expose.

---

# 12. FastAPI `HTTPException` vs Starlette `HTTPException`

This is probably the most confusing part of the documentation.

FastAPI is built on top of **Starlette**.

Both have an `HTTPException`.

FastAPI's version is:

```python
from fastapi import HTTPException
```

Starlette's version is:

```python
from starlette.exceptions import HTTPException
```

FastAPI's `HTTPException` has some additional functionality.

For example, FastAPI allows:

```python
raise HTTPException(
    status_code=400,
    detail={
        "error": "INVALID_PRODUCT",
        "product_id": 123
    }
)
```

The `detail` can contain JSON-compatible data.

---

## Why does FastAPI tell us to use Starlette's exception when registering a handler?

Suppose you write:

```python
@app.exception_handler(StarletteHTTPException)
async def handler(request, exc):
    ...
```

This is better for a global HTTP exception handler because Starlette itself, or a Starlette plugin, might raise its own `HTTPException`.

So:

### When raising an exception in your FastAPI code:

Use:

```python
from fastapi import HTTPException
```

### When registering a global HTTP exception handler:

Use:

```python
from starlette.exceptions import HTTPException as StarletteHTTPException
```

That's the distinction the documentation is making.

---

# 13. Reusing FastAPI's default handlers

You don't always need to completely replace FastAPI's error handling.

Maybe you simply want to **log the error**, while keeping FastAPI's normal response.

For example:

```python
@app.exception_handler(StarletteHTTPException)
async def custom_handler(request, exc):

    print("HTTP error happened!")

    return await http_exception_handler(request, exc)
```

You're basically saying:

```text
Something went wrong
       ↓
My custom handler
       ↓
Log the error
       ↓
Use FastAPI's normal error response
```

This is useful in real applications.

For example, you might want:

```python
print("404 error occurred")
```

for logging/monitoring, but you don't want to redesign FastAPI's response format.

---

# Putting everything together

Here's the mental model I recommend remembering:

```text
                   Client
                     │
                     ▼
              FastAPI endpoint
                     │
          ┌──────────┴──────────┐
          │                     │
       Valid                  Invalid
          │                     │
          ▼                     ▼
      Process it          Raise exception
          │                     │
          ▼                     ▼
       200 OK          Exception Handler
                                │
                                ▼
                         Error Response
```

For example:

```text
GET /products/10
        │
        ▼
Does product 10 exist?
        │
    ┌───┴────┐
   YES       NO
    │         │
    ▼         ▼
  200       raise
    │      HTTPException
    │         │
    │         ▼
    │        404
    │         │
    ▼         ▼
 {"product": ...}
```

---

# The 5 things you should remember

If you're learning FastAPI, don't try to memorize the entire documentation section at once.

Remember these **five ideas**:

### 1. `HTTPException` = tell the client something went wrong

```python
raise HTTPException(
    status_code=404,
    detail="Product not found"
)
```

### 2. Use `raise`, not `return`

```python
raise HTTPException(...)
```

because the exception should immediately stop the request.

### 3. FastAPI automatically validates your input

If you say:

```python
quantity: int
```

and someone sends:

```json
{ "quantity": "hello" }
```

FastAPI detects the problem and produces a validation error.

### 4. Exception handlers let you customize errors

```python
@app.exception_handler(SomeException)
async def handler(request, exc):
    ...
```

Think:

> "When this error happens, run this function."

### 5. You usually don't need custom handlers at first

For most beginner FastAPI applications, this is enough:

```python
from fastapi import FastAPI, HTTPException

app = FastAPI()

products = {
    1: "Laptop",
    2: "Mouse"
}

@app.get("/products/{product_id}")
async def get_product(product_id: int):

    if product_id not in products:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return {
        "product": products[product_id]
    }
```

That's already proper FastAPI error handling.

**Custom exception handlers are something you add later** when your application needs a consistent error format, centralized logging, special exceptions, or other advanced behavior.

If you're learning FastAPI step-by-step, the key distinction to keep in your head is:

> **`raise HTTPException` handles a specific error in an endpoint; `@app.exception_handler()` controls how a type of error is handled globally.**
