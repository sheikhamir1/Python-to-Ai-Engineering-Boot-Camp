# `SERIAL NOT NULL PRIMARY KEY` in PostgreSQL

This is commonly used in **PostgreSQL** when creating a table.

Example:

```sql
CREATE TABLE users (
    id SERIAL NOT NULL PRIMARY KEY,
    name VARCHAR(100)
);
```

Let's understand **each part separately**, then see how they work together.

---

## 1. `SERIAL`

`SERIAL` is used for an **automatically increasing integer ID**.

```sql
id SERIAL
```

When you insert rows:

```sql
INSERT INTO users (name) VALUES ('Rahul');
INSERT INTO users (name) VALUES ('Amit');
INSERT INTO users (name) VALUES ('Priya');
```

PostgreSQL automatically generates:

|  id | name  |
| --: | ----- |
|   1 | Rahul |
|   2 | Amit  |
|   3 | Priya |

You don't have to provide the `id`.

### Why does it increase?

PostgreSQL uses a **sequence** behind the scenes to generate the next number.

Conceptually:

```text
1 → 2 → 3 → 4 → 5 → ...
```

So:

```sql
SERIAL
```

basically means:

> "Create an integer column whose value can be automatically generated from a sequence."

### Important

`SERIAL` is **PostgreSQL-specific syntax**. It is not standard SQL.

Modern PostgreSQL also supports:

```sql
GENERATED ALWAYS AS IDENTITY
```

But if you're learning PostgreSQL and see `SERIAL`, understand it as the older/common auto-increment approach.

---

# 2. `NOT NULL`

```sql
id NOT NULL
```

means:

> This column cannot contain `NULL`.

For example:

```sql
name VARCHAR(100) NOT NULL
```

means this is invalid:

```sql
INSERT INTO users (name) VALUES (NULL);
```

Because `name` is not allowed to be `NULL`.

### What is `NULL`?

`NULL` means:

> No value / unknown value.

It is **not** the same as:

```text
0
```

and not the same as:

```text
''
```

For example:

```text
0   → actual numeric value
''  → empty string
NULL → no value
```

---

# 3. `PRIMARY KEY`

```sql
id PRIMARY KEY
```

means that `id` is the **unique identifier for each row**.

For example:

|  id | name  |
| --: | ----- |
|   1 | Rahul |
|   2 | Amit  |
|   3 | Priya |

You can identify a particular user using their `id`.

```sql
SELECT *
FROM users
WHERE id = 2;
```

Result:

```text
2 | Amit
```

---

## What rules does `PRIMARY KEY` enforce?

A primary key has two important properties:

### Rule 1: It cannot be `NULL`

This:

```sql
id PRIMARY KEY
```

already implies that `id` cannot be `NULL`.

So technically, writing:

```sql
id SERIAL NOT NULL PRIMARY KEY
```

is somewhat redundant because `PRIMARY KEY` already makes the column `NOT NULL`.

### Rule 2: It must be unique

You cannot have:

```text
id | name
---+------
1  | Rahul
1  | Amit
```

because two rows cannot have the same primary-key value.

---

# 4. Putting everything together

Now:

```sql
id SERIAL NOT NULL PRIMARY KEY
```

means:

```text
SERIAL
↓
Automatically generate integer values

NOT NULL
↓
The value cannot be NULL

PRIMARY KEY
↓
The value uniquely identifies each row
and cannot be duplicated
```

So the overall meaning is:

> **Create an automatically generated integer column that uniquely identifies every row and cannot be NULL.**

---

# 5. Complete example

```sql
CREATE TABLE users (
    id SERIAL NOT NULL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255)
);
```

Now insert users:

```sql
INSERT INTO users (name, email)
VALUES ('Rahul', 'rahul@gmail.com');
```

You don't provide `id`.

PostgreSQL generates it:

```text
id | name  | email
---+-------+-----------------
1  | Rahul | rahul@gmail.com
```

Another:

```sql
INSERT INTO users (name, email)
VALUES ('Amit', 'amit@gmail.com');
```

Now:

```text
id | name  | email
---+-------+-----------------
1  | Rahul | rahul@gmail.com
2  | Amit  | amit@gmail.com
```

Another:

```sql
INSERT INTO users (name, email)
VALUES ('Priya', 'priya@gmail.com');
```

Result:

```text
id | name  | email
---+-------+-----------------
1  | Rahul | rahul@gmail.com
2  | Amit  | amit@gmail.com
3  | Priya | priya@gmail.com
```

---

# 6. Do you have to provide the ID?

Normally, **no**.

Don't do:

```sql
INSERT INTO users (id, name)
VALUES (1, 'Rahul');
```

Instead:

```sql
INSERT INTO users (name)
VALUES ('Rahul');
```

The database generates the ID.

---

# 7. Why use this pattern?

Suppose you have 1 million users.

You need a way to distinguish:

```text
Rahul
Amit
Priya
...
```

Names aren't necessarily unique.

You could have:

```text
Rahul
Rahul
Rahul
```

But IDs can be:

```text
1
2
3
```

Therefore:

```sql
id SERIAL PRIMARY KEY
```

gives every row its own identifier.

---

# 8. Related topic: `UNIQUE`

Don't confuse `PRIMARY KEY` with `UNIQUE`.

You can have:

```sql
email VARCHAR(255) UNIQUE
```

This means two users cannot have the same email.

Example:

```text
id | email
---+----------------
1  | a@gmail.com
2  | b@gmail.com
```

But a table normally has **one primary key**, while it can have **multiple UNIQUE constraints**.

For example:

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE,
    username VARCHAR(50) UNIQUE
);
```

Here:

- `id` → primary identifier
- `email` → must be unique
- `username` → must be unique

---

# 9. `PRIMARY KEY` vs `NOT NULL` vs `UNIQUE`

| Constraint    | Meaning                                |
| ------------- | -------------------------------------- |
| `NOT NULL`    | Value cannot be `NULL`                 |
| `UNIQUE`      | Duplicate values are not allowed       |
| `PRIMARY KEY` | Unique identifier; cannot be `NULL`    |
| `SERIAL`      | Automatically generates integer values |

The important thing is:

```sql
SERIAL
```

**doesn't make a column unique by itself.**

This:

```sql
id SERIAL
```

generates numbers, but `PRIMARY KEY` is what gives the column its key/uniqueness constraint.

---

## Final mental model

Whenever you see:

```sql
id SERIAL NOT NULL PRIMARY KEY
```

read it from left to right:

```text
id
↓
Column name

SERIAL
↓
Automatically generate integer IDs

NOT NULL
↓
ID cannot be NULL

PRIMARY KEY
↓
ID uniquely identifies each row
```

So you can mentally translate it to:

> **"This is the automatically generated unique ID of the row."**
