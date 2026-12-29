# PostgreSQL JOINS (INNER, LEFT, RIGHT, FULL & CROSS JOIN)

## PostgreSQL JOINS

---

# What is a JOIN?

A **JOIN** is used to **combine data from two or more tables** based on a related column.

Instead of storing everything in one table, databases keep related information in separate tables. `JOIN` allows you to retrieve that related data together.

---

## Why Do We Need JOIN?

Suppose we have two tables.

### products

| product_id | product_name   | category_id |
| ---------- | -------------- | ----------- |
| 33         | Geitost        | 4           |
| 34         | Sasquatch Ale  | 1           |
| 35         | Steeleye Stout | 1           |
| 36         | Inlagd Sill    | 8           |

### categories

| category_id | category_name  |
| ----------- | -------------- |
| 1           | Beverages      |
| 2           | Condiments     |
| 3           | Confections    |
| 4           | Dairy Products |
| 8           | Seafood        |

Notice that both tables have a common column:

```text
category_id
```

This column creates a **relationship** between the two tables.

---

## How JOIN Works

PostgreSQL compares the related column from both tables.

Example:

```text
products.category_id
        =
categories.category_id
```

If the values match, PostgreSQL combines those rows.

Example:

```text
products
---------------------
Geitost
category_id = 4

categories
---------------------
4 -> Dairy Products
```

Result

```text
Geitost -> Dairy Products
```

---

## Syntax

```sql
SELECT column1, column2
FROM table1
JOIN table2
ON table1.common_column = table2.common_column;
```

### Explanation

- `SELECT` → Columns to display.
- `FROM` → First table.
- `JOIN` → Second table.
- `ON` → Condition that tells PostgreSQL how the tables are related.

---

## Example

```sql
SELECT product_id,
       product_name,
       category_name
FROM products
INNER JOIN categories
ON products.category_id = categories.category_id;
```

---

### Step-by-step

**Step 1**

Read every row from `products`.

↓

**Step 2**

Look at its `category_id`.

↓

**Step 3**

Search the same `category_id` inside `categories`.

↓

**Step 4**

If found, combine both rows.

---

Result

| product_id | product_name   | category_name  |
| ---------- | -------------- | -------------- |
| 33         | Geitost        | Dairy Products |
| 34         | Sasquatch Ale  | Beverages      |
| 35         | Steeleye Stout | Beverages      |
| 36         | Inlagd Sill    | Seafood        |

---

# Types of JOIN

PostgreSQL supports five main joins.

| Join       | Returns                                                              |
| ---------- | -------------------------------------------------------------------- |
| INNER JOIN | Only matching rows from both tables                                  |
| LEFT JOIN  | All rows from left table + matching rows from right table            |
| RIGHT JOIN | All rows from right table + matching rows from left table            |
| FULL JOIN  | All rows from both tables                                            |
| CROSS JOIN | Every row from first table combined with every row from second table |

---

# PostgreSQL INNER JOIN

---

## What is INNER JOIN?

`INNER JOIN` returns **only the rows that have matching values in both tables.**

If there is **no match**, that row is ignored.

---

Suppose

### testproducts

| product | category_id |
| ------- | ----------- |
| Cake    | 3           |
| Cheese  | 4           |
| Salmon  | 8           |
| Pizza   | 13          |

### categories

| category_id | category_name  |
| ----------- | -------------- |
| 3           | Confections    |
| 4           | Dairy Products |
| 5           | Grains         |
| 8           | Seafood        |

Notice

```text
13
```

does not exist in `categories`.

---

## Query

```sql
SELECT testproduct_id,
       product_name,
       category_name
FROM testproducts
INNER JOIN categories
ON testproducts.category_id = categories.category_id;
```

---

### How it Works

PostgreSQL checks every product.

```text
Cake
category_id = 3
```

Exists?

Yes

Return it.

↓

```text
Cheese
category_id = 4
```

Exists?

Yes

Return it.

↓

```text
Pizza
category_id = 13
```

Exists?

No

Ignore it.

---

Result

| Product | Category       |
| ------- | -------------- |
| Cake    | Confections    |
| Cheese  | Dairy Products |
| Salmon  | Seafood        |

Pizza is **not returned** because there is no matching category.

---

## Important Note

```sql
JOIN
```

and

```sql
INNER JOIN
```

are exactly the same.

When you write

```sql
JOIN
```

PostgreSQL automatically treats it as

```sql
INNER JOIN
```

---

# PostgreSQL LEFT JOIN

---

## What is LEFT JOIN?

`LEFT JOIN` returns

- **Every row from the left table**
- Matching rows from the right table

If no match exists, PostgreSQL fills the right-side columns with **NULL**.

---

### Left Table

```text
FROM testproducts
```

### Right Table

```text
LEFT JOIN categories
```

So,

```text
testproducts
```

is the left table.

---

## Query

```sql
SELECT testproduct_id,
       product_name,
       category_name
FROM testproducts
LEFT JOIN categories
ON testproducts.category_id = categories.category_id;
```

---

### How it Works

Product

```text
Cake
```

Match found

↓

Show category.

---

Product

```text
Pizza
category_id = 13
```

No category exists.

↓

Still return the product.

Category becomes

```text
NULL
```

---

Result

| Product | Category       |
| ------- | -------------- |
| Cake    | Confections    |
| Cheese  | Dairy Products |
| Pizza   | NULL           |

Notice

Pizza is still included because LEFT JOIN always returns every row from the left table.

---

## Important Note

```sql
LEFT JOIN
```

and

```sql
LEFT OUTER JOIN
```

mean exactly the same thing.

---

# PostgreSQL RIGHT JOIN

---

## What is RIGHT JOIN?

`RIGHT JOIN` returns

- Every row from the **right table**
- Matching rows from the left table

If there is no match, left-side columns become **NULL**.

---

### Left Table

```text
testproducts
```

### Right Table

```text
categories
```

Every category will appear.

---

## Query

```sql
SELECT testproduct_id,
       product_name,
       category_name
FROM testproducts
RIGHT JOIN categories
ON testproducts.category_id = categories.category_id;
```

---

### How it Works

Category

```text
Seafood
```

Has matching product

↓

Show both.

---

Category

```text
Beverages
```

No product belongs to it.

↓

Still return it.

Product columns become

```text
NULL
```

---

Result

| Product | Category       |
| ------- | -------------- |
| Cake    | Confections    |
| Cheese  | Dairy Products |
| NULL    | Beverages      |
| NULL    | Meat/Poultry   |

Every category appears.

---

## Important Note

```sql
RIGHT JOIN
```

and

```sql
RIGHT OUTER JOIN
```

are identical.

---

# PostgreSQL FULL JOIN

---

## What is FULL JOIN?

`FULL JOIN` returns

- Every row from the left table
- Every row from the right table

Matching rows are combined.

Rows without matches receive **NULL** on the opposite side.

---

## Query

```sql
SELECT testproduct_id,
       product_name,
       category_name
FROM testproducts
FULL JOIN categories
ON testproducts.category_id = categories.category_id;
```

---

### How it Works

Matching product

↓

Combine both.

---

Unmatched product

↓

Category becomes NULL.

---

Unmatched category

↓

Product becomes NULL.

---

Result

| Product | Category       |
| ------- | -------------- |
| Cake    | Confections    |
| Cheese  | Dairy Products |
| Pizza   | NULL           |
| NULL    | Beverages      |
| NULL    | Produce        |

Everything from both tables is returned.

---

## Important Note

```sql
FULL JOIN
```

and

```sql
FULL OUTER JOIN
```

mean the same thing.

---

# PostgreSQL CROSS JOIN

---

## What is CROSS JOIN?

`CROSS JOIN` combines **every row of the first table with every row of the second table.**

It **does not need an `ON` condition.**

---

Suppose

### Products

| Product |
| ------- |
| Cake    |
| Pizza   |

### Categories

| Category |
| -------- |
| Food     |
| Drinks   |
| Dessert  |

---

## Query

```sql
SELECT product_name,
       category_name
FROM testproducts
CROSS JOIN categories;
```

---

### Result

```text
Cake  -> Food
Cake  -> Drinks
Cake  -> Dessert

Pizza -> Food
Pizza -> Drinks
Pizza -> Dessert
```

Every product is paired with every category.

---

## Number of Rows

Formula

```text
Rows Returned =
Rows in First Table
×
Rows in Second Table
```

Example

```text
10 Products
8 Categories
```

Result

```text
10 × 8 = 80 rows
```

---

## Important Note

`CROSS JOIN` can generate a **very large result set**.

Example

```text
100 rows × 500 rows
```

Result

```text
50,000 rows
```

So use it carefully.

---

# Difference Between All JOINs

| JOIN Type  | Matching Rows      | Unmatched Left Rows | Unmatched Right Rows |
| ---------- | ------------------ | ------------------- | -------------------- |
| INNER JOIN | ✅ Yes             | ❌ No               | ❌ No                |
| LEFT JOIN  | ✅ Yes             | ✅ Yes              | ❌ No                |
| RIGHT JOIN | ✅ Yes             | ❌ No               | ✅ Yes               |
| FULL JOIN  | ✅ Yes             | ✅ Yes              | ✅ Yes               |
| CROSS JOIN | No matching needed | Every row           | Every row            |

---

# Summary

| JOIN                  | Purpose                                                                                       |
| --------------------- | --------------------------------------------------------------------------------------------- |
| `JOIN` / `INNER JOIN` | Returns only matching rows from both tables.                                                  |
| `LEFT JOIN`           | Returns all rows from the left table and matching rows from the right table.                  |
| `RIGHT JOIN`          | Returns all rows from the right table and matching rows from the left table.                  |
| `FULL JOIN`           | Returns all rows from both tables; unmatched values become `NULL`.                            |
| `CROSS JOIN`          | Combines every row of the first table with every row of the second table (Cartesian product). |
