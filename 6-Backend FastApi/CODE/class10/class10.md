# Handling Cookies Parameter And Models in FastAPI

In FastAPI, reading cookies sent by a user's browser is just as easy as reading Path or Query parameters. Here is everything you need to know about working with cookies.

## 1. Reading a Single Cookie

To read a cookie, you need to import `Cookie` from FastAPI. You declare it in your function the exact same way you declare a Query or Path parameter.

Here is how you do it using the modern **Annotated** format (which is the recommended way):

```python
from typing import Annotated
from fastapi import Cookie, FastAPI

app = FastAPI()

@app.get("/items/")
async def read_items(ads_id: Annotated[str | None, Cookie()] = None):
    return {"ads_id": ads_id}

```

### Important Details to Remember:

- **You must explicitly use `Cookie()**`: If you forget to add `Cookie()`, FastAPI will automatically assume `ads*id` is a \_Query* parameter instead.
- **Family of tools**: Under the hood, `Cookie` is a "sister" tool to `Path` and `Query`. They all work the same way to grab different parts of a web request.
- **Testing in the Docs UI**: If you go to the automatic API docs (`/docs`), you will see your cookie parameter listed. However, if you type a value and click "Execute", **it will show an error**. This is normal! Browsers have strict security rules that prevent the documentation's JavaScript from easily sending cookies.

---

## 2. Grouping Cookies with Pydantic Models

_(Note: This feature is supported in FastAPI version 0.115.0 and above)._

If your app requires several related cookies, writing them out one by one can get messy. Instead, you can group them cleanly using a **Pydantic model**.

This allows you to re-use the model in multiple places and validate all your cookies at once.

### Example: A Cookie Model & Forbidding Extra Cookies

Sometimes, you might want to strictly control which cookies your API accepts. You can tell your Pydantic model to **forbid** any extra, unlisted cookies using `model_config`.

```python
from typing import Annotated
from fastapi import Cookie, FastAPI
from pydantic import BaseModel

app = FastAPI()

# 1. Define your model
class Cookies(BaseModel):
    # This line tells FastAPI to reject any cookie not listed below
    model_config = {"extra": "forbid"}

    session_id: str
    fatebook_tracker: str | None = None
    googall_tracker: str | None = None

# 2. Use the model in your route
@app.get("/items/")
async def read_items(cookies: Annotated[Cookies, Cookie()]):
    return cookies

```

### How this works:

FastAPI will automatically look at the incoming request, extract `session_id`, `fatebook_tracker`, and `googall_tracker` from the cookies, and hand them to you neatly packed inside your `Cookies` model.

**What happens if they send an extra cookie?**
Because we added `model_config = {"extra": "forbid"}`, if a client tries to send an unlisted cookie (for example, a cookie named `santa_tracker` with the value `good-list-please`), FastAPI will instantly reject the request and return this error:

```json
{
  "detail": [
    {
      "type": "extra_forbidden",
      "loc": ["cookie", "santa_tracker"],
      "msg": "Extra inputs are not permitted",
      "input": "good-list-please"
    }
  ]
}
```

---

## 3. How to Test This in Postman

**Important Note:** Because these are _Cookies_, **they do not go into the JSON "Body" tab** in Postman! Browsers and APIs send cookies in the HTTP **Headers**, not in the JSON payload.

If you paste a JSON object into the Body tab, FastAPI will ignore it because it is specifically looking for cookies.

Here is exactly how to test the Pydantic model example (from Step 2) in Postman:

1. Open Postman and create a new **GET** request.
2. Enter your URL: `http://localhost:8000/items/`
3. Go to the **Headers** tab (next to Params and Body).
4. Add a new row with the following:

- **Key:** `Cookie`
- **Value:** Paste the exact string below:

```text
session_id=12345abcd; fatebook_tracker=user_987;

```

5. Click **Send**.

**Expected JSON Response:**
FastAPI will read the header, build your Pydantic model, and return this JSON:

```json
{
  "session_id": "12345abcd",
  "fatebook_tracker": "user_987",
  "googall_tracker": null
}
```

_(To test the error handling, simply add `; santa_tracker=good-list-please` to the end of your Cookie string in Postman and hit Send again!)_

---

### Summary

- Use `Cookie()` to grab individual cookies so FastAPI doesn't confuse them with Query parameters.
- Use **Pydantic models** to neatly group multiple cookies together and easily control exactly what data your API accepts.
- When testing, always remember that cookies are sent via **Headers**, not the JSON request body!
