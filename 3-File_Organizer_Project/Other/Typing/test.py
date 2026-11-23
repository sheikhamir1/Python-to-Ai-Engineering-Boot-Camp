# import typing
# from typing import List


# x = 10 

# print(x, type(x))

# x = "Rohan ali"
# print(x, type(x))

# def add(a:int, b:int) -> int: 
#     return a + b

# print(add())


# Type Annotations
# var:type

# age: int = 20

# name: str = "Ali"

# price: float = 10.5

# is_student: bool = True


# def greet(name):
#     return "Hello " + name

# def greet(name:str) -> str:
#     return "Hello " + name
#     # print(f"Hello {name}")

# print(greet("rohan"))


# numbers:list[int] = [1,2,3,4,5]
# print(numbers)

# student:dict[str,int] = {
#     "Math":95,
#     "AI":100
# }


# print(student)

# student : tuple[int, str , int , bool] 

# student = (1,"Hi",3,True)

# print(student )

# def square(x: int | float) -> float:
#     return x * x

# from typing import Union

# def square(x: Union[int, float]) -> float:
#     return x * x

# from typing import Literal

# status: Literal["open", "closed"]
# status = "open"
# print(status)

# from typing import Final

# PI: Final = 3.14

# from typing import ClassVar

# class Student:

#     school: ClassVar[str] = "ABC School"


