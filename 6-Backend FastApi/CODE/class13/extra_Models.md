# Extra Model

This lesson is all about **managing data shapes**. When building an API, the data you _receive_, the data you _save_, and the data you _send back_ are often slightly different.

Here is how FastAPI helps you handle that securely and cleanly.

## 1. Why One Model Isn't Enough

Imagine you are building an app with users. You might think you just need one `User` model, but you actually need a few different "costumes" for that user depending on what your app is doing:

- **The Input (`UserIn`):** When a user signs up, they send a plaintext password.
- **The Database (`UserInDB`):** When you save the user to your database, you must **never** save the plaintext password. You swap it for a scrambled "hashed" password.
- **The Output (`UserOut`):** When someone requests a user's profile, you must **never** send the password (plaintext or hashed) back to them.

Because of this, FastAPI encourages you to create multiple Pydantic models for the same entity so you don't accidentally leak sensitive data.

---

## 2. Moving Data Between Models (`model_dump` and `**`)

If you have multiple models, how do you pass data from one to another without typing out every single field?

FastAPI relies on two neat Python tricks:

1. **`.model_dump()`:** This takes a Pydantic model and turns it into a plain Python dictionary.
2. **The `**` (Unpacking) Operator:\*\* This takes a dictionary and "unpacks" all of its keys and values into a new model.

**Example:**
Let's say you have an input model, and you want to turn it into a database model while adding a hashed password.

```python
# 1. Turn the input model into a plain dictionary
user_dict = user_in.model_dump()

# 2. "Unpack" that dictionary into the Database model, and add the hashed password
user_in_db = UserInDB(**user_dict, hashed_password="my_secure_hash")

```

---

## 3. Keep Your Code Clean (Inheritance)

If you create `UserIn`, `UserOut`, and `UserInDB`, you will end up typing `username: str` and `email: str` over and over again. This is bad practice because if you ever need to change something, you have to change it in three different places.

**The Solution:** Create a "Base" model with the common fields, and let the other models inherit from it.

```python
class UserBase(BaseModel):
    username: str
    email: str

# Inherits username and email, just adds password
class UserIn(UserBase):
    password: str

# Inherits username and email, adds nothing else (safe for output!)
class UserOut(UserBase):
    pass

```

This dramatically reduces code duplication and prevents bugs.

---

## 4. Flexible Responses

Sometimes your API needs to return data that doesn't perfectly fit into one specific model. FastAPI lets you define flexible responses in your `@app.get()` decorator:

- **Either / Or (Union):** If an endpoint might return a Car model _or_ a Plane model, you can use the `|` symbol (or `Union` in older Python versions):
  `response_model=PlaneItem | CarItem`
- **Lists:** If you are returning a list of items rather than just one, just wrap your model in a standard Python list:
  `response_model=list[Item]`
- **Dictionaries:** If you are returning random keys and values and don't want to build a whole Pydantic model for it, you can just tell FastAPI to expect a dictionary (e.g., a dictionary where the keys are strings and the values are decimals):
  `response_model=dict[str, float]`
