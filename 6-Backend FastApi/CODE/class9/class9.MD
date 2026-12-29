# Declare Request Example Data

Welcome class! Today, we are going to look at how to declare example data for your requests in FastAPI.

When you build an API, it is incredibly helpful to provide example payloads so that anyone using your API (including frontend developers or even yourself in the future) can see exactly what data format is expected directly in the automatically generated Swagger UI documentation (`/docs`).

FastAPI gives us a few different ways to accomplish this. Let's walk through them.

---

## 1. Model-Level Examples (Pydantic `model_config`)

The first way to add examples is at the model level. We can add a configuration dictionary to our Pydantic model that injects our example directly into the generated JSON Schema.

To do this, we use the `model_config` attribute and set `json_schema_extra`.

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None

    # Here is where we declare our example data
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Foo",
                    "description": "A very nice Item",
                    "price": 35.4,
                    "tax": 3.2,
                }
            ]
        }
    }

```

_Note: You can use this exact same `json_schema_extra` technique to add any custom metadata you want to your schema, like UI hints for a frontend application!_

## 2. Field-Level Examples (Pydantic `Field`)

If you prefer to define examples on a per-property basis rather than for the entire model at once, you can use Pydantic's `Field()` function.

```python
from pydantic import BaseModel, Field

class Item(BaseModel):
    name: str = Field(examples=["Foo"])
    description: str | None = Field(default=None, examples=["A very nice Item"])
    price: float = Field(examples=[35.4])
    tax: float | None = Field(default=None, examples=[3.2])

```

## 3. Route-Level Examples (`openapi_examples`)

Sometimes you want to show **multiple different examples** for a single endpoint—for instance, one example showing a perfectly valid request, and another showing an invalid request to demonstrate error handling.

Currently, Swagger UI has some limitations displaying multiple examples directly from the internal JSON Schema. To get around this and build beautiful documentation, we use the OpenAPI-specific parameter called `openapi_examples` inside our route dependencies (like `Body()`, `Path()`, `Query()`, etc.).

Here is our primary, comprehensive example of how to implement this in your route using Python's `Annotated` type hint:

```python
from typing import Annotated
from fastapi import Body, FastAPI
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None

@app.put("/items/{item_id}")
async def update_item(
    item_id: int,
    item: Annotated[
        Item,
        Body(
            openapi_examples={
                "normal": {
                    "summary": "A normal example",
                    "description": "A **normal** item works correctly.",
                    "value": {
                        "name": "Foo",
                        "description": "A very nice Item",
                        "price": 35.4,
                        "tax": 3.2,
                    },
                },
                "converted": {
                    "summary": "An example with converted data",
                    "description": "FastAPI converts price `strings` to `numbers` automatically.",
                    "value": {
                        "name": "Bar",
                        "price": "35.4", # Notice this is a string
                    },
                },
                "invalid": {
                    "summary": "Invalid data is rejected",
                    "description" : "This is Invalid data"
                    "value": {
                        "name": "Baz",
                        "price": "thirty five point four", # Will throw an error
                    },
                },
            },
        ),
    ],
):
    return {"item_id": item_id, "item": item}

```

By providing a dictionary of examples (each containing a `summary`, optional `description` supporting Markdown, and the `value`), Swagger UI will generate a neat dropdown menu allowing users to toggle between these different scenarios.

_(Note: While you can also pass a simple `examples=[...]` list into `Body()`, sticking to `openapi_examples` is the recommended workaround if you want Swagger UI to display multiple distinct examples cleanly)._

---

## A Brief Technical History Lesson

I want you to understand _why_ things are structured this way, so here is a quick look under the hood at how OpenAPI and JSON Schema evolved:

1. **The Old Way (Before OpenAPI 3.1.0):** JSON Schema originally didn't support examples. So, OpenAPI created its own custom field called `example` (singular). Older versions of FastAPI (before 0.99.0) had to inject these examples directly into the path operation, outside of the standard JSON Schema.
2. **The Standardization:** Eventually, JSON Schema added official support for an `examples` (plural) list. OpenAPI 3.1.0 adopted this standard.
3. **The Swagger UI Catch-Up:** Even after OpenAPI 3.1.0 was released, Swagger UI (the tool that renders `/docs`) took a while to update. It struggled to show multiple examples from standard JSON Schema correctly.
4. **The Modern Solution:** To fix this UI problem, FastAPI 0.103.0 introduced `openapi_examples`. This allows you to specifically target OpenAPI's detailed example format to get those nice UI dropdowns.

**The main takeaway for you:** Always ensure you are using FastAPI version 0.99.0 or above. Avoid the old, deprecated singular `example` keyword. Always use the plural `examples` list, or `openapi_examples` when you need rich, multi-scenario documentation!
