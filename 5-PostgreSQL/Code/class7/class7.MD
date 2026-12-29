# PostgreSQL Data Limiting, Aggregate Functions, IN Operator & Aliases

## PostgreSQL LIMIT

---

# What is `LIMIT`?

`LIMIT` is used to **restrict the number of rows** returned by a query.

Instead of displaying all rows in a table, you tell PostgreSQL exactly how many rows you want.

### Syntax

```sql
SELECT column_name
FROM table_name
LIMIT number;
```

- `LIMIT` = Maximum number of rows to return.
- `number` = How many rows you want.

---

## Example

Table: `customers`

| customer_id | name  |
| ----------- | ----- |
| 1           | John  |
| 2           | Alice |
| 3           | Bob   |
| ...         | ...   |

Query:

```sql
SELECT * FROM customers
LIMIT 20;
```

### What happens?

- PostgreSQL reads the table.
- It returns **only the first 20 rows**.
- Even if the table has 500 rows, only 20 are shown.

---

## Why use LIMIT?

Common uses:

- Show only a few records
- Preview a table
- Improve performance by avoiding huge outputs
- Pagination (next/previous pages)

Example:

```sql
SELECT *
FROM products
LIMIT 5;
```

Returns only the first 5 products.

---

# PostgreSQL OFFSET

---

## What is OFFSET?

`OFFSET` tells PostgreSQL **how many rows to skip before returning data.**

It is usually used together with `LIMIT`.

### Syntax

```sql
SELECT column_name
FROM table_name
LIMIT number
OFFSET number;
```

---

## Example

```sql
SELECT *
FROM customers
LIMIT 20 OFFSET 40;
```

### Step-by-step

Suppose the table contains 100 rows.

```
Row 1
Row 2
...
Row 40
Row 41
Row 42
...
```

`OFFSET 40`

Means:

- Skip first 40 rows.
- Start from row **41**.

`LIMIT 20`

Means:

- Return only 20 rows.

Returned rows:

```
41
42
43
...
60
```

---

## Important Note

Rows start counting from **0** for `OFFSET`.

```
OFFSET 0  → Starts at row 1
OFFSET 1  → Starts at row 2
OFFSET 2  → Starts at row 3
```

---

## LIMIT + OFFSET Together

```sql
SELECT *
FROM customers
LIMIT 10 OFFSET 20;
```

Meaning:

- Skip first 20 rows.
- Return next 10 rows.

Returned:

```
21
22
23
...
30
```

This is commonly used for pagination.

---

# PostgreSQL MIN() Function

---

## What is MIN()?

`MIN()` returns the **smallest value** in a column.

### Syntax

```sql
SELECT MIN(column_name)
FROM table_name;
```

---

## Example

Table: `products`

| product | price |
| ------- | ----- |
| Pen     | 20    |
| Book    | 80    |
| Bag     | 250   |

Query

```sql
SELECT MIN(price)
FROM products;
```

Result

```
20
```

Because 20 is the smallest price.

---

## Using AS with MIN()

By default, PostgreSQL names the result column:

```
min
```

You can rename it.

```sql
SELECT MIN(price) AS lowest_price
FROM products;
```

Result

| lowest_price |
| ------------ |
| 20           |

`AS` makes the output easier to read.

---

# PostgreSQL MAX() Function

---

## What is MAX()?

`MAX()` returns the **largest value** in a column.

### Syntax

```sql
SELECT MAX(column_name)
FROM table_name;
```

---

## Example

```sql
SELECT MAX(price)
FROM products;
```

Result

```
250
```

Because 250 is the highest price.

---

## Rename the Column

```sql
SELECT MAX(price) AS highest_price
FROM products;
```

Result

| highest_price |
| ------------- |
| 250           |

---

# Difference Between MIN() and MAX()

| Function | Returns        |
| -------- | -------------- |
| `MIN()`  | Smallest value |
| `MAX()`  | Largest value  |

Example

```sql
SELECT
MIN(price),
MAX(price)
FROM products;
```

Result

| min | max |
| --- | --- |
| 20  | 250 |

---

# PostgreSQL COUNT() Function

---

## What is COUNT()?

`COUNT()` counts how many rows match a condition.

### Syntax

```sql
SELECT COUNT(column_name)
FROM table_name;
```

---

## Example

```sql
SELECT COUNT(customer_id)
FROM customers;
```

Suppose there are 91 customers.

Result

```
91
```

---

## Important Note

`COUNT(column_name)` **does not count NULL values.**

Example

| id   |
| ---- |
| 1    |
| 2    |
| NULL |
| 4    |

```sql
SELECT COUNT(id)
FROM table;
```

Result

```
3
```

The NULL value is ignored.

---

## COUNT with WHERE

You can count only rows that satisfy a condition.

Example

```sql
SELECT COUNT(customer_id)
FROM customers
WHERE city = 'London';
```

Meaning:

- Look only at customers from London.
- Count them.

Suppose 12 customers are from London.

Result

```
12
```

---

# PostgreSQL SUM() Function

---

## What is SUM()?

`SUM()` adds together all values in a numeric column.

### Syntax

```sql
SELECT SUM(column_name)
FROM table_name;
```

---

## Example

Table

| quantity |
| -------- |
| 5        |
| 3        |
| 10       |

Query

```sql
SELECT SUM(quantity)
FROM order_details;
```

Calculation

```
5 + 3 + 10 = 18
```

Result

```
18
```

---

## Important Note

`SUM()` ignores NULL values.

Example

| quantity |
| -------- |
| 5        |
| NULL     |
| 10       |

Result

```
15
```

NULL is skipped.

---

# PostgreSQL AVG() Function

---

## What is AVG()?

`AVG()` returns the **average (mean)** of a numeric column.

Formula

```
Average = Total Sum / Number of Values
```

---

## Syntax

```sql
SELECT AVG(column_name)
FROM table_name;
```

---

## Example

Prices

```
10
20
30
```

Query

```sql
SELECT AVG(price)
FROM products;
```

Calculation

```
(10 + 20 + 30) / 3 = 20
```

Result

```
20
```

---

## NULL Values

`AVG()` ignores NULL values.

Example

```
10
20
NULL
```

Average

```
(10 + 20) / 2 = 15
```

---

## Rounding AVG()

Sometimes the average has many decimal places.

Example

```
28.8663636363
```

To round it to 2 decimal places:

```sql
SELECT AVG(price)::NUMERIC(10,2)
FROM products;
```

### What does this mean?

```sql
::NUMERIC
```

Converts the result to a numeric type.

```sql
(10,2)
```

- Total digits = 10
- Digits after decimal = 2

Result

```
28.87
```

---

# PostgreSQL IN Operator

---

## What is IN?

`IN` checks whether a value exists in a list of values.

Instead of writing many `OR` conditions, you can use `IN`.

---

## Without IN

```sql
SELECT *
FROM customers
WHERE country = 'Germany'
OR country = 'France'
OR country = 'UK';
```

---

## With IN

```sql
SELECT *
FROM customers
WHERE country IN ('Germany', 'France', 'UK');
```

Both queries produce the same result.

---

## How IN Works

PostgreSQL checks each row.

Example

```
Germany → Yes
France → Yes
USA → No
UK → Yes
India → No
```

Only matching rows are returned.

---

# NOT IN

---

`NOT IN` returns rows **not** in the given list.

Example

```sql
SELECT *
FROM customers
WHERE country NOT IN ('Germany', 'France', 'UK');
```

Returned:

```
USA
India
Japan
Brazil
...
```

Germany, France, and UK are excluded.

---

# IN (SELECT)

Instead of writing values manually, you can use another query.

Example

```sql
SELECT *
FROM customers
WHERE customer_id IN (
    SELECT customer_id
    FROM orders
);
```

### Step-by-step

Inner query runs first:

```sql
SELECT customer_id
FROM orders;
```

Suppose it returns

```
1
4
6
10
```

Outer query becomes

```sql
SELECT *
FROM customers
WHERE customer_id IN (1,4,6,10);
```

Only those customers are returned.

---

# NOT IN (SELECT)

Example

```sql
SELECT *
FROM customers
WHERE customer_id NOT IN (
    SELECT customer_id
    FROM orders
);
```

Meaning

- Find all customer IDs.
- Remove customers that appear in `orders`.
- Return customers who have **never placed an order**.

---

# PostgreSQL AS (Alias)

---

## What is an Alias?

An alias is a **temporary name** for:

- A column
- A table

It exists **only while the query runs**.

The actual table or column name is **not changed**.

---

## Why Use Aliases?

They make results easier to understand.

Instead of

```
customer_id
```

You can display

```
id
```

---

## Syntax

```sql
SELECT column_name AS alias_name
FROM table_name;
```

---

## Example

```sql
SELECT customer_id AS id
FROM customers;
```

Output

| id  |
| --- |
| 1   |
| 2   |
| 3   |

The original column is still `customer_id`; only the displayed name changes.

---

# AS is Optional

You can omit `AS`.

```sql
SELECT customer_id id
FROM customers;
```

This gives the same result as:

```sql
SELECT customer_id AS id
FROM customers;
```

Using `AS` is recommended because it improves readability.

---

# Concatenating Columns

---

## What is Concatenation?

Concatenation means **joining text together**.

PostgreSQL uses the `||` operator.

### Syntax

```sql
column1 || column2
```

---

## Example

```sql
SELECT product_name || unit AS product
FROM products;
```

Suppose

| product_name | unit     |
| ------------ | -------- |
| Tea          | 10 boxes |

Result

```
Tea10 boxes
```

There is no space because PostgreSQL joins the text exactly as written.

---

## Adding a Space

```sql
SELECT product_name || ' ' || unit AS product
FROM products;
```

Result

```
Tea 10 boxes
```

The string `' '` inserts a space between the two values.

---

# Alias with Spaces

Normally aliases cannot contain spaces.

Wrong:

```sql
SELECT product_name AS My Great Products;
```

This causes an error.

Use double quotes:

```sql
SELECT product_name AS "My Great Products"
FROM products;
```

Output

| My Great Products |
| ----------------- |
| Tea               |
| Coffee            |

Double quotes tell PostgreSQL that the alias is a single name even though it contains spaces.

---

# Summary

| Topic             | Purpose                                                      |     |                                            |
| ----------------- | ------------------------------------------------------------ | --- | ------------------------------------------ |
| `LIMIT`           | Returns only a specified number of rows.                     |     |                                            |
| `OFFSET`          | Skips a specified number of rows before returning results.   |     |                                            |
| `MIN()`           | Returns the smallest value in a column.                      |     |                                            |
| `MAX()`           | Returns the largest value in a column.                       |     |                                            |
| `COUNT()`         | Counts non-`NULL` rows (or rows matching a condition).       |     |                                            |
| `SUM()`           | Adds all numeric values in a column.                         |     |                                            |
| `AVG()`           | Returns the average of numeric values, ignoring `NULL`s.     |     |                                            |
| `IN`              | Checks if a value matches any value in a list.               |     |                                            |
| `NOT IN`          | Excludes rows whose values are in a list.                    |     |                                            |
| `IN (SELECT)`     | Compares values against the result of another query.         |     |                                            |
| `NOT IN (SELECT)` | Returns rows whose values are not in another query's result. |     |                                            |
| `AS`              | Gives a temporary name (alias) to a column or table.         |     |                                            |
| `                 |                                                              | `   | Concatenates (joins) text values together. |
