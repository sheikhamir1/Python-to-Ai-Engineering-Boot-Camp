# with open("data.txt", "r") as file:
#     content = file.read()

# file.close()
# A context manager manages what happens before and after a particular block of code executes.

# class MyResource:

#     def __enter__(self):  # __aenter__
#         print("Resource opened")

#     def __exit__(self, exc_type, exc_value, traceback):
#         print("Resource closed")

# with MyResource():
#     print("Doing Some Work")


# from contextlib import asynccontextmanager
# import asyncio

# @asynccontextmanager
# async def my_resource():
#     print("Opening Resource..")

#     try:
#         yield
#     finally:
#         print("Closing resource")


# async def main():
#     async with my_resource():
#         print("Doing some work")
#         a = "rohan"
#         print(a)

# asyncio.run(main())


# from fastmcp.server.lifespan import lifespan
# from fastmcp import FastMCP

# @lifespan
# async def my_lifespan(server:FastMCP):
#     print("Start server")

#     yield {"message": "Server is running"}

#     print("server is closing")


# from contextlib import asynccontextmanager
# import asyncio
# from fastmcp.server.lifespan import ContextManagerLifespan

# @asynccontextmanager
# async def my_lifespan(server):
#     print("Starting audit logger")
#     audit_log =[]
#     try:
#         yield{"audit_log":audit_log}
#     finally:
#         print("closing audit logger")

# # ------------
# legacy_lifespan = ContextManagerLifespan(my_lifespan)
# print(legacy_lifespan)

# async def main():
#     async with legacy_lifespan("thsi is Server"):
#         print("Doing some work")
#         a = "rohan"
#         print(a)

# asyncio.run(main())


# from contextlib import asynccontextmanager
# from fastmcp.server.lifespan import ComposedLifespan

# @asynccontextmanager
# async def database(app):
#     print("database Start")
#     yield
#     print("Database Stop")

# @asynccontextmanager
# async def logging(app):
#     print("Logging Start")
#     yield
#     print("Logging Stop")

# combined = ComposedLifespan(database, logging)
