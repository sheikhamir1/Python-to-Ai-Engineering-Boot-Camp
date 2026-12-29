# Introduction to SQLAlchemy

## 1. Introduction to SQLAlchemy

- **What it is:** A popular, open-source SQL toolkit and Object Relational Mapper (ORM) for Python. It is cross-platform and uses the MIT license.
- **History:** Created by Michael Bayer and initially released in February 2006. _(Note: The text references version 1.2.7 from April 2018)._
- **Core Philosophy:** As databases get larger, they behave less like simple objects; as object collections get more abstract, they behave less like simple tables. SQLAlchemy bridges this gap.
- **Design Pattern:** It uses the **Data Mapper pattern** (like Hibernate) rather than the Active Record pattern. This keeps the database schema and the object model cleanly separated from the start.

## 2. What is ORM?

- **The Problem:** Object-Oriented (OO) languages like Python use complex objects, while databases (like MySQL or Oracle) use primitive data types (like integers and strings).
- **The Solution:** **Object Relational Mapping (ORM)** is a technique that translates data between these two incompatible systems.
- **How it Works:** It maps each Python class to a specific table in the database.
- **The Benefit:** It automatically handles tedious database interfacing, allowing you to focus purely on your application's logic.

## 3. Environment Setup & Installation

- **Requirements:** Any Python version higher than 2.7.
- **Installation Methods:**
- **Using pip (Standard):** `pip install sqlalchemy`
- **Using Anaconda:** `conda install -c anaconda sqlalchemy`
- **From Source:** `python setup.py install`

- **Database Dialects:** SQLAlchemy talks to databases using a "dialect system." You must have the appropriate DBAPI driver installed for your specific database.
- _Supported databases include:_ Firebird, Microsoft SQL Server, MySQL, Oracle, PostgreSQL, SQLite, and Sybase.

- **Verifying Installation:** You can check if it is installed by running this in Python:

```python
import sqlalchemy
sqlalchemy.__version__

```

## 4. SQLAlchemy Core Expression Language

- **What is the Core?** It includes the SQL rendering engine, database integration, transactions, and schema description services.
- **Expression Language vs. ORM:**
- **Expression Language (Schema-centric):** Allows you to write raw SQL statements using Python constructs. It is independent of the backend database and represents raw, primitive database structures directly.
- **ORM (Domain-centric):** A higher-level abstraction built directly _on top_ of the Expression Language.

- **How they work together:** Because the ORM sits on top of the Expression Language, you can use both in the same application.
- **Execution:** The SQLAlchemy engine takes the Python statements you write in the Expression Language and translates them into the raw SQL queries that your database understands.
