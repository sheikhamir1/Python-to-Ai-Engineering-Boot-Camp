**Alembic is a database migration tool for Python, commonly used with SQLAlchemy.**

Its main purpose is to **change your database structure safely over time** without manually writing and running SQL every time.

### Real example

Initially your SQLAlchemy model is:

```python
class User(Base):
    id = Column(Integer, primary_key=True)
    name = Column(String)
```

Your database has:

```text
users
----------------
id
name
```

Now you want to add an email:

```python
class User(Base):
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String)
```

**Changing the Python model does NOT automatically change the existing database table.**

That's where Alembic comes in.

You create a migration:

```bash
alembic revision --autogenerate -m "add email to users"
```

Alembic generates something like:

```python
def upgrade():
    op.add_column(
        "users",
        sa.Column("email", sa.String())
    )

def downgrade():
    op.drop_column("users", "email")
```

Then:

```bash
alembic upgrade head
```

Your database changes:

```text
BEFORE
users
----------------
id
name


AFTER
users
----------------
id
name
email
```

### Why do we need it?

Imagine your application is already running in production.

You change:

```text
User model
   ↓
Add email field
```

Without migrations, you would need to manually tell the production database:

```sql
ALTER TABLE users ADD COLUMN email VARCHAR;
```

With Alembic:

```text
Change SQLAlchemy model
        ↓
Create Alembic migration
        ↓
alembic upgrade head
        ↓
Database updated
```

### The important idea

Think of Alembic as **Git for your database structure**.

Git tracks:

```text
Code changes:
v1 → v2 → v3
```

Alembic tracks:

```text
Database structure:
v1 → add email → add age → create orders table → ...
```

For example:

```text
alembic/
├── versions/
│   ├── 001_create_users.py
│   ├── 002_add_email.py
│   └── 003_create_orders.py
```

So in a FastAPI + SQLAlchemy project, the common relationship is:

```text
SQLAlchemy
    ↓
Defines what your tables SHOULD look like

Alembic
    ↓
Changes the actual database structure
    ↓
PostgreSQL / MySQL
```

**In one sentence:** Alembic lets you **version, apply, and roll back database schema changes safely as your Python application evolves.**
