# Handling Forms Parameter And Models in FastAPI

When you build an API, most of the time you will receive data in a format called JSON. However, if a user clicks a "Submit" button on a standard HTML webpage, the browser doesn't send JSON. It sends **Form Data** (which looks a bit different behind the scenes).

FastAPI needs you to explicitly tell it when to expect Form Data so it knows how to read it.

## 1. The Setup

Before you can read Form Data in FastAPI, you have to install an extra tool that knows how to decode it. You only have to do this once per project:

```bash
# In your terminal
uv add python-multipart

```

---

## 2. Reading Basic Form Fields

To read form data, you need to import `Form` from FastAPI. You use it in your function parameters to say, _"Hey, look for this specific data inside the HTML form."_

```python
from typing import Annotated
from fastapi import FastAPI, Form

app = FastAPI()

@app.post("/login/")
async def login(
    username: Annotated[str, Form()],
    password: Annotated[str, Form()]
):
    return {"username": username}

```

> **The Golden Rule:** You _must_ use `Form()` here. If you don't, FastAPI will get confused and try to find the `username` and `password` inside a JSON body or in the URL, and your app will crash when the form is submitted.

---

## 3. The "No Mixing" Rule

There is an important rule in web development that FastAPI enforces: **You cannot mix JSON data and Form Data in the same request body.**

This isn't a FastAPI rule; it is a fundamental rule of how the internet (HTTP) works. A request body is either formatted as a Form or formatted as JSON. You have to pick one!

---

## 4. Keeping It Clean: Form Models

If your form has 10 fields (name, email, age, address, etc.), writing `Annotated[str, Form()]` 10 times gets really messy.

Instead, you can group all those form fields into a **Pydantic Model**, exactly like you would for JSON data. FastAPI is smart enough to extract the form data and pack it into your model.

```python
from typing import Annotated
from fastapi import FastAPI, Form
from pydantic import BaseModel

app = FastAPI()

# 1. Create a model to hold all the form fields
class FormData(BaseModel):
    username: str
    password: str

# 2. Tell FastAPI to fill this model using Form data
@app.post("/login/")
async def login(data: Annotated[FormData, Form()]):
    return data

```

---

## 5. Strict Mode: Forbidding Extra Fields

Sometimes people try to send extra, sneaky data in a form (like `admin_status: true`) to see if they can trick your system.

You can make your Form Model strict by adding a special configuration line. If a user tries to send any field that isn't explicitly listed in your model, FastAPI will automatically reject the request and throw an error.

```python
class FormData(BaseModel):
    username: str
    password: str

    # This line tells FastAPI: "If they send anything else, reject it!"
    model_config = {"extra": "forbid"}

```
