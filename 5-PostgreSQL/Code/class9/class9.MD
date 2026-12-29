# PostgreSQL UNION, GROUP BY, HAVING, EXISTS, ANY, ALL & CASE Expression

---

# PostgreSQL UNION Operator

---

# What is UNION?

The `UNION` operator is used to **combine the results of two or more SELECT queries into one result set.**

Instead of displaying results separately, `UNION` merges them into a single output.

---

## Rules for Using UNION

For `UNION` to work, all queries must follow these rules:

1. They must return the **same number of columns**.
2. The columns must have **compatible (same or similar) data types**.
3. The columns must be in the **same order**.

If any of these rules are not followed, PostgreSQL returns an error.

---

## Syntax

```sql
SELECT column1, column2
FROM table1

UNION

SELECT column1, column2
FROM table2;
```

---

## Example

```sql
SELECT product_id, product_name
FROM products

UNION

SELECT testproduct_id, product_name
FROM testproducts
ORDER BY product_id;
```

---

### Step-by-step

First Query

```text
products
----------
1  Pen
2  Book
```

Second Query

```text
testproducts
-------------
3  Pencil
4  Eraser
```

`UNION` combines both results.

Result

| product_id | product_name |
| ---------- | ------------ |
| 1          | Pen          |
| 2          | Book         |
| 3          | Pencil       |
| 4          | Eraser       |

---

# UNION vs UNION ALL

---

## UNION

`UNION` automatically **removes duplicate rows**.

Example

First query

```text
1
2
3
```

Second query

```text
3
4
5
```

Query

```sql
SELECT product_id
FROM products

UNION

SELECT testproduct_id
FROM testproducts;
```

Result

```text
1
2
3
4
5
```

Notice

```text
3
```

appears only once.

---

## UNION ALL

`UNION ALL` **keeps duplicate rows.**

Query

```sql
SELECT product_id
FROM products

UNION ALL

SELECT testproduct_id
FROM testproducts;
```

Result

```text
1
2
3
3
4
5
```

The duplicate value remains.

---

## Difference

| UNION                 | UNION ALL        |
| --------------------- | ---------------- |
| Removes duplicates    | Keeps duplicates |
| Slightly slower       | Faster           |
| Returns distinct rows | Returns all rows |

---

# PostgreSQL GROUP BY

---

# What is GROUP BY?

`GROUP BY` groups rows that have the **same value** into one group.

It is mainly used with aggregate functions such as:

- `COUNT()`
- `SUM()`
- `AVG()`
- `MIN()`
- `MAX()`

Instead of calculating one result for the whole table, PostgreSQL calculates one result for each group.

---

## Syntax

```sql
SELECT column_name,
aggregate_function(column_name)
FROM table_name
GROUP BY column_name;
```

---

## Example

Table

| Customer | Country |
| -------- | ------- |
| John     | USA     |
| Alice    | USA     |
| Bob      | India   |
| Tom      | India   |
| Sara     | India   |

Query

```sql
SELECT COUNT(customer_id), country
FROM customers
GROUP BY country;
```

---

### How it Works

Step 1

Group by country

```text
USA
John
Alice
```

↓

Count

```text
2
```

---

Second group

```text
India
Bob
Tom
Sara
```

↓

Count

```text
3
```

---

Result

| Country | Count |
| ------- | ----- |
| USA     | 2     |
| India   | 3     |

---

# GROUP BY with JOIN

You can also group data after joining tables.

Example

```sql
SELECT customers.customer_name,
COUNT(orders.order_id)
FROM orders
LEFT JOIN customers
ON orders.customer_id = customers.customer_id
GROUP BY customer_name;
```

Meaning

- Join orders with customers.
- Group by customer.
- Count how many orders each customer has.

---

# PostgreSQL HAVING

---

# What is HAVING?

`HAVING` is used to **filter groups after GROUP BY.**

`WHERE` filters rows **before grouping**.

`HAVING` filters groups **after grouping.**

---

## Why HAVING Exists

This is **not allowed**

```sql
SELECT COUNT(customer_id), country
FROM customers
WHERE COUNT(customer_id) > 5;
```

Reason

`WHERE` cannot use aggregate functions like:

- COUNT()
- SUM()
- AVG()
- MIN()
- MAX()

Instead, use `HAVING`.

---

## Syntax

```sql
SELECT column_name,
COUNT(*)
FROM table_name
GROUP BY column_name
HAVING COUNT(*) > value;
```

---

## Example

```sql
SELECT COUNT(customer_id),
country
FROM customers
GROUP BY country
HAVING COUNT(customer_id) > 5;
```

Meaning

- Group customers by country.
- Count customers.
- Show only countries having more than 5 customers.

---

## Example with SUM()

```sql
SELECT order_id,
SUM(order_details.quantity * products.price)
FROM order_details
LEFT JOIN products
ON products.product_id = order_details.product_id
GROUP BY order_id
HAVING SUM(order_details.quantity * products.price) > 400;
```

Meaning

- Calculate total price for every order.
- Show only orders whose total price is greater than 400.

---

## Difference Between WHERE and HAVING

| WHERE                          | HAVING                      |
| ------------------------------ | --------------------------- |
| Filters rows                   | Filters groups              |
| Before GROUP BY                | After GROUP BY              |
| Cannot use aggregate functions | Can use aggregate functions |

---

# PostgreSQL EXISTS

---

# What is EXISTS?

`EXISTS` checks whether a **subquery returns at least one row.**

If the subquery returns one or more rows,

```text
TRUE
```

Otherwise

```text
FALSE
```

---

## Syntax

```sql
SELECT columns
FROM table
WHERE EXISTS
(
SELECT ...
);
```

---

## Example

```sql
SELECT customer_name
FROM customers
WHERE EXISTS
(
SELECT order_id
FROM orders
WHERE customer_id = customers.customer_id
);
```

---

### Step-by-step

Customer

```text
John
```

Subquery checks

```text
Does John have any orders?
```

Yes

↓

Return John.

---

Customer

```text
David
```

Subquery checks

```text
Any orders?
```

No

↓

Do not return David.

---

# NOT EXISTS

`NOT EXISTS` returns rows where the subquery returns **no records**.

Example

```sql
SELECT customer_name
FROM customers
WHERE NOT EXISTS
(
SELECT order_id
FROM orders
WHERE customer_id = customers.customer_id
);
```

Meaning

Return customers who have **never placed an order.**

---

# PostgreSQL ANY Operator

---

# What is ANY?

`ANY` compares one value with **multiple values returned by a subquery.**

The condition becomes TRUE if **at least one** value matches.

Think of it as

```text
One match is enough.
```

---

## Syntax

```sql
SELECT columns
FROM table
WHERE value operator ANY
(
SELECT ...
);
```

---

## Example

```sql
SELECT product_name
FROM products
WHERE product_id = ANY
(
SELECT product_id
FROM order_details
WHERE quantity > 120
);
```

---

### How it Works

Subquery returns

```text
3
8
10
```

Main query checks

```text
Is product_id equal to 3?

OR

Is it equal to 8?

OR

Is it equal to 10?
```

If **any one** matches,

Return the product.

---

# PostgreSQL ALL Operator

---

# What is ALL?

`ALL` compares one value with **every value returned by a subquery.**

The condition becomes TRUE **only if every comparison is TRUE.**

Think of it as

```text
Every value must satisfy the condition.
```

---

## Syntax

```sql
SELECT columns
FROM table
WHERE value operator ALL
(
SELECT ...
);
```

---

## Example

```sql
SELECT product_name
FROM products
WHERE product_id = ALL
(
SELECT product_id
FROM order_details
WHERE quantity > 10
);
```

---

### How it Works

Suppose the subquery returns

```text
3
5
8
```

PostgreSQL checks

```text
product_id = 3

AND

product_id = 5

AND

product_id = 8
```

A single value cannot equal all three different values at the same time.

Therefore,

Result

```text
FALSE
```

Usually no rows are returned in this example.

---

## Difference Between ANY and ALL

| ANY                          | ALL                    |
| ---------------------------- | ---------------------- |
| One matching value is enough | Every value must match |
| Similar to OR                | Similar to AND         |

---

# PostgreSQL CASE Expression

---

# What is CASE?

`CASE` works like an **IF...ELSE** statement.

It checks conditions one by one.

When the **first TRUE condition** is found,

PostgreSQL returns that result and stops checking the remaining conditions.

---

## Syntax

```sql
SELECT
CASE
WHEN condition1 THEN result1
WHEN condition2 THEN result2
ELSE result3
END
FROM table;
```

---

## Example

```sql
SELECT product_name,

CASE
WHEN price < 10 THEN 'Low price product'

WHEN price > 50 THEN 'High price product'

ELSE 'Normal product'

END

FROM products;
```

---

### Step-by-step

Price

```text
8
```

Condition

```text
price < 10
```

TRUE

↓

Return

```text
Low price product
```

---

Price

```text
70
```

First condition

FALSE

↓

Second condition

TRUE

↓

Return

```text
High price product
```

---

Price

```text
25
```

Both conditions

FALSE

↓

Return

```text
Normal product
```

---

## CASE with Alias

By default, PostgreSQL names the column

```text
case
```

You can rename it using `AS`.

```sql
SELECT product_name,

CASE
WHEN price < 10 THEN 'Low price product'
WHEN price > 50 THEN 'High price product'
ELSE 'Normal product'
END AS "price category"

FROM products;
```

Result

| product_name | price category     |
| ------------ | ------------------ |
| Pen          | Low price product  |
| Laptop       | High price product |
| Book         | Normal product     |

---

# Summary

| Topic        | Purpose                                                      |
| ------------ | ------------------------------------------------------------ |
| `UNION`      | Combines results of multiple queries and removes duplicates. |
| `UNION ALL`  | Combines results and keeps duplicates.                       |
| `GROUP BY`   | Groups rows with the same values for aggregate calculations. |
| `HAVING`     | Filters grouped results using aggregate functions.           |
| `EXISTS`     | Returns `TRUE` if the subquery returns at least one row.     |
| `NOT EXISTS` | Returns rows where the subquery returns no rows.             |
| `ANY`        | Condition is `TRUE` if at least one subquery value matches.  |
| `ALL`        | Condition is `TRUE` only if every subquery value matches.    |
| `CASE`       | Implements IF...ELSE logic inside SQL queries.               |
