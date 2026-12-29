# PostgreSQL + `psql` Cheat Sheet

## 1. Connect to PostgreSQL

### Connect as `postgres`

```bash
psql -U postgres
```

### Connect to a specific database

```bash
psql -U postgres -d mydb
```

---

# 2. `psql` Variables

### Create a variable

```psql
\set c '\\! cls'
```

### Show all variables

```psql
\set
```

### Show one variable

```psql
\echo :c
```

### Execute a variable

```psql
:c
```

### Update a variable

```psql
\set c '! dir'
```

### Delete a variable

```psql
\unset c
```

---

# 3. Database Management

## List databases

### `psql`

```psql
\l
```

```psql
\list
```

### SQL

```sql
SELECT datname
FROM pg_database;
```

---

## Create a database

```sql
CREATE DATABASE mydb;
```

Example:

```sql
CREATE DATABASE student_db;
```

---

## Connect to a database

```psql
\c student_db
```

```psql
\connect student_db
```

---

## Show current database

```sql
SELECT current_database();
```

---

## Rename a database

```sql
ALTER DATABASE student_db
RENAME TO college_db;
```

---

## Drop a database

```sql
DROP DATABASE college_db;
```

---

# 4. Table Management

## Create a table

```sql
CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    age INT,
    course VARCHAR(50)
);
```

---

## List tables

```psql
\dt
```

---

## Describe a table

```psql
\d students
```

---

## Rename a table

```sql
ALTER TABLE students
RENAME TO learners;
```

---

## Add a column

```sql
ALTER TABLE students
ADD email VARCHAR(100);
```

---

## Remove a column

```sql
ALTER TABLE students
DROP COLUMN email;
```

---

## Change column type

```sql
ALTER TABLE students
ALTER COLUMN age TYPE BIGINT;
```

---

## Drop a table

```sql
DROP TABLE students;
```

---

# 5. CRUD Operations

## C — Create / Insert

### Insert one row

```sql
INSERT INTO students (name, age, course)
VALUES ('Ahmed', 21, 'MCA');
```

### Insert multiple rows

```sql
INSERT INTO students (name, age, course)
VALUES
    ('Ali', 20, 'MCA'),
    ('Fatima', 22, 'BCA');
```

---

# 6. R — Read / Select

### Select all rows

```sql
SELECT *
FROM students;
```

### Select specific columns

```sql
SELECT name, age
FROM students;
```

### Select with a condition

```sql
SELECT *
FROM students
WHERE age > 20;
```

---

# 7. U — Update

### Update one column

```sql
UPDATE students
SET age = 23
WHERE id = 1;
```

### Update multiple columns

```sql
UPDATE students
SET
    age = 22,
    course = 'MSc'
WHERE id = 2;
```

---

# 8. D — Delete

### Delete one row

```sql
DELETE FROM students
WHERE id = 1;
```

### Delete all rows

```sql
DELETE FROM students;
```

---

# 9. Delete vs Truncate

## DELETE

Removes rows from a table.

```sql
DELETE FROM students;
```

## TRUNCATE

Removes all rows from a table.

```sql
TRUNCATE TABLE students;
```

---

# 10. Drop Table

Removes the table itself.

```sql
DROP TABLE students;
```

---

# 11. Common `psql` Commands

| Command                  | Description           |
| ------------------------ | --------------------- |
| `\l`                     | List databases        |
| `\list`                  | List databases        |
| `\c database_name`       | Connect to a database |
| `\connect database_name` | Connect to a database |
| `\dt`                    | List tables           |
| `\d table_name`          | Describe a table      |
| `\set`                   | Show variables        |
| `\echo :variable`        | Display a variable    |
| `\unset variable`        | Delete a variable     |
| `\q`                     | Exit PostgreSQL       |

---

# 12. Database CRUD

| Operation       | Command                                       |
| --------------- | --------------------------------------------- |
| Create          | `CREATE DATABASE mydb;`                       |
| Read            | `\l`                                          |
| Read            | `SELECT datname FROM pg_database;`            |
| Update / Rename | `ALTER DATABASE old_name RENAME TO new_name;` |
| Delete          | `DROP DATABASE mydb;`                         |

---

# 13. Table CRUD

| Operation    | Command                        |
| ------------ | ------------------------------ |
| Create       | `CREATE TABLE ...`             |
| Read         | `SELECT ...`                   |
| Update       | `UPDATE ... SET ... WHERE ...` |
| Delete rows  | `DELETE FROM ... WHERE ...`    |
| Delete table | `DROP TABLE ...`               |

---

# 14. PostgreSQL Backup & Restore

## Backup database

```bash
pg_dump -U postgres -d student_db > student_db.sql
```

## Restore SQL dump

```bash
psql -U postgres -d student_db < student_db.sql
```

---

# 15. Exit `psql`

```psql
\q
```
