from sqlalchemy import MetaData , Table, Column, Integer , String
from connection_db import engine

meta = MetaData()

students = Table(
    'students', meta,
    Column('id', Integer, primary_key=True),
    Column('name', String(50)),
    Column('lastname', String(50)),
)


print("Attempting to create tables...")
meta.create_all(engine)
print("✅ Table creation command finished!")