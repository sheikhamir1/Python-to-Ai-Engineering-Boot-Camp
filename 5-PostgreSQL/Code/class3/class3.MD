# PostgreSQL DROP COLUMN, DELETE, TRUNCATE, DROP TABLE, and Database Management

---

# Where This Topic Fits

```text
PostgreSQL
│
├── Database
│   ├── Create Database
│   ├── Connect Database
│   ├── Rename Database
│   ├── Delete Database
│   └── Show Databases
│
└── Table
    ├── Create Table
    ├── Insert Data
    ├── Select Data
    ├── Add Column
    ├── Update Data
    ├── Drop Column     ← Today
    ├── Delete Rows     ← Today
    ├── Truncate Table  ← Today
    └── Drop Table      ← Today
```

Today we are learning the difference between **removing a column**, **removing rows**, **emptying a table**, **deleting a table**, and **deleting an entire database**.

---

# Understanding the Difference

These operations are often confused by beginners.

Imagine this table.

| Brand | Model   | Year | Color |
| ----- | ------- | ---- | ----- |
| Ford  | Mustang | 1964 | Blue  |
| Volvo | P1800   | 1968 | Red   |
| BMW   | M1      | 1978 | Black |

Different SQL commands remove different things.

```text
Database
│
└── Table (cars)
      │
      ├── Columns
      │     ├── Brand
      │     ├── Model
      │     ├── Year
      │     └── Color
      │
      └── Rows
            ├── Ford
            ├── Volvo
            └── BMW
```

---

# 1. DROP COLUMN

## What is DROP COLUMN?

Sometimes you no longer need a column.

Example:

Suppose your application no longer stores car colors.

Instead of creating a new table, remove only that column.

SQL uses

```sql
DROP COLUMN
```

---

# Syntax

```sql
ALTER TABLE table_name
DROP COLUMN column_name;
```

---

# Example

```sql
ALTER TABLE cars
DROP COLUMN color;
```

---

# Breaking It Down

## ALTER TABLE

```sql
ALTER TABLE
```

Means

> Modify an existing table.

---

## cars

```sql
ALTER TABLE cars
```

This is the table being modified.

---

## DROP COLUMN

```sql
DROP COLUMN
```

Means

> Remove a column permanently.

---

## color

```sql
DROP COLUMN color;
```

Remove the **color** column.

---

# Before

| Brand | Model   | Year | Color |
| ----- | ------- | ---- | ----- |
| Ford  | Mustang | 1964 | Blue  |
| BMW   | M1      | 1978 | Black |

---

# After

| Brand | Model   | Year |
| ----- | ------- | ---- |
| Ford  | Mustang | 1964 |
| BMW   | M1      | 1978 |

The **entire color column disappears**, including all of its data.

---

# Result

```text
ALTER TABLE
```

Means

> Table structure successfully changed.

---

# View the Table

```sql
SELECT * FROM cars;
```

Now the **color** column is gone.

---

# DROP COLUMN vs UPDATE

People often confuse these.

## UPDATE

Changes values.

Example

```sql
UPDATE cars
SET color='Red';
```

The column still exists.

---

## DROP COLUMN

Removes the column completely.

Example

```sql
ALTER TABLE cars
DROP COLUMN color;
```

The column no longer exists.

---

# 2. DELETE Statement

## What is DELETE?

DELETE removes **rows (records)** from a table.

It **does not remove the table**.

---

# Syntax

```sql
DELETE FROM table_name
WHERE condition;
```

---

# Example

```sql
DELETE FROM cars
WHERE brand='Volvo';
```

---

# Breaking It Down

## DELETE FROM

```sql
DELETE FROM cars
```

Means

> Delete rows from the cars table.

---

## WHERE

```sql
WHERE brand='Volvo'
```

Only rows matching this condition are removed.

---

# Before

| Brand | Model   |
| ----- | ------- |
| Ford  | Mustang |
| Volvo | P1800   |
| BMW   | M1      |

---

# After

| Brand | Model   |
| ----- | ------- |
| Ford  | Mustang |
| BMW   | M1      |

Only Volvo was deleted.

---

# Result

```text
DELETE 1
```

Means

One row was deleted.

---

# Why WHERE is Important

Suppose you accidentally write

```sql
DELETE FROM cars;
```

There is **no WHERE clause**.

Every row is removed.

---

# Before

| Brand |
| ----- |
| Ford  |
| Volvo |
| BMW   |

---

# After

| Brand |
| ----- |

```
(0 rows)
```

The table still exists,

but it is empty.

---

# Result

```text
DELETE 3
```

Means

Three rows were deleted.

---

# DELETE Does NOT Remove the Table

Even after

```sql
DELETE FROM cars;
```

This still works

```sql
SELECT * FROM cars;
```

Output

```text
(0 rows)
```

The table is still present.

Only its data is gone.

---

# 3. TRUNCATE TABLE

## What is TRUNCATE?

TRUNCATE removes **every row** from a table.

---

# Syntax

```sql
TRUNCATE TABLE table_name;
```

---

# Example

```sql
TRUNCATE TABLE cars;
```

---

# Before

| Brand  |
| ------ |
| Ford   |
| BMW    |
| Toyota |

---

# After

```
(0 rows)
```

Every row is deleted.

---

# Result

```text
TRUNCATE TABLE
```

---

# DELETE vs TRUNCATE

They look similar because both can empty a table.

But they are different.

| DELETE                            | TRUNCATE                       |
| --------------------------------- | ------------------------------ |
| Removes selected rows or all rows | Removes all rows only          |
| Can use `WHERE`                   | Cannot use `WHERE`             |
| Deletes row by row                | Clears the whole table at once |
| Slower on very large tables       | Usually much faster            |

---

## Example

Delete only BMW

```sql
DELETE FROM cars
WHERE brand='BMW';
```

Possible.

---

This is **not allowed**

```sql
TRUNCATE TABLE cars
WHERE brand='BMW';
```

TRUNCATE cannot filter rows.

It always empties the whole table.

---

# 4. DROP TABLE

## What is DROP TABLE?

DROP TABLE removes

- the table
- its columns
- its rows

Everything disappears.

---

# Syntax

```sql
DROP TABLE table_name;
```

---

# Example

```sql
DROP TABLE cars;
```

---

# Before

```text
Database
│
└── cars
      ├── Brand
      ├── Model
      └── Year
```

---

# After

```text
Database
```

The table no longer exists.

---

# Result

```text
DROP TABLE
```

---

# What Happens Next?

Suppose you try

```sql
SELECT * FROM cars;
```

PostgreSQL replies

```text
ERROR:
relation "cars" does not exist
```

Meaning

> There is no table called **cars** anymore.

---

# DROP TABLE vs DELETE

This is very important.

## DELETE

```sql
DELETE FROM cars;
```

Removes data.

Table remains.

---

## DROP TABLE

```sql
DROP TABLE cars;
```

Removes the entire table.

---

# Comparison

| Operation  | Table Exists? | Data Exists? |
| ---------- | ------------- | ------------ |
| DELETE     | ✅ Yes        | ❌ Deleted   |
| TRUNCATE   | ✅ Yes        | ❌ Deleted   |
| DROP TABLE | ❌ No         | ❌ Deleted   |

---

# PostgreSQL Databases

Until now we've been working with **tables**.

Remember the hierarchy.

```text
PostgreSQL Server
        │
        ▼
Database
        │
        ▼
Tables
        │
        ▼
Rows
```

A server can contain many databases.

Each database can contain many tables.

---

# 1. Connect to PostgreSQL

Open the terminal.

Run

```bash
psql -U postgres
```

---

## Breaking It Down

### psql

The PostgreSQL command-line program.

---

### -U

Means

> User

---

### postgres

The username.

So this command means

> Start psql and log in as the user **postgres**.

---

# Connect to a Specific Database

```bash
psql -U postgres -d mydb
```

---

## What is -d?

`-d` means

> Database

This command says

> Connect as user **postgres** to the database **mydb**.

---

# 2. Show All Databases

SQL way

```sql
SELECT datname
FROM pg_database;
```

---

## Explanation

### pg_database

This is a **system catalog** maintained by PostgreSQL.

It stores information about every database on the server.

---

### datname

Means

Database Name.

---

Example output

| datname    |
| ---------- |
| postgres   |
| student_db |
| college_db |

---

# psql Shortcut

Instead of SQL,

type

```sql
\l
```

or

```sql
\list
```

These are **psql meta-commands**, not SQL commands.

They are shortcuts provided by the `psql` program.

---

# 3. Create a Database

Syntax

```sql
CREATE DATABASE database_name;
```

---

Example

```sql
CREATE DATABASE student_db;
```

---

Result

A new database named

```text
student_db
```

is created.

Initially,

it contains no user-created tables.

---

# 4. Connect to Another Database

Inside psql

```sql
\c student_db
```

or

```sql
\connect student_db
```

---

What happens?

You disconnect from the current database and connect to **student_db**.

After connecting, the prompt changes to show the new database name.

---

# 5. Rename a Database

```sql
ALTER DATABASE student_db
RENAME TO college_db;
```

---

Before

```text
student_db
```

---

After

```text
college_db
```

Only the name changes.

The tables and data remain the same.

---

# 6. Drop a Database

```sql
DROP DATABASE college_db;
```

---

What gets deleted?

Everything inside that database.

```text
college_db
│
├── Students
├── Teachers
├── Courses
└── Results
```

After execution

None of these exist anymore because the database itself has been removed.

⚠️ This action permanently deletes the database and all of its tables and data.

---

# 7. Show Current Database

```sql
SELECT current_database();
```

---

Output

```text
 current_database
------------------
 student_db
```

This tells you which database you are currently connected to.

---

# Difference Between Database and Table

Many beginners confuse these two.

Think of it like folders and files.

```text
PostgreSQL Server
│
├── student_db      ← Database
│      ├── students ← Table
│      ├── teachers ← Table
│      └── courses  ← Table
│
└── company_db
       ├── employees
       └── salaries
```

A **database** contains multiple **tables**.

A **table** contains multiple **rows**.

---

# Complete Removal Hierarchy

```text
Database
│
└── cars Table
      │
      ├── Columns
      │      ├── brand
      │      ├── model
      │      └── year
      │
      └── Rows
             ├── Ford
             ├── BMW
             └── Toyota
```

Commands affect different levels:

| Command          | Removes                                   |
| ---------------- | ----------------------------------------- |
| `DROP COLUMN`    | One column                                |
| `DELETE`         | Selected rows (or all rows if no `WHERE`) |
| `TRUNCATE TABLE` | All rows only                             |
| `DROP TABLE`     | Entire table (columns + rows)             |
| `DROP DATABASE`  | Entire database (all tables and data)     |

# Summary

| Command                        | Purpose                                 |
| ------------------------------ | --------------------------------------- |
| `ALTER TABLE ... DROP COLUMN`  | Remove a column from a table            |
| `DELETE FROM ... WHERE`        | Delete specific rows                    |
| `DELETE FROM table`            | Delete all rows, keep the table         |
| `TRUNCATE TABLE`               | Quickly remove all rows, keep the table |
| `DROP TABLE`                   | Delete an entire table                  |
| `CREATE DATABASE`              | Create a new database                   |
| `\c database_name`             | Connect to a database in `psql`         |
| `ALTER DATABASE ... RENAME TO` | Rename a database                       |
| `DROP DATABASE`                | Delete an entire database               |
| `SELECT current_database();`   | Show the currently connected database   |
| `\l` / `\list`                 | Show all databases in `psql`            |
