# Extra Data Types

Welcome back, class! Up to this point, we have been building our APIs using common Python data types like `int`, `float`, `str`, and `bool`.

But real-world applications often require more complex data structures, like timestamps or unique identifiers. The great news is that FastAPI supports these complex types out of the box. Even when you use them, you still get all the amazing FastAPI features you are used to: great editor support, automatic data conversion (both incoming and outgoing), strict data validation, and automatic API documentation.

Here is a breakdown of the additional complex data types you can use and how FastAPI translates them when communicating over the web:

| Python Data Type         | How it is represented in Requests/Responses                                                             | Example Format                           |
| ------------------------ | ------------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| **`UUID`**               | Treated as a standard `str`.                                                                            | `"123e4567-e89b-12d3-a456-426614174000"` |
| **`datetime.datetime`**  | Converted to a `str` in ISO 8601 format.                                                                | `"2008-09-15T15:53:00+05:00"`            |
| **`datetime.date`**      | Converted to a `str` in ISO 8601 format.                                                                | `"2008-09-15"`                           |
| **`datetime.time`**      | Converted to a `str` in ISO 8601 format.                                                                | `"14:23:55.003"`                         |
| **`datetime.timedelta`** | Converted to a `float` representing total seconds.                                                      | `3600.0` (for 1 hour)                    |
| **`frozenset`**          | Reads an incoming list, removes duplicates, and creates a `set`. Converts back to a list for responses. | `[1, 2, 3]`                              |
| **`bytes`**              | Treated as a `str` (marked as "binary" format in the schema).                                           | `"b'hello'"`                             |
| **`Decimal`**            | Handled exactly like a standard `float`.                                                                | `35.4`                                   |

_(Note: Pydantic supports even more data types, but these are the most common ones you will encounter)._

---

## Example in Action

Let's look at a practical example. Here, we are taking in a UUID via the URL path, and taking in several date and time parameters in the JSON request body using `Annotated` and `Body()`.

```python
from datetime import datetime, time, timedelta
from typing import Annotated
from uuid import UUID

from fastapi import Body, FastAPI

app = FastAPI()

@app.put("/items/{item_id}")
async def read_items(
    item_id: UUID,
    start_datetime: Annotated[datetime, Body()],
    end_datetime: Annotated[datetime, Body()],
    process_after: Annotated[timedelta, Body()],
    repeat_at: Annotated[time | None, Body()] = None,
):
    # Because FastAPI converted the incoming strings to native Python objects,
    # we can do standard date math right away!
    start_process = start_datetime + process_after
    duration = end_datetime - start_process

    return {
        "item_id": item_id,
        "start_datetime": start_datetime,
        "end_datetime": end_datetime,
        "process_after": process_after,
        "repeat_at": repeat_at,
        "start_process": start_process,
        "duration": duration,
    }

```

### The Key Takeaway

Notice what happens inside the function: `start_process = start_datetime + process_after`.

Because you declared the types in your function arguments, FastAPI automatically took the plain text strings from the user's JSON request and converted them into real, native Python `datetime` and `timedelta` objects. You don't have to write any messy string-parsing logic yourself—you can immediately start doing standard date manipulations!
