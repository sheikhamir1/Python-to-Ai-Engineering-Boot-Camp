# Handling Headers Parameter And Models in FastAPI

In FastAPI, reading HTTP Headers (like `User-Agent`, `Host`, or custom tokens) works exactly the same way as reading Query, Path, or Cookie parameters.

Here is everything you need to know about working with headers.

## 1. Reading a Single Header (and the "Underscore Magic")

To read a header, import `Header` from FastAPI. Here is how you use it with the modern **Annotated** format:

```python
from typing import Annotated
from fastapi import FastAPI, Header

app = FastAPI()

@app.get("/items/")
async def read_items(user_agent: Annotated[str | None, Header()] = None):
    return {"User-Agent": user_agent}

```

### The "Underscore to Hyphen" Magic

Standard HTTP headers usually contain hyphens (like `User-Agent` or `Save-Data`). However, Python doesn't allow hyphens in variable names.

FastAPI handles this automatically!

- You write your Python variable with an underscore: `user_agent`.
- FastAPI automatically converts the underscore to a hyphen and looks for the header `User-Agent`. (Headers are also case-insensitive, so it will match `user-agent`, `USER-AGENT`, etc.).

**Want to disable this magic?**
If you specifically need a header to actually have an underscore (e.g., `strange_header`), you can disable the conversion by setting `convert_underscores=False`:

```python
strange_header: Annotated[str | None, Header(convert_underscores=False)]

```

_(Warning: Be careful with this, as some web servers and proxies block headers that contain underscores!)_

---

## 2. Handling Duplicate Headers

Sometimes, a client might send the exact same header multiple times. For example:
`X-Token: foo`
`X-Token: bar`

You can easily catch all of these values by telling FastAPI to expect a Python `list`.

```python
@app.get("/items/tokens/")
async def read_tokens(x_token: Annotated[list[str] | None, Header()] = None):
    return {"X-Token values": x_token}

```

If the user sends the two tokens above, FastAPI will neatly pack them into a list: `["bar", "foo"]`.

---

## 3. Grouping Headers with Pydantic Models

_(Note: This feature is supported in FastAPI version 0.115.0 and above)._

If your app requires several headers, you can organize them cleanly using a **Pydantic model**. Just like with cookies, this lets you validate multiple headers at once and even **forbid** unlisted ones.

```python
from typing import Annotated
from fastapi import FastAPI, Header
from pydantic import BaseModel

app = FastAPI()

# 1. Define your header model
class CommonHeaders(BaseModel):
    # Reject any headers that aren't explicitly listed below
    model_config = {"extra": "forbid"}

    host: str
    save_data: bool
    x_tag: list[str] = [] # Supports duplicate headers too!

# 2. Use the model in your route
@app.get("/items/grouped/")
async def read_items(headers: Annotated[CommonHeaders, Header()]):
    return headers

```

### What happens here?

- FastAPI looks at the incoming headers and extracts `host`, `save-data`, and `x-tag`.
- Because we added `model_config = {"extra": "forbid"}`, if a user tries to send a sneaky extra header (like `tool: plumbus`), FastAPI will block the request and return an `"Extra inputs are not permitted"` error.
- _(Note: You can also pass `Header(convert_underscores=False)` here if you need to disable the hyphen conversion for the whole model)._

---

## 4. How to Test This in Postman

**Important Note:** Just like cookies, **Headers do not go into the JSON "Body" tab** in Postman! You must use the **Headers** tab.

Here is exactly how to test the **Pydantic model example (from Step 3)** in Postman:

1. Open Postman and create a new **GET** request.
2. Enter your URL: `http://localhost:8000/items/grouped/`
3. Go to the **Headers** tab (next to Params and Body).
4. Add the following rows (Key and Value):

- **Key:** `Host` | **Value:** `localhost:8000`
- **Key:** `Save-Data` | **Value:** `true`
- **Key:** `X-Tag` | **Value:** `first_tag`
- **Key:** `X-Tag` | **Value:** `second_tag` _(Yes, add a second row with the same exact key!)_

5. Click **Send**.

**Expected JSON Response:**
FastAPI will convert the headers to match your Python variables, group them into the Pydantic model, and return this JSON:

```json
{
  "host": "localhost:8000",
  "save_data": true,
  "x_tag": ["first_tag", "second_tag"]
}
```

_(To test the error handling, simply add a new row in the Postman Headers tab with Key: `Tool` and Value: `plumbus`, then hit Send again!)_

---

### Summary

- Use `Header()` to read HTTP headers.
- FastAPI automatically converts Python `underscores_like_this` to HTTP `hyphens-like-this`.
- Use a `list` to catch duplicate headers.
- Use **Pydantic models** to organize multiple headers and optionally forbid unexpected ones.
- Always test these in the **Headers** tab in Postman, never in the JSON body!
