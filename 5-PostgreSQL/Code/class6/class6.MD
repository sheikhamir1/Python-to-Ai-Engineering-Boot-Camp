# PostgreSQL `SELECT DISTINCT`, `WHERE`, and `ORDER BY`

These are **three basic SQL clauses** used almost every time you query a database.

---

# 1. PostgreSQL `SELECT DISTINCT`

## What is `DISTINCT`?

Normally, `SELECT` returns **every value** from a column, including duplicates.

`DISTINCT` removes duplicate values and shows **only unique values**.

### Syntax

```sql
SELECT DISTINCT column_name
FROM table_name;
```

---

## Example Table: `customers`

| customer_id | customer_name | country    |
| ----------- | ------------- | ---------- |
| 1           | Ali           | India      |
| 2           | Ahmed         | Pakistan   |
| 3           | Sara          | India      |
| 4           | John          | USA        |
| 5           | David         | USA        |
| 6           | Fatima        | Bangladesh |

---

## Without `DISTINCT`

```sql
SELECT country
FROM customers;
```

### Output

| country    |
| ---------- |
| India      |
| Pakistan   |
| India      |
| USA        |
| USA        |
| Bangladesh |

Notice:

- India appears twice
- USA appears twice

Every row is returned.

---

## With `DISTINCT`

```sql
SELECT DISTINCT country
FROM customers;
```

### Output

| country    |
| ---------- |
| India      |
| Pakistan   |
| USA        |
| Bangladesh |

Duplicate countries are removed.

Only unique values remain.

---

## Why use `DISTINCT`?

Suppose you only want to know:

- Which countries have customers?
- Which departments exist?
- Which cities are available?

You don't care how many customers there are.

You only want the unique values.

---

# How `DISTINCT` Works

Suppose PostgreSQL sees

```
India
Pakistan
India
USA
USA
Bangladesh
```

It compares every value.

Duplicate values are ignored.

Final result:

```
India
Pakistan
USA
Bangladesh
```

---

# `DISTINCT` with Multiple Columns

You can write

```sql
SELECT DISTINCT country, city
FROM customers;
```

Now PostgreSQL checks the **combination** of both columns.

Example

| Country | City     |
| ------- | -------- |
| India   | Delhi    |
| India   | Delhi    |
| India   | Mumbai   |
| USA     | New York |

Result

| Country | City     |
| ------- | -------- |
| India   | Delhi    |
| India   | Mumbai   |
| USA     | New York |

Only duplicate **pairs** are removed.

---

# `COUNT(DISTINCT column)`

Sometimes you don't want the values.

You only want to know **how many unique values exist**.

Syntax

```sql
SELECT COUNT(DISTINCT column_name)
FROM table_name;
```

---

Example

```sql
SELECT COUNT(DISTINCT country)
FROM customers;
```

Suppose countries are

```
India
Pakistan
India
USA
USA
Bangladesh
```

Unique countries

```
India
Pakistan
USA
Bangladesh
```

There are **4**.

Output

| count |
| ----- |
| 4     |

---

# Summary of `DISTINCT`

| Query                                     | Meaning                                   |
| ----------------------------------------- | ----------------------------------------- |
| `SELECT country FROM customers;`          | Shows every country (duplicates included) |
| `SELECT DISTINCT country FROM customers;` | Shows only unique countries               |
| `SELECT COUNT(DISTINCT country)`          | Counts unique countries                   |

---

# 2. PostgreSQL `WHERE`

## What is `WHERE`?

The `WHERE` clause filters rows.

It tells PostgreSQL:

> "Return only the rows that satisfy this condition."

Without `WHERE`, PostgreSQL returns **all rows**.

---

## Syntax

```sql
SELECT columns
FROM table_name
WHERE condition;
```

---

## Example Table

| customer_id | customer_name | city   |
| ----------- | ------------- | ------ |
| 1           | Ali           | London |
| 2           | Ahmed         | Paris  |
| 3           | Sara          | London |
| 4           | David         | Berlin |

---

## Without `WHERE`

```sql
SELECT *
FROM customers;
```

Output

All rows are returned.

---

## With `WHERE`

```sql
SELECT *
FROM customers
WHERE city = 'London';
```

Output

| customer_id | customer_name | city   |
| ----------- | ------------- | ------ |
| 1           | Ali           | London |
| 3           | Sara          | London |

Only London customers are returned.

---

# Understanding the Condition

```sql
WHERE city = 'London'
```

This means

```
Is city equal to London?
```

If **Yes** → return the row.

If **No** → skip the row.

---

# Text Values

Text values must be inside **single quotes**.

Correct

```sql
WHERE city = 'London'
```

Wrong

```sql
WHERE city = London
```

This causes an error because PostgreSQL thinks `London` is a column name.

---

# Numeric Values

Numbers should **not** be enclosed in quotes.

Correct

```sql
WHERE customer_id = 19;
```

Although this also works

```sql
WHERE customer_id = '19';
```

It is considered good practice to write numbers without quotes.

---

# Greater Than (`>`)

The `>` operator means:

```
greater than
```

Example

```sql
SELECT *
FROM customers
WHERE customer_id > 80;
```

Suppose IDs are

```
45
67
81
95
102
```

Output

```
81
95
102
```

---

# Common Comparison Operators

| Operator     | Meaning                  |
| ------------ | ------------------------ |
| `=`          | Equal to                 |
| `>`          | Greater than             |
| `<`          | Less than                |
| `>=`         | Greater than or equal to |
| `<=`         | Less than or equal to    |
| `<>` or `!=` | Not equal                |

Example

```sql
WHERE price >= 100
```

means

```
price is at least 100
```

---

# Summary of `WHERE`

| Query                  | Meaning             |
| ---------------------- | ------------------- |
| `WHERE city='London'`  | Only London rows    |
| `WHERE customer_id=19` | Only ID 19          |
| `WHERE customer_id>80` | IDs greater than 80 |

---

# 3. PostgreSQL `ORDER BY`

## What is `ORDER BY`?

`ORDER BY` sorts the result of a query.

Without `ORDER BY`, PostgreSQL does **not guarantee** any particular order of rows.

---

## Syntax

```sql
SELECT columns
FROM table_name
ORDER BY column_name;
```

---

## Example Table

| product_id | product_name | price |
| ---------- | ------------ | ----- |
| 1          | Laptop       | 900   |
| 2          | Mouse        | 20    |
| 3          | Keyboard     | 40    |
| 4          | Phone        | 700   |

---

## Ascending Order (Default)

```sql
SELECT *
FROM products
ORDER BY price;
```

Output

| product_name | price |
| ------------ | ----- |
| Mouse        | 20    |
| Keyboard     | 40    |
| Phone        | 700   |
| Laptop       | 900   |

Smallest → Largest.

`ASC` (ascending) is the default.

The following query is equivalent:

```sql
SELECT *
FROM products
ORDER BY price ASC;
```

---

# Descending Order (`DESC`)

To sort from largest to smallest:

```sql
SELECT *
FROM products
ORDER BY price DESC;
```

Output

| product_name | price |
| ------------ | ----- |
| Laptop       | 900   |
| Phone        | 700   |
| Keyboard     | 40    |
| Mouse        | 20    |

Largest → Smallest.

---

# Sorting Text Alphabetically

Example

```sql
SELECT *
FROM products
ORDER BY product_name;
```

Output

| product_name |
| ------------ |
| Keyboard     |
| Laptop       |
| Mouse        |
| Phone        |

A → Z.

---

# Reverse Alphabetical Order

```sql
SELECT *
FROM products
ORDER BY product_name DESC;
```

Output

| product_name |
| ------------ |
| Phone        |
| Mouse        |
| Laptop       |
| Keyboard     |

Z → A.

---

# How `ORDER BY` Works

Suppose PostgreSQL receives

```
900
20
40
700
```

With

```sql
ORDER BY price;
```

It sorts them into

```
20
40
700
900
```

With

```sql
ORDER BY price DESC;
```

It sorts them into

```
900
700
40
20
```

---

# Combining `WHERE` and `ORDER BY`

You can filter first, then sort the remaining rows.

Example

```sql
SELECT *
FROM products
WHERE price > 100
ORDER BY price DESC;
```

**Execution order:**

1. `FROM products` → Read the table.
2. `WHERE price > 100` → Keep only products costing more than 100.
3. `ORDER BY price DESC` → Sort the remaining rows from highest price to lowest.
4. `SELECT *` → Display the final result.

---

# Combining `DISTINCT` and `ORDER BY`

Example

```sql
SELECT DISTINCT country
FROM customers
ORDER BY country;
```

**Execution:**

1. Read all countries.
2. Remove duplicates (`DISTINCT`).
3. Sort the unique countries alphabetically (`ORDER BY`).

Output:

| country    |
| ---------- |
| Bangladesh |
| India      |
| Pakistan   |
| USA        |

---

# Final Summary

| Clause                   | Purpose                            | Example                                          |
| ------------------------ | ---------------------------------- | ------------------------------------------------ |
| `SELECT DISTINCT`        | Returns only unique values         | `SELECT DISTINCT country FROM customers;`        |
| `COUNT(DISTINCT column)` | Counts unique values               | `SELECT COUNT(DISTINCT country) FROM customers;` |
| `WHERE`                  | Filters rows based on a condition  | `WHERE city = 'London'`                          |
| `ORDER BY`               | Sorts rows                         | `ORDER BY price`                                 |
| `DESC`                   | Sorts in descending order          | `ORDER BY price DESC`                            |
| `ASC`                    | Sorts in ascending order (default) | `ORDER BY price ASC`                             |

## Typical Query Flow

```sql
SELECT DISTINCT column_name
FROM table_name
WHERE condition
ORDER BY column_name DESC;
```

**Execution order inside PostgreSQL:**

1. `FROM` → Read the table.
2. `WHERE` → Filter rows.
3. `SELECT` → Choose the requested column(s).
4. `DISTINCT` → Remove duplicate values (if used).
5. `ORDER BY` → Sort the final result.
