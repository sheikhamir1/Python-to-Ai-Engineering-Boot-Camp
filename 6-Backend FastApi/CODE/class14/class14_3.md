# Global Error Handling

## 1. Imagine a small product API

We have three products:

```python
products = {
    1: {"name": "Laptop", "price": 800},
    2: {"name": "Mouse", "price": 20},
    3: {"name": "Keyboard", "price": 50},
}
```

We want these endpoints:

```text
GET /products/1
GET /products/999
DELETE /products/999
```

If product `999` doesn't exist, we want **every endpoint** to return the same error format:

```json
{
  "success": false,
  "error": "PRODUCT_NOT_FOUND",
  "message": "Product 999 was not found"
}
```

Instead of doing this separately in every endpoint, we'll handle it **globally**.

---

# 2. Complete working example

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


app = FastAPI()


# -------------------------
# Demo data
# -------------------------

products = {
    1: {"name": "Laptop", "price": 800},
    2: {"name": "Mouse", "price": 20},
    3: {"name": "Keyboard", "price": 50},
}


# -------------------------
# Custom Exception
# -------------------------

class ProductNotFoundException(Exception):
    def __init__(self, product_id: int):
        self.product_id = product_id


# -------------------------
# GLOBAL Exception Handler
# -------------------------

@app.exception_handler(ProductNotFoundException)
async def product_not_found_handler(
    request: Request,
    exc: ProductNotFoundException
):
    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "error": "PRODUCT_NOT_FOUND",
            "message": f"Product {exc.product_id} was not found",
        },
    )


# -------------------------
# Endpoint 1
# -------------------------

@app.get("/products/{product_id}")
async def get_product(product_id: int):

    if product_id not in products:
        raise ProductNotFoundException(product_id)

    return {
        "success": True,
        "product": products[product_id],
    }


# -------------------------
# Endpoint 2
# -------------------------

@app.delete("/products/{product_id}")
async def delete_product(product_id: int):

    if product_id not in products:
        raise ProductNotFoundException(product_id)

    deleted_product = products.pop(product_id)

    return {
        "success": True,
        "message": f"{deleted_product['name']} deleted successfully",
    }
```

---

# 3. What makes this "global"?

Look carefully at this part:

```python
@app.exception_handler(ProductNotFoundException)
async def product_not_found_handler(request, exc):
    ...
```

This handler is registered on:

```python
app
```

not on:

```python
get_product()
```

or:

```python
delete_product()
```

That's what makes it **global for the entire FastAPI application**.

In other words:

```text
                  FastAPI Application
                         │
              ┌──────────┴──────────┐
              │                     │
       GET /products/{id}    DELETE /products/{id}
              │                     │
              │                     │
              └──────────┬──────────┘
                         │
                  ProductNotFound
                         │
                         ▼
              GLOBAL EXCEPTION HANDLER
                         │
                         ▼
                   JSON Response
```

Any endpoint that raises:

```python
ProductNotFoundException
```

will be handled by:

```python
product_not_found_handler()
```

---

# 4. Let's actually make a request

Suppose we call:

```text
GET /products/1
```

Product `1` exists.

So:

```python
if product_id not in products:
```

is false.

We return:

```json
{
  "success": true,
  "product": {
    "name": "Laptop",
    "price": 800
  }
}
```

Nothing unusual happens.

---

## Now request product 999

```text
GET /products/999
```

Our endpoint does:

```python
if product_id not in products:
    raise ProductNotFoundException(product_id)
```

So this happens:

```text
GET /products/999
        ↓
get_product()
        ↓
Product 999 doesn't exist
        ↓
raise ProductNotFoundException(999)
        ↓
FastAPI looks for a handler
        ↓
Finds ProductNotFoundException handler
        ↓
product_not_found_handler()
        ↓
HTTP 404
```

The client receives:

```json
{
  "success": false,
  "error": "PRODUCT_NOT_FOUND",
  "message": "Product 999 was not found"
}
```

---

# 5. Here's where the global behavior becomes useful

Now look at our second endpoint:

```python
@app.delete("/products/{product_id}")
async def delete_product(product_id: int):

    if product_id not in products:
        raise ProductNotFoundException(product_id)

    ...
```

Suppose we call:

```text
DELETE /products/999
```

The **same exception** happens:

```python
raise ProductNotFoundException(product_id)
```

And we get the **same global handler**:

```python
product_not_found_handler()
```

So the response is again:

```json
{
  "success": false,
  "error": "PRODUCT_NOT_FOUND",
  "message": "Product 999 was not found"
}
```

Notice something important:

### We didn't write this inside `delete_product()`:

```python
return JSONResponse(
    status_code=404,
    content={
        "success": False,
        "error": "PRODUCT_NOT_FOUND",
        ...
    }
)
```

And we didn't write it inside `get_product()` either.

We wrote the error-response logic **once**:

```python
@app.exception_handler(ProductNotFoundException)
async def product_not_found_handler(...):
```

That's the major benefit of global exception handling.

---

# 6. Why not just use `HTTPException`?

You might be wondering:

> "Why create `ProductNotFoundException`? Couldn't I just use `HTTPException`?"

Absolutely.

For simple applications, you can do:

```python
raise HTTPException(
    status_code=404,
    detail="Product not found"
)
```

But custom exceptions become useful when your application grows.

For example, you might eventually have:

```text
ProductNotFoundException
UserNotFoundException
OrderNotFoundException
InsufficientBalanceException
PaymentFailedException
PermissionDeniedException
```

And you can give each one its own global handler.

---

# 7. Multiple global handlers

Here's a more realistic example.

```python
class ProductNotFoundException(Exception):
    def __init__(self, product_id: int):
        self.product_id = product_id


class InsufficientBalanceException(Exception):
    def __init__(self, required: float, available: float):
        self.required = required
        self.available = available
```

Now we can register two global handlers:

```python
@app.exception_handler(ProductNotFoundException)
async def product_not_found_handler(request, exc):

    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "error": "PRODUCT_NOT_FOUND",
            "message": f"Product {exc.product_id} was not found",
        },
    )


@app.exception_handler(InsufficientBalanceException)
async def insufficient_balance_handler(request, exc):

    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "error": "INSUFFICIENT_BALANCE",
            "message": (
                f"You need ${exc.required}, "
                f"but only have ${exc.available}"
            ),
        },
    )
```

Now FastAPI knows:

```text
ProductNotFoundException
          ↓
product_not_found_handler()


InsufficientBalanceException
          ↓
insufficient_balance_handler()
```

And these handlers work across your application.

---

# 8. What does "global" NOT mean?

This is important.

Global does **not** mean:

> "Catch every possible error and hide everything."

Instead, it means:

> "For this particular exception type, I have registered one handler at the application level."

For example:

```python
@app.exception_handler(ProductNotFoundException)
```

means:

> Whenever `ProductNotFoundException` is raised anywhere in this FastAPI app, use this handler.

---

# 9. A very useful real-world architecture

In a larger FastAPI application, you might structure things like this:

```text
my_app/
│
├── main.py
│
├── exceptions/
│   ├── product.py
│   ├── user.py
│   └── payment.py
│
├── handlers/
│   └── exception_handlers.py
│
├── routers/
│   ├── products.py
│   ├── users.py
│   └── payments.py
│
└── services/
    ├── product_service.py
    └── payment_service.py
```

Your service might simply say:

```python
if product is None:
    raise ProductNotFoundException(product_id)
```

It doesn't need to worry about creating an HTTP response.

The global handler takes care of that.

This creates a nice separation:

```text
Business logic
     │
     │ raise exception
     ▼
Exception
     │
     ▼
Global handler
     │
     │ creates HTTP response
     ▼
Client
```

---

# 10. One more important concept: global handling of unexpected errors

There's another type of global handler you may see:

```python
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    ...
```

This means:

> "If an unexpected Python exception occurs anywhere in my application, handle it here."

For example:

```python
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):

    print(f"Unexpected error: {exc}")

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "INTERNAL_SERVER_ERROR",
            "message": "Something went wrong",
        },
    )
```

Now imagine you accidentally have:

```python
@app.get("/test")
async def test():
    result = 10 / 0
    return result
```

`10 / 0` causes:

```text
ZeroDivisionError
```

You didn't explicitly handle that error inside `/test`.

But the global:

```python
@app.exception_handler(Exception)
```

can catch it and return:

```json
{
  "success": false,
  "error": "INTERNAL_SERVER_ERROR",
  "message": "Something went wrong"
}
```

with:

```text
500 Internal Server Error
```

### But be careful

You generally **shouldn't expose the actual Python exception to the client**:

```python
"message": str(exc)
```

because it could reveal internal implementation details, database information, file paths, etc.

Instead:

```json
{
  "success": false,
  "error": "INTERNAL_SERVER_ERROR",
  "message": "Something went wrong"
}
```

And log the real exception internally.

---

# The easiest way to understand global error handling

Think of a restaurant.

Without global handling:

```text
Waiter A → handles ProductNotFound himself
Waiter B → handles ProductNotFound himself
Waiter C → handles ProductNotFound himself
Waiter D → handles ProductNotFound himself
```

You have duplicated logic everywhere.

With global handling:

```text
Waiter A ─┐
Waiter B ─┤
Waiter C ─┼──→ One Manager → handles the error
Waiter D ─┘
```

Your endpoints simply say:

```python
raise ProductNotFoundException(product_id)
```

And the application-level handler decides:

```python
@app.exception_handler(ProductNotFoundException)
```

**how that exception should become an HTTP response.**

So the fundamental distinction is:

> **Local error handling:** "I am inside this endpoint, and I'm handling this error here."

> **Global error handling:** "I have registered a handler at the application level, so any endpoint that raises this exception can be handled consistently in one place."

And that's exactly what the FastAPI documentation means by **installing custom exception handlers globally**.
