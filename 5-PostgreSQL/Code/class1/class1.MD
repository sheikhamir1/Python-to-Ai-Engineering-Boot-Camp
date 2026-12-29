# PostgreSQL Introduction

---

# Where This Topic Fits

```
Databases
│
├── Relational Databases (SQL)
│   ├── MySQL
│   ├── PostgreSQL  ← We are learning this
│   ├── SQL Server
│   └── Oracle
│
└── NoSQL Databases
    ├── MongoDB
    ├── Redis
    └── Cassandra
```

Today we are only learning:

- What PostgreSQL is
- A brief history
- How to connect to it
- How to execute SQL commands
- Using SQL Shell (psql)
- Using pgAdmin 4

---

# What is PostgreSQL?

PostgreSQL is a **Database Management System (DBMS).**

A Database Management System is software that stores, organizes, manages, and retrieves data.

Imagine a school.

Instead of keeping student records in notebooks, everything is stored inside a database.

```
Database
│
├── Students
├── Teachers
├── Courses
├── Fees
└── Attendance
```

PostgreSQL is the software responsible for managing all of this data.

---

# PostgreSQL is Free and Open Source

Two important terms:

## Free

You do not need to buy it.

You can install it without paying.

---

## Open Source

Its source code is publicly available.

Anyone can:

- study it
- modify it
- improve it
- contribute to it

This is why PostgreSQL has become one of the world's most trusted databases.

---

# PostgreSQL Supports SQL

SQL means

> Structured Query Language

SQL is the language we use to communicate with databases.

Example:

```sql
SELECT * FROM students;
```

Here SQL asks PostgreSQL:

> "Give me all students."

PostgreSQL understands SQL and executes the command.

---

# PostgreSQL Also Supports JSON

Most databases mainly store data in tables.

Example:

| id  | name | age |
| --- | ---- | --- |
| 1   | Ali  | 20  |

This is relational data.

---

PostgreSQL can also store JSON.

Example

```json
{
  "name": "Ali",
  "age": 20,
  "skills": ["Python", "SQL"]
}
```

This is useful for modern web applications where data is not always perfectly organized into rows and columns.

That is why PostgreSQL supports both:

- Relational (SQL)
- Non-relational (JSON)

---

# PostgreSQL is a Backend Database

Consider a website.

```
User
   │
   ▼
Website
   │
   ▼
Backend
   │
   ▼
PostgreSQL Database
```

Example:

A user logs into Facebook.

The backend checks PostgreSQL:

```
Does this username exist?

Yes.

Is the password correct?

Yes.
```

Then the backend sends the response.

The user never talks directly to PostgreSQL.

The backend does.

---

# Programming Languages Supported

PostgreSQL works with many programming languages.

Examples:

- Python
- Java
- C
- C++
- C#
- Node.js
- Go
- Ruby
- Perl
- Tcl

Example in Python

```python
import psycopg2
```

Example in Node.js

```javascript
const { Client } = require("pg");
```

Different languages use different libraries, but they all communicate with the same PostgreSQL database.

---

# PostgreSQL Supports Most Database Features

PostgreSQL includes features commonly found in professional database systems.

Examples include:

- Tables
- Views
- Indexes
- Transactions
- Stored procedures
- Constraints
- Triggers
- JSON support

This is why PostgreSQL is widely used in production environments.

---

# PostgreSQL History

## Created at Berkeley

PostgreSQL began at

**University of California, Berkeley**

Computer Science Department.

---

## Started in 1986

The project started in

**1986**

Its goal was to build a powerful database capable of handling multiple data types.

---

## Initially UNIX Only

Originally PostgreSQL worked only on UNIX systems.

Today it runs on:

- Windows
- Linux
- macOS

---

# PostgreSQL Get Started

After installing PostgreSQL, you need to connect to the database before you can use it.

There are two main tools:

```
PostgreSQL
│
├── SQL Shell (psql)
└── pgAdmin 4
```

Both are installed automatically with PostgreSQL.

---

# Method 1 — SQL Shell (psql)

## What is SQL Shell?

SQL Shell is a command-line application.

You type SQL commands manually.

Example

```
postgres=#
```

This prompt means:

> PostgreSQL is waiting for your SQL command.

---

# Opening SQL Shell

Open:

```
Start Menu

↓

PostgreSQL

↓

SQL Shell (psql)
```

---

# Step 1 — Server

It asks

```
Server [localhost]:
```

Just press

```
Enter
```

because

```
localhost
```

means

> Connect to the PostgreSQL server running on **your own computer**.

---

# Step 2 — Database

Next it asks

```
Database [postgres]:
```

Again,

press

```
Enter
```

The default database is named

```
postgres
```

---

# Step 3 — Port

Next

```
Port [5432]:
```

Press

```
Enter
```

### What is a Port?

A port is a communication endpoint used by programs.

PostgreSQL listens on port:

```
5432
```

Whenever another application wants to talk to PostgreSQL, it usually connects to port **5432**.

---

# Step 4 — Username

Next

```
Username [postgres]:
```

Press

```
Enter
```

The default administrator account is

```
postgres
```

---

# Step 5 — Password

Enter the password you created during installation.

Example

```
mypassword123
```

Nothing appears while typing the password.

This is normal.

Press

```
Enter
```

---

# Successful Connection

If everything is correct, you'll see something like:

```
psql (15.x)

postgres=#
```

The important part is:

```
postgres=#
```

This prompt means:

> You are now connected to the PostgreSQL database and can execute SQL commands.

---

# Executing SQL Statements

Let's run our first SQL command.

```sql
SELECT version();
```

Type it after

```
postgres=#
```

Like this

```
postgres=# SELECT version();
```

Press

```
Enter
```

You will get output similar to:

```
PostgreSQL 15.2
```

This command simply asks PostgreSQL:

> "What version are you?"

---

# Why the Semicolon (;) is Important

Every SQL statement should end with

```
;
```

Example

```sql
SELECT version();
```

The semicolon tells PostgreSQL:

> "The command is finished. Execute it now."

---

# What Happens Without the Semicolon?

Suppose you type

```sql
SELECT version()
```

and press Enter.

Nothing happens.

Instead you'll see another prompt.

PostgreSQL is waiting because it thinks your SQL statement is incomplete.

---

# Multi-line SQL Statements

SQL commands can span multiple lines.

Example

```sql
SELECT
version();
```

Nothing executes until the final semicolon is entered.

PostgreSQL combines all lines into one SQL statement.

---

# pgAdmin 4

## What is pgAdmin?

pgAdmin is a graphical interface (GUI) for PostgreSQL.

Instead of typing everything in a terminal, you interact using windows, menus, and buttons.

Think of it like this:

```
SQL Shell

↓

Terminal
```

versus

```
pgAdmin

↓

Graphical Application
```

Both perform the same tasks.

The only difference is the interface.

---

# Opening pgAdmin

Open

```
Start Menu

↓

PostgreSQL

↓

pgAdmin 4
```

---

# Master Password

The first time pgAdmin starts, it asks for a **Master Password**.

### What is it for?

The master password protects the passwords that pgAdmin stores for your database connections.

It is **not** the PostgreSQL database password itself.

You choose this password when you first launch pgAdmin.

---

# Connect to the Server

In the left panel:

```
Servers
```

Expand it.

Enter your PostgreSQL password (the one you created during installation) when prompted.

---

# Find the Database

Navigate through:

```
Servers
    ↓
PostgreSQL
    ↓
Databases
    ↓
postgres
```

The default database is called:

```
postgres
```

---

# Open Query Tool

Right-click

```
postgres
```

Choose

```
Query Tool
```

The Query Tool is where you write SQL commands.

---

# Writing SQL

Inside the Query Tool, type:

```sql
SELECT version();
```

---

# Execute the SQL

Click the

▶ Play

button.

pgAdmin sends your SQL statement to PostgreSQL.

---

# See the Result

The result appears in the **Data Output** section.

Example

```
PostgreSQL 15.2
```

---

# SQL Shell vs pgAdmin

| SQL Shell (psql)             | pgAdmin 4                       |
| ---------------------------- | ------------------------------- |
| Command-line interface       | Graphical interface             |
| Type commands in terminal    | Use menus, windows, and buttons |
| Faster for experienced users | Easier for beginners            |
| Lightweight                  | More visual and feature-rich    |
| Executes SQL directly        | Also executes SQL directly      |

Both tools connect to the **same PostgreSQL database** and execute the **same SQL statements**.

---

# Summary

```
PostgreSQL
│
├── Free and Open Source DBMS
├── Supports SQL
├── Supports JSON
├── Used as a backend database
├── Works with many programming languages
├── Started at UC Berkeley in 1986
├── Runs on Windows, Linux, and macOS
│
├── Ways to connect
│   ├── SQL Shell (psql)
│   └── pgAdmin 4
│
├── First SQL command
│   └── SELECT version();
│
└── Important Rule
    └── Every SQL statement must end with a semicolon (;)
```
