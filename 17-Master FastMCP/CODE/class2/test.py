# __init__(), __repr__(), __eq__(), and __str__()

# class Student:
#     def __init__(self, name, age, course):
#         self.name = name
#         self.age = age
#         self.course = course
# student = Student("Rohan", 27, "MCA")

# print(student.name)
# print(student.age)

# from dataclasses import dataclass
# @dataclass
# class Student:
#     name:str
#     age:int
#     course:str

#     def get_profile(self):
#         return f"Name: {self.name}, Age: {self.age}, Course: {self.course}"

# student = Student("Rohan", 25, "Python")
# # print(student.name)
# # print(student.age)
# # print(student.course)
# print(student.get_profile())

# --------------------------------------------

# status = "pending"

# if status == "pending":
#     print("Task is waiting")

# elif status == "completed":
#     print("Task finished")

# elif status == "failed":
#     print("Task failed")

# from enum import Enum

# class TaskStatus(Enum):
#     PENDING = "pending"
#     COMPLETED = "completed"
#     FAILED = "failed"

# status = TaskStatus.COMPLETED
# print(status)
# print(status.name)
# print(status.value)

# from enum import Enum
# class TaskStatus(Enum):
#     PENDING = "pending"
#     COMPLETED = "completed"
#     FAILED = "failed"

# status = TaskStatus.FAILED

# if status == TaskStatus.PENDING:
#     print("Task is waiting")

# elif status == TaskStatus.COMPLETED:
#     print("Task finished")

# elif status == TaskStatus.FAILED:
#     print("Task failed")

# from enum import Enum
# class MCPAction(Enum):
#     LIST_TOOLS = "list_tools"
#     CALL_TOOL = "call_tool"
#     LIST_RESOURCES = "list_resources"
#     READ_RESOURCE = "read_resource"
#     LIST_PROMPTS = "list_prompts"

# action = MCPAction.CALL_TOOL

# if action == MCPAction.CALL_TOOL:
#     print("Calling MCP tool...")

# elif action == MCPAction.LIST_RESOURCES:
#     print("Listing MCP resources...")
