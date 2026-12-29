# PostgreSQL Operators - Complete

Before learning operators, you must understand one thing:

> **The `WHERE` clause filters rows.**
>
> Think of it like a filter in Excel. It only shows rows that satisfy a condition.

Example table:

| id  | brand    | model   | year | price |
| --- | -------- | ------- | ---- | ----- |
| 1   | Volvo    | XC90    | 1968 | 5000  |
| 2   | Ford     | Mustang | 1975 | 8000  |
| 3   | Mercedes | C200    | 1980 | 9000  |
| 4   | BMW      | M3      | 1995 | 15000 |
| 5   | Volvo    | NULL    | 1972 | 6000  |

---

# Big Picture

```
SQL
│
├── SELECT
├── FROM
├── WHERE  ← You are here
│      │
│      ├── Comparison Operators
│      ├── Logical Operators
│      ├── Pattern Matching
│      ├── Range Operators
│      └── NULL Operators
├── GROUP BY
├── ORDER BY
└── JOIN
```

Operators are simply **symbols or keywords that compare values**.

---

# 1. Equal To (=)

## Meaning

Checks whether two values are exactly equal.

Syntax

```sql
SELECT * FROM table_name
WHERE column = value;
```

Example

```sql
SELECT *
FROM cars
WHERE brand = 'Volvo';
```

Database checks every row.

| Brand | Result |
| ----- | ------ |
| Volvo | ✅     |
| Ford  | ❌     |
| BMW   | ❌     |
| Volvo | ✅     |

Returned rows:

```
Volvo XC90
Volvo NULL
```

---

## Number Example

```sql
SELECT *
FROM cars
WHERE year = 1975;
```

Only rows where

```
year == 1975
```

---

# 2. Less Than (<)

Meaning:

Return values **smaller than** something.

Example

```sql
SELECT *
FROM cars
WHERE year < 1975;
```

Database checks

```
1968 < 1975 ✅

1975 < 1975 ❌

1980 < 1975 ❌

1995 < 1975 ❌

1972 < 1975 ✅
```

Result

```
1968
1972
```

---

# 3. Greater Than (>)

Opposite of `<`

Example

```sql
SELECT *
FROM cars
WHERE year > 1975;
```

Checks

```
1968 > 1975 ❌

1975 > 1975 ❌

1980 > 1975 ✅

1995 > 1975 ✅
```

Result

```
1980
1995
```

---

# 4. Less Than or Equal (<=)

Means

```
Smaller OR Equal
```

Example

```sql
SELECT *
FROM cars
WHERE year <= 1975;
```

Checks

```
1968 <= 1975 ✅

1975 <= 1975 ✅

1980 <= 1975 ❌

1972 <= 1975 ✅
```

Result

```
1968
1975
1972
```

---

# 5. Greater Than or Equal (>=)

Means

```
Greater OR Equal
```

Example

```sql
SELECT *
FROM cars
WHERE year >= 1975;
```

Result

```
1975
1980
1995
```

Notice

```
1975 is included.
```

because of **equal**.

---

# 6. Not Equal

There are two ways.

```sql
<>
```

or

```sql
!=
```

Both mean

```
NOT EQUAL
```

Example

```sql
SELECT *
FROM cars
WHERE brand <> 'Volvo';
```

or

```sql
SELECT *
FROM cars
WHERE brand != 'Volvo';
```

Checks

```
Volvo ❌

Ford ✅

Mercedes ✅

BMW ✅

Volvo ❌
```

Result

```
Ford
Mercedes
BMW
```

---

# 7. LIKE

Used for **pattern matching**.

Instead of exact value, you search using patterns.

Example

```
Starts with M

Ends with d

Contains ar

Second letter is o
```

LIKE uses **wildcards**.

There are only two important wildcards.

---

## Wildcard 1: %

Meaning

```
Any number of characters

0 characters
1 character
10 characters
100 characters
```

Example

```sql
LIKE 'M%'
```

Means

```
Starts with M
```

Matches

```
M3
Mustang
Mercedes
ModelX
Mountain
```

Doesn't match

```
BMW
Ford
```

---

### Ends with

```sql
LIKE '%d'
```

Matches

```
Ford
```

because it ends in

```
d
```

---

### Contains

```sql
LIKE '%us%'
```

Matches

```
Mustang
```

because

```
us
```

exists somewhere inside.

---

## Wildcard 2: \_

Underscore means

```
Exactly ONE character
```

Example

```sql
LIKE '_3'
```

Matches

```
M3
```

because

```
_
```

matches

```
M
```

and

```
3
```

is fixed.

---

Another example

```sql
LIKE 'C___'
```

Matches

```
C200
```

because

```
C + 3 characters
```

---

## LIKE is Case Sensitive

```sql
LIKE 'M%'
```

Matches

```
Mustang
```

Not

```
mustang
```

because lowercase

```
m
```

is different.

---

# 8. ILIKE

Exactly same as LIKE.

Difference:

```
LIKE
```

is

```
Case Sensitive
```

```
ILIKE
```

is

```
Case Insensitive
```

Example

```sql
WHERE model ILIKE 'm%'
```

Matches

```
Mustang

mustang

M3

m3
```

Everything.

---

# Difference

```
LIKE
```

```
M3 ✅

m3 ❌
```

```
ILIKE
```

```
M3 ✅

m3 ✅
```

---

# 9. AND

Means

```
Both conditions must be TRUE.
```

Example

```sql
SELECT *
FROM cars
WHERE brand='Volvo'
AND year=1968;
```

Checks

Condition 1

```
brand = Volvo
```

Condition 2

```
year = 1968
```

Both must be true.

| Brand | Year | Result |
| ----- | ---- | ------ |
| Volvo | 1968 | ✅     |
| Volvo | 1972 | ❌     |
| Ford  | 1968 | ❌     |

---

Think of AND like this:

```
TRUE AND TRUE = TRUE

TRUE AND FALSE = FALSE

FALSE AND TRUE = FALSE

FALSE AND FALSE = FALSE
```

---

# 10. OR

Means

```
At least one condition is TRUE.
```

Example

```sql
SELECT *
FROM cars
WHERE brand='Volvo'
OR year=1975;
```

Matches

```
Volvo

OR

1975
```

Even if only one is true.

Truth table

```
TRUE OR TRUE = TRUE

TRUE OR FALSE = TRUE

FALSE OR TRUE = TRUE

FALSE OR FALSE = FALSE
```

---

# 11. IN

Instead of writing many ORs.

Without IN

```sql
WHERE brand='Volvo'
OR brand='Ford'
OR brand='BMW'
```

With IN

```sql
WHERE brand IN ('Volvo','Ford','BMW')
```

Much shorter.

Database checks

```
Is brand inside this list?
```

If yes

```
Return row.
```

---

# 12. BETWEEN

Checks if a value lies inside a range.

Example

```sql
WHERE year BETWEEN 1970 AND 1980;
```

This is equivalent to:

```sql
WHERE year >= 1970
AND year <=1980;
```

Notice

```
1970 ✅ included

1980 ✅ included
```

Both ends are included.

Result

```
1972

1975

1980
```

---

# 13. IS NULL

First understand NULL.

NULL means

```
No value

Unknown value

Missing value
```

It is **not**:

```
0

'' (empty string)

False
```

All are different.

Example

| Model   |
| ------- |
| XC90    |
| Mustang |
| NULL    |
| M3      |

Query

```sql
SELECT *
FROM cars
WHERE model IS NULL;
```

Returns

```
NULL
```

row only.

---

## Why Not Use = NULL?

Wrong

```sql
WHERE model = NULL
```

This **never works**.

Always use

```sql
IS NULL
```

or

```sql
IS NOT NULL
```

---

# 14. NOT

NOT reverses a condition.

Think

```
TRUE

↓

NOT

↓

FALSE
```

---

## NOT LIKE

```sql
WHERE brand NOT LIKE 'B%'
```

Means

```
Do NOT start with B.
```

Returns

```
Ford

Volvo

Mercedes
```

Not

```
BMW
```

---

## NOT ILIKE

Case insensitive version.

```sql
WHERE brand NOT ILIKE 'b%'
```

Removes

```
BMW

bmw
```

---

## NOT IN

Example

```sql
WHERE brand NOT IN ('Volvo','Ford')
```

Returns

```
Mercedes

BMW
```

---

## NOT BETWEEN

Example

```sql
WHERE year NOT BETWEEN 1970 AND 1980;
```

Equivalent to

```sql
WHERE year <1970
OR year>1980;
```

Notice

```
1970 ❌

1980 ❌
```

Both are excluded.

Result

```
1968

1995
```

---

## IS NOT NULL

Example

```sql
WHERE model IS NOT NULL;
```

Returns every row except

```
NULL
```

---

# Operator Precedence (Very Important)

SQL follows precedence rules.

1. `NOT`
2. `AND`
3. `OR`

Example:

```sql
WHERE brand = 'Volvo'
OR brand = 'Ford'
AND year > 1970;
```

SQL evaluates:

```sql
brand = 'Volvo'
OR
(brand = 'Ford' AND year > 1970)
```

**If you want a different order, use parentheses.**

```sql
WHERE (brand = 'Volvo' OR brand = 'Ford')
AND year > 1970;
```

This is a common interview question and a frequent source of bugs.

---

# Real-Life Examples

### Cars after 2015

```sql
SELECT *
FROM cars
WHERE year > 2015;
```

---

### Expensive cars

```sql
SELECT *
FROM cars
WHERE price >= 10000;
```

---

### Volvo or BMW

```sql
SELECT *
FROM cars
WHERE brand IN ('Volvo','BMW');
```

---

### Cars whose model starts with M

```sql
SELECT *
FROM cars
WHERE model LIKE 'M%';
```

---

### Cars with a model value

```sql
SELECT *
FROM cars
WHERE model IS NOT NULL;
```

---

# Summary Table

| Operator      | Meaning                          | Example                             |
| ------------- | -------------------------------- | ----------------------------------- |
| `=`           | Equal to                         | `brand = 'Volvo'`                   |
| `<`           | Less than                        | `year < 1975`                       |
| `>`           | Greater than                     | `year > 1975`                       |
| `<=`          | Less than or equal               | `year <= 1975`                      |
| `>=`          | Greater than or equal            | `year >= 1975`                      |
| `<>`          | Not equal                        | `brand <> 'Ford'`                   |
| `!=`          | Not equal (alternative)          | `brand != 'Ford'`                   |
| `LIKE`        | Pattern match (case-sensitive)   | `model LIKE 'M%'`                   |
| `ILIKE`       | Pattern match (case-insensitive) | `model ILIKE 'm%'`                  |
| `AND`         | All conditions must be true      | `brand='Volvo' AND year=1968`       |
| `OR`          | Any one condition can be true    | `brand='Volvo' OR year=1975`        |
| `IN`          | Match any value in a list        | `brand IN ('Volvo','BMW')`          |
| `BETWEEN`     | Inclusive range                  | `year BETWEEN 1970 AND 1980`        |
| `IS NULL`     | Value is missing (`NULL`)        | `model IS NULL`                     |
| `IS NOT NULL` | Value is not `NULL`              | `model IS NOT NULL`                 |
| `NOT`         | Reverses a condition             | `NOT LIKE`, `NOT IN`, `NOT BETWEEN` |

## Key Points to Remember

- `WHERE` filters rows.
- `=` checks exact equality.
- `<`, `>`, `<=`, `>=` compare numeric or comparable values.
- `<>` and `!=` both mean "not equal."
- `%` = zero or more characters; `_` = exactly one character.
- `LIKE` is case-sensitive; `ILIKE` is case-insensitive (PostgreSQL-specific).
- `IN` is a shorter alternative to multiple `OR` conditions.
- `BETWEEN` **includes** both endpoints.
- Never use `= NULL`; always use `IS NULL` or `IS NOT NULL`.
- `NOT` reverses a condition.
- Operator precedence is **`NOT` → `AND` → `OR`**; use parentheses to make your intent explicit.
