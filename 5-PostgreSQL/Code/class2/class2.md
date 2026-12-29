# PostgreSQL Create Table, Insert Data, Select Data, Add Column, and Update

---

# Where This Topic Fits

```text
PostgreSQL
│
├── Create Database
├── Create Table          ← We start here
│
├── Insert Data           ← Put data into table
│
├── Select Data           ← Read data
│
├── Alter Table
│   └── Add Column
│
└── Update Data           ← Modify existing data
```

Today we are learning the complete lifecycle of a table:

1. Create a table
2. Insert data
3. Read data
4. Modify the table structure
5. Update existing data

---

# Step 1 — Create a Table

Before storing any data, PostgreSQL needs to know **what kind of data** you want to store.

Think of a table like an Excel spreadsheet.

Example:

| Brand  | Model   | Year |
| ------ | ------- | ---- |
| Ford   | Mustang | 1964 |
| Toyota | Celica  | 1975 |

Currently this spreadsheet does not exist.

We create it using **CREATE TABLE**.

---

## Syntax

```sql
CREATE TABLE table_name (
    column_name datatype,
    column_name datatype
);
```

General format:

```text
CREATE TABLE
      │
      ▼
Table Name
      │
      ▼
Columns
      │
      ▼
Data Types
```

---

# Creating the cars Table

```sql
CREATE TABLE cars (
    brand VARCHAR(255),
    model VARCHAR(255),
    year INT
);
```

---

# Breaking It Down

## CREATE TABLE

```sql
CREATE TABLE
```

This tells PostgreSQL

> Create a new table.

---

## cars

```sql
CREATE TABLE cars
```

This is the table name.

Our database will now contain a table called

```text
cars
```

---

## Parentheses ()

Everything inside the parentheses defines the table.

```sql
(
    ...
)
```

Inside we define columns.

---

# Column 1

```sql
brand VARCHAR(255)
```

This creates a column named

```text
brand
```

Example values

```text
Ford
BMW
Toyota
Volvo
```

---

## VARCHAR(255)

VARCHAR means

> Variable Character String

It stores text.

The number

```text
255
```

means

> Maximum 255 characters.

Example

```text
Toyota
```

Length = 7

Perfectly valid.

---

## Why 255?

It is simply a maximum limit.

If someone tries storing

```text
500 characters
```

PostgreSQL will reject it because the limit is 255.

It doesn't reserve 255 characters in memory.

It simply sets the maximum allowed length.

---

# Column 2

```sql
model VARCHAR(255)
```

Stores the model name.

Example

```text
Mustang
Supra
M1
```

Again,

VARCHAR means text.

---

# Column 3

```sql
year INT
```

INT means

> Integer

An integer is a whole number.

Examples

```text
1964
1978
2025
```

Not allowed

```text
1964.5
```

because INT stores only whole numbers.

---

# Table Structure After Creation

```text
cars
│
├── brand   → VARCHAR(255)
├── model   → VARCHAR(255)
└── year    → INT
```

Notice

The table exists,

but there is **no data** inside yet.

---

# Running the Command

Execute

```sql
CREATE TABLE cars (
    brand VARCHAR(255),
    model VARCHAR(255),
    year INT
);
```

If successful

PostgreSQL returns

```text
CREATE TABLE
```

This means

> Table created successfully.

---

# Viewing the Empty Table

Use

```sql
SELECT * FROM cars;
```

Output

```text
 brand | model | year
-------+-------+------
(0 rows)
```

---

## What Does (0 rows) Mean?

The table exists.

But it contains no records.

Think of an empty Excel sheet.

Columns exist.

Rows do not.

---

# Step 2 — Insert Data

Now let's put data into the table.

SQL uses

```sql
INSERT INTO
```

---

# Syntax

```sql
INSERT INTO table_name (columns)
VALUES (values);
```

---

# Example

```sql
INSERT INTO cars (brand, model, year)
VALUES ('Ford', 'Mustang', 1964);
```

---

# Breaking It Down

## INSERT INTO

```sql
INSERT INTO
```

Means

> Add new data into a table.

---

## cars

```sql
INSERT INTO cars
```

The table receiving the data.

---

## Column List

```sql
(brand, model, year)
```

These are the columns we're filling.

Order matters.

---

## VALUES

```sql
VALUES
```

Specifies the actual data.

---

## Row

```sql
('Ford', 'Mustang', 1964)
```

This is **one complete row**.

Mapping:

| Column | Value   |
| ------ | ------- |
| brand  | Ford    |
| model  | Mustang |
| year   | 1964    |

---

# Why Are Strings Inside Quotes?

```sql
'Ford'
```

Quotes indicate

> This is text.

Without quotes

```sql
Ford
```

PostgreSQL thinks

> Ford is a column or variable.

and throws an error.

---

# Why Is 1964 Not in Quotes?

```sql
1964
```

Because it is a number.

Numbers don't require quotes.

Although

```sql
'1964'
```

also works because PostgreSQL can convert it.

Still,

best practice is

```sql
1964
```

---

# Result

After execution

```text
INSERT 0 1
```

Meaning

```text
1 row inserted.
```

Ignore the first zero for now.

---

# View the Table

```sql
SELECT * FROM cars;
```

Output

| brand | model   | year |
| ----- | ------- | ---- |
| Ford  | Mustang | 1964 |

Now the table contains one row.

---

# Insert Multiple Rows

Instead of writing INSERT four times,

SQL allows multiple rows together.

```sql
INSERT INTO cars (brand, model, year)
VALUES
('Volvo','P1800',1968),
('BMW','M1',1978),
('Toyota','Celica',1975);
```

Notice

Each row is separated by

```text
,
```

The last row ends with

```text
;
```

---

# Result

```text
INSERT 0 3
```

Meaning

Three rows were added.

---

# Table Now

| Brand  | Model   | Year |
| ------ | ------- | ---- |
| Ford   | Mustang | 1964 |
| Volvo  | P1800   | 1968 |
| BMW    | M1      | 1978 |
| Toyota | Celica  | 1975 |

---

# Step 3 — Select Data

Once data exists,

we need to retrieve it.

SQL uses

```sql
SELECT
```

---

# Select Specific Columns

```sql
SELECT brand, year
FROM cars;
```

---

## How It Works

```text
SELECT
   │
   ▼
Which columns?
```

Here

```sql
brand
year
```

Only these columns are returned.

Example output

| brand | year |
| ----- | ---- |
| Ford  | 1964 |
| BMW   | 1978 |

The model column is ignored.

---

# Select All Columns

Instead of writing every column,

use

```sql
*
```

```sql
SELECT * FROM cars;
```

---

## What Does \* Mean?

The asterisk means

> Everything

Equivalent to writing

```sql
SELECT brand, model, year
FROM cars;
```

---

# Step 4 — Add a New Column

Suppose later we realize

We also need to store

```text
Color
```

Instead of deleting the table,

we modify it.

SQL uses

```sql
ALTER TABLE
```

---

# ALTER TABLE

"Alter" means

> Change something that already exists.

---

# Syntax

```sql
ALTER TABLE table_name
ADD column datatype;
```

---

# Example

```sql
ALTER TABLE cars
ADD color VARCHAR(255);
```

---

# Breaking It Down

```sql
ALTER TABLE
```

Modify an existing table.

---

```sql
cars
```

Modify this table.

---

```sql
ADD
```

Add something new.

---

```sql
color
```

The new column.

---

```sql
VARCHAR(255)
```

The new column stores text.

---

# Result

```text
ALTER TABLE
```

Meaning

The table structure changed successfully.

---

# New Structure

```text
cars
│
├── brand
├── model
├── year
└── color
```

---

# Existing Rows

Old rows now look like

| Brand | Model   | Year | Color |
| ----- | ------- | ---- | ----- |
| Ford  | Mustang | 1964 | NULL  |
| BMW   | M1      | 1978 | NULL  |

Since we never entered colors,

their value is

```text
NULL
```

meaning

"No value yet."

---

# Step 5 — Update Data

Suppose

The Volvo is red.

We update it.

SQL uses

```sql
UPDATE
```

---

# Syntax

```sql
UPDATE table
SET column=value
WHERE condition;
```

---

# Example

```sql
UPDATE cars
SET color='red'
WHERE brand='Volvo';
```

---

# Breaking It Down

## UPDATE

```sql
UPDATE cars
```

Means

Modify data in this table.

---

## SET

```sql
SET color='red'
```

Assign a new value.

---

## WHERE

```sql
WHERE brand='Volvo'
```

Very important.

This tells PostgreSQL

Only update rows whose brand is Volvo.

---

# Result

```text
UPDATE 1
```

Meaning

One row changed.

---

# Table After Update

| Brand  | Model   | Year | Color |
| ------ | ------- | ---- | ----- |
| Ford   | Mustang | 1964 | NULL  |
| Volvo  | P1800   | 1968 | Red   |
| BMW    | M1      | 1978 | NULL  |
| Toyota | Celica  | 1975 | NULL  |

---

# Why WHERE Is Critical

Suppose you write

```sql
UPDATE cars
SET color='red';
```

There is **no WHERE clause**.

PostgreSQL updates **every row**.

Result

| Brand  | Color |
| ------ | ----- |
| Ford   | Red   |
| Volvo  | Red   |
| BMW    | Red   |
| Toyota | Red   |

Everything changed.

This is one of the most common mistakes beginners make.

---

# Update Multiple Columns

You can update more than one column.

Separate assignments with commas.

```sql
UPDATE cars
SET color='white',
    year=1970
WHERE brand='Toyota';
```

---

# What Happens?

Toyota row changes.

Before

| Brand  | Year | Color |
| ------ | ---- | ----- |
| Toyota | 1975 | NULL  |

After

| Brand  | Year | Color |
| ------ | ---- | ----- |
| Toyota | 1970 | White |

Only the Toyota row is modified because of the `WHERE` clause.

---

# Complete Flow

```text
CREATE TABLE
      │
      ▼
Empty Table
      │
      ▼
INSERT INTO
      │
      ▼
Table with Data
      │
      ▼
SELECT
      │
      ▼
Read Data
      │
      ▼
ALTER TABLE
      │
      ▼
New Column Added
      │
      ▼
UPDATE
      │
      ▼
Existing Data Modified
```

# Summary

| SQL Command           | Purpose                                                    |
| --------------------- | ---------------------------------------------------------- |
| `CREATE TABLE`        | Creates a new table                                        |
| `INSERT INTO`         | Inserts new rows                                           |
| `SELECT`              | Retrieves data                                             |
| `SELECT *`            | Retrieves all columns                                      |
| `ALTER TABLE ... ADD` | Adds a new column                                          |
| `UPDATE`              | Modifies existing data                                     |
| `SET`                 | Specifies new values during an update                      |
| `WHERE`               | Limits which rows are updated (or selected, deleted, etc.) |
| `VARCHAR(255)`        | Stores text up to 255 characters                           |
| `INT`                 | Stores whole numbers                                       |
| `*`                   | Means "all columns" in a `SELECT` statement                |
