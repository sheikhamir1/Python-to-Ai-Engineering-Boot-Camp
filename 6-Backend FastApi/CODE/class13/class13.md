# FastAPI - Response Status Code

Think of an HTTP status code as a short, numeric summary of how a request went. When someone asks your API to do something, your API sends back the requested data, but it also attaches a 3-digit number (like `200` or `404`) so the other person's computer instantly knows if it was a success, a failure, or something else.

Here is how FastAPI handles them.

## 1. How to Set a Status Code

By default, FastAPI usually sends a `200 OK` status code when a request succeeds. But sometimes you want to send a different one, like `201 Created` when a user successfully creates a new account.

You can set this using the `status_code` parameter.

```python
from fastapi import FastAPI

app = FastAPI()

# Notice the status_code goes inside the @app.post() part!
@app.post("/items/", status_code=201)
async def create_item(name: str):
    return {"name": name}

```

> **The Golden Rule:** The `status_code` goes in the **decorator** (the line with the `@` symbol at the top). It does _not_ go inside the parenthesis of your actual Python function (`def create_item(...)`).

When you set this up, FastAPI does two things for you automatically:

1. It sends that exact number back to the client.
2. It adds it to your automatic Swagger UI documentation so other developers know what to expect.

---

## 2. The HTTP Status Code Cheat Sheet

You will see these 3-digit numbers everywhere in web development. Here is the simple breakdown of what the different groups mean:

| Number Range | Category    | What it means for you                                                 | Common Examples  |
| ------------ | ----------- | --------------------------------------------------------------------- | ---------------- |
| **100s**     | Information | "Hold on, I'm processing." You will almost never code these yourself. | N/A              |
| **200s**     | Success     | "Everything worked perfectly!" This is your bread and butter.         | **200** (OK)<br> |

<br>**201** (Created)<br>

<br>**204** (No Content) |
| **300s** | Redirection | "The thing you want has moved over there." | **304** (Not Modified) |
| **400s** | Client Error | "You messed up." The user sent bad data or asked for something that doesn't exist. | **400** (Bad Request)<br>

<br>**404** (Not Found) |
| **500s** | Server Error | "I messed up." Your code crashed or your database is down. FastAPI handles these automatically when your code breaks. | **500** (Internal Server Error) |

---

## 3. Pro-Tip: Don't Memorize Numbers

It is hard to remember if "Created" is `201` or `202`. FastAPI has a built-in shortcut so you don't have to memorize anything.

You can import `status` from `fastapi`. This allows you to type out the words in your code editor, and the editor will autocomplete it for you!

```python
from fastapi import FastAPI, status

app = FastAPI()

# Using the built-in words instead of typing "201"
@app.post("/items/", status_code=status.HTTP_201_CREATED)
async def create_item(name: str):
    return {"name": name}

```

This code does the exact same thing as writing `201`, but it's much easier for humans to read and write without making typos.
