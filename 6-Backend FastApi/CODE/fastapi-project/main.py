from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"} 

# @app.get("/test")
# def test():
#     return {"Test":"This is Testing EndPoint!"}

# @app.get("/users/{name}")
# async def username(name):
#     return {"userName": name}


# @app.get("/users/{name}")
# async def username(name:int):
#     return {"userName": name}




# from enum import Enum

# # 2. Define the Enum class
# class ModelName(str, Enum):
#     alexnet = "alexnet"
#     resnet = "resnet"
#     lenet = "lenet"

# # 3. Create the route path using the Enum as a path parameter
# @app.get("/models/{model_name}")
# async def get_model(model_name: ModelName):
    
#     # You can compare the path parameter directly against the Enum member
#     if model_name is ModelName.alexnet:
#         return {"model_name": model_name, "message": "Deep Learning FTW!"}
    
#     # You can also get the actual string value using .value
#     if model_name.value == "lenet":
#         return {"model_name": model_name, "message": "LeCNN all the images"}
        
#     # Since FastAPI guarantees the value is one of the three Enum members,
#     # if it's not alexnet or lenet, it must be resnet.
#     return {"model_name": model_name, "message": "Have some residuals"}


# ------------------------------------------

# from fastapi import FastAPI
# app = FastAPI()

# fake_items_db = [
#     {"item_name": "Foo"}, 
#     {"item_name": "Bar"}, 
#     {"item_name": "Baz"},
#     ]


# @app.get("/items/")
# async def read_item(skip: int = 0, limit: int = 10):
#     return fake_items_db[skip : skip + limit]



# @app.get("/items/{item_id}")
# async def read_item(item_id: str, q: str | None = None):
#     if q:
#         return {"item_id": item_id, "q": q}
#     return {"item_id": item_id}


# @app.get("/items/{item_id}")
# async def read_item(item_id: str, q: str | None = None, short: bool = False):
#     item = {"item_id": item_id}
#     if q:
#         item.update({"q": q})
#     if not short:
#         item.update(
#             {"description": "This is an amazing item that has a long description"}
#         )
#     return item


# @app.get("/users/{user_id}/items/{item_id}")
# async def read_user_item(
#     user_id: int, item_id: str, q: str | None = None, short: bool = False
# ):
#     item = {"item_id": item_id, "owner_id": user_id}
#     if q:
#         item.update({"q": q})
#     if not short:
#         item.update(
#             {"description": "This is an amazing item that has a long description"}
#         )
#     return item


# ----------------------------------------------

# from pydantic import BaseModel

# class Item(BaseModel):
#     name:str
#     description:str | None = None
#     price:float
#     tax: float | None = None


# @app.post("/items/") 
# async def create_item(item:Item):
#     item_dect = item.model_dump()
#     if item.tax is not None:
#         price_with_tax = item.price + item.tax
#         item_dect.update({"price_with_tax": price_with_tax})
#     print(item_dect)
#     return item_dect


# @app.put("/items/{item_id}")
# async def update_item(item_id: int, item: Item):
#     return {"item_id": item_id, **item.model_dump()}


# @app.put("/items/{item_id}")
# async def update_item(item_id: int, item: Item, q: str | None = None):
#     result = {"item_id": item_id, **item.model_dump()}
#     if q:
#         result.update({"q": q})
#     return result


# ----------------------------------------------


# from typing import Annotated
# from fastapi import FastAPI ,Query
# from pydantic import AfterValidator


# app = FastAPI()


# @app.get("/items/")
# async def read_items(
#     q: Annotated[str|None ,
#      Query(
#          min_length=3,
#          max_length=10,
#          pattern="^fixedquery$"
#          )]
#        = None):
#     results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
#     if q:
#         results.update({"q": q})
#     return results


# @app.get("/items/")
# async def read_items(
#     q: Annotated[str|None, "I am Annotated"]):
#     results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
#     if q:
#         results.update({"q": q})
#     return results


# @app.get("/items/")
# async def read_items(q: Annotated[list[str] | None, 
#     Query(title="Query string",
#           min_length=3)
#     ] = ["foo", "bar","New"]):
#     query_items = {"q": q}
#     return query_items


# @app.get("/items/")
# async def read_items(q: Annotated[str | None, 
#     Query(alias="item-query", deprecated=True, include_in_schema=False)] = None):
#     results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
#     if q:
#         results.update({"q": q})
#     return results

# import random

# data = {
#     "isbn-9781529046137": "The Hitchhiker's Guide to the Galaxy",
#     "imdb-tt0371724": "The Hitchhiker's Guide to the Galaxy",
#     "isbn-9781439512982": "Isaac Asimov: The Complete Stories, Vol. 2",
# }


# def check_valid_id(id: str):
#     if not id.startswith(("isbn-", "imdb-")):
#         raise ValueError('Invalid ID format, it must start with "isbn-" or "imdb-"')
#     return id


# @app.get("/items/")
# async def read_items(
#     id: Annotated[str | None, AfterValidator(check_valid_id)] = None,
# ):
#     if id:
#         item = data.get(id)
#     else:
#         id, item = random.choice(list(data.items()))
#     return {"id": id, "name": item}


# -------------------------------------------------------

# from typing import Annotated
# from fastapi import FastAPI, Path, Query
# app = FastAPI()

# @app.get("/items/{item_id}")
# async def read_items(
#     item_id: Annotated[int, Path(title="The ID of the item to get")],
#     q: Annotated[str | None, Query(alias="item-query")] = None,
# ):
#     results = {"item_id": item_id}
#     if q:
#         results.update({"q": q})
#     return results

# @app.get("/items/{item_id}")
# async def read_items(
#     item_id: Annotated[int, Path(title="The ID of the item to get", ge=1 , le=1000)], q: str
# ):
#     results = {"item_id": item_id}
#     if q:
#         results.update({"q": q})
#     return results


# @app.get("/items/{item_id}")
# async def read_items(
#     item_id: Annotated[int, Path(title="The ID of the item to get", ge=1, le=1000)],
#     q: str,
#     size: Annotated[float, Query(gt=0, lt=10.5)],
# ):
#     results = {"item_id": item_id}
#     if q:
#         results.update({"q": q})
#     if size:
#         results.update({"size": size})
#     return results


# -------------------------------------------------------

# from typing import Annotated, Literal
# from fastapi import FastAPI, Query
# from pydantic import BaseModel, Field
# app = FastAPI()


# class FilterParams(BaseModel):
#     model_config = {"extra":"forbid"}

#     limit: int = Field(100, gt=0, le=100)
#     offset: int = Field(0, ge=0)
#     order_by: Literal["created_at", "updated_at"] = "created_at"
#     tags: list[str] = []


# @app.get("/items/")
# async def read_items(filter_query: Annotated[FilterParams, Query()]):
#     return filter_query


# from typing import Annotated

# from fastapi import FastAPI, Path
# from pydantic import BaseModel

# app = FastAPI()


# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None


# @app.put("/items/{item_id}")
# async def update_item(
#     item_id: Annotated[int, Path(title="The ID of the item to get", ge=0, le=1000)],
#     q: str | None = None,
#     item: Item | None = None,
# ):
#     results = {"item_id": item_id}

#     if q:
#         results.update({"q": q})

#     if item:
#         results.update({"item": item})

#     return results


# from fastapi import FastAPI
# from pydantic import BaseModel

# app = FastAPI()


# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None


# class User(BaseModel):
#     username: str
#     full_name: str | None = None


# @app.put("/items/{item_id}")
# async def update_item(item_id: int, item: Item, user: User):
#     results = {"item_id": item_id, "item": item, "user": user}
#     return results



# from typing import Annotated

# from fastapi import Body, FastAPI
# from pydantic import BaseModel

# app = FastAPI()


# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None


# class User(BaseModel):
#     username: str
#     full_name: str | None = None


# @app.put("/items/{item_id}")
# async def update_item(
#     item_id: int,
#     item: Item,
#     user: User,
#     importance: Annotated[int, Body(gt=0)],
#     q: str | None = None,
# ):
#     results = {
#         "item_id": item_id,
#         "item": item,
#         "user": user,
#         "importance": importance,
#         "q":q
#     }

#     return results


#-------------------------------------------------------
# from typing import Annotated
# from fastapi import Body, FastAPI
# from pydantic import BaseModel, Field
# app = FastAPI()

# class Item(BaseModel):
#     name: str
#     description: str | None = Field(
#         default=None, title="The description of the item", max_length=300,
#     )
#     price: float = Field(gt=0, description="The price must be greater than zero")
#     tax: float | None = None


# @app.put("/items/{item_id}")
# async def update_item(item_id: int, 
#     item: Annotated[Item, Body(embed=True)]):
#     results = {"item_id": item_id, "item": item}
#     return results


# from fastapi import FastAPI
# from pydantic import BaseModel
# app = FastAPI()

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None
#     tags: set[str] = set()


# @app.put("/items/{item_id}")
# async def update_item(item_id: int, item: Item):
#     results = {"item_id": item_id, "item": item}
#     return results


# from fastapi import FastAPI
# from pydantic import BaseModel, HttpUrl
# app = FastAPI()

# class Image(BaseModel):
#     url: HttpUrl
#     name: str

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None
#     tags: set[str] = set()
#     images: list[Image] | None = None


# @app.put("/items/{item_id}")
# async def update_item(item_id: int, item: Item):
#     results = {"item_id": item_id, "item": item}
#     return results


# from fastapi import FastAPI
# from pydantic import BaseModel, HttpUrl
# app = FastAPI()

# class Image(BaseModel):
#     url: HttpUrl
#     name: str

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None
#     tags: set[str] = set()
#     images: list[Image] | None = None

# class Offer(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     items: list[Item]


# @app.post("/offers/")
# async def create_offer(offer: Offer):
#     return offer


# from fastapi import FastAPI
# from pydantic import BaseModel, HttpUrl
# app = FastAPI()

# class Image(BaseModel):
#     url: HttpUrl
#     name: str

# @app.post("/images/multiple/")
# async def create_multiple_images(images: list[Image]):
#     return images


# from fastapi import FastAPI
# app = FastAPI()

# @app.post("/index-weights/")
# async def create_index_weights(weights: dict[int, float]):
#     print(weights)
#     print({"name":"Rohan"})
#     return weights



#------------------------------------------------------

# from fastapi import FastAPI
# from pydantic import BaseModel
# app = FastAPI()

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None

#     model_config = {
#         "json_schema_extra": {
#             "examples": [
#                 {
#                     "name": "Foo",
#                     "description": "A very nice Item",
#                     "price": 35.4,
#                     "tax": 3.2,
#                 }
#             ]
#         }
#     }


# @app.put("/items/{item_id}")
# async def update_item(item_id: int, item: Item):
#     results = {"item_id": item_id, "item": item}
#     return results


# from fastapi import FastAPI
# from pydantic import BaseModel, Field
# app = FastAPI()

# class Item(BaseModel):
#     name: str = Field(examples=["Foo"])
#     description: str | None = Field(default=None, examples=["A very nice Item"])
#     price: float = Field(examples=[35.4])
#     tax: float | None = Field(default=None, examples=[3.2])


# @app.put("/items/{item_id}")
# async def update_item(item_id: int, item: Item):
#     results = {"item_id": item_id, "item": item}
#     return results


# from typing import Annotated
# from fastapi import Body, FastAPI
# from pydantic import BaseModel
# app = FastAPI()

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None

# @app.put("/items/{item_id}")
# async def update_item(
#     item_id: int,
#     item: Annotated[
#         Item,
#         Body(
#             examples=[
#                 {
#                     "name": "Rohan",
#                     "description": "A very nice Item",
#                     "price": 35.4,
#                     "tax": 3.2,
#                 }
#             ],
#         ),
#     ],
# ):
#     results = {"item_id": item_id, "item": item}
#     return results

# from typing import Annotated
# from fastapi import Body, FastAPI
# from pydantic import BaseModel
# app = FastAPI()

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None


# @app.put("/items/{item_id}")
# async def update_item(
#     item_id: int,
#     item: Annotated[
#         Item,
#         Body(
#             examples=[
#                 {
#                     "name": "Foo",
#                     "description": "A very nice Item",
#                     "price": 35.4,
#                     "tax": 3.2,
#                 },
#                 {
#                     "name": "Bar",
#                     "price": "35.4",
#                 },
#                 {
#                     "name": "Baz",
#                     "price": "thirty five point four",
#                 },
#             ],
#         ),
#     ],
# ):
#     results = {"item_id": item_id, "item": item}
#     return results

# from typing import Annotated
# from fastapi import Body, FastAPI
# from pydantic import BaseModel

# app = FastAPI()

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None

# @app.put("/any/{item_id}")
# async def update_item(
#     item_id: int,
#     item: Annotated[
#         Item,
#         Body(
#             openapi_examples={
#                 "normal": {
#                     "summary": "A normal example",
#                     "description": "A **normal** item works correctly.",
#                     "value": {
#                         "name": "Foo",
#                         "description": "A very nice Item",
#                         "price": 35.4,
#                         "tax": 3.2,
#                     },
#                 },
#                 "converted": {
#                     "summary": "An example with converted data",
#                     "description": "FastAPI converts price `strings` to `numbers` automatically.",
#                     "value": {
#                         "name": "Bar",
#                         "price": "35.4", # Notice this is a string
#                     },
#                 },
#                 "invalid": {
#                     "summary": "Invalid data is rejected",
#                     "description": "FastAPI will reject invalid data, instead of converting it automatically.",
#                     "value": {
#                         "name": "Baz",
#                         "price": "thirty five point four", # Will throw an error
#                     },
#                 },
#             },
#         ),
#     ],
# ):
#     return {"item_id": item_id, "item": item}

# from datetime import datetime, time, timedelta
# from typing import Annotated
# from uuid import UUID

# from fastapi import Body, FastAPI

# app = FastAPI()

# @app.put("/items/{item_id}")
# async def read_items(
#     item_id: UUID,
#     start_datetime: Annotated[datetime, Body()],
#     end_datetime: Annotated[datetime, Body()],
#     process_after: Annotated[timedelta, Body()],
#     repeat_at: Annotated[time | None, Body()] = None,
# ):
#     # Because FastAPI converted the incoming strings to native Python objects,
#     # we can do standard date math right away!
#     start_process = start_datetime + process_after
#     duration = end_datetime - start_process

#     return {
#         "item_id": item_id,
#         "start_datetime": start_datetime,
#         "end_datetime": end_datetime,
#         "process_after": process_after,
#         "repeat_at": repeat_at,
#         "start_process": start_process,
#         "duration": duration,
#     }

# ----------------------------------------------------------

# from typing import Annotated
# from fastapi import Cookie, FastAPI
# app = FastAPI()

# @app.get("/items/")
# async def read_items(ads_id: Annotated[str | None, Cookie()] = None):
#     return {"ads_id": ads_id}


# from typing import Annotated
# from fastapi import Cookie, FastAPI
# from pydantic import BaseModel
# app = FastAPI()

# # 1. Define your model
# class Cookies(BaseModel):
#     # This line tells FastAPI to reject any cookie not listed below
#     model_config = {"extra": "forbid"}

#     session_id: str
#     fatebook_tracker: str | None = None
#     googall_tracker: str | None = None

# # 2. Use the model in your route
# @app.get("/items/")
# async def read_items(cookies: Annotated[Cookies, Cookie()]):
#     return cookies

# ----------------------------------------------------------

# from typing import Annotated
# from fastapi import FastAPI, Header
# from pydantic import BaseModel
# app = FastAPI()

# @app.get("/items/")
# async def read_items(user_agent: Annotated[str | None, Header()] = None):
#     return {"User-Agent": user_agent}

# @app.get("/items/tokens/")
# async def read_tokens(x_token: Annotated[list[str] | None, Header()] = None):
#     return {"X-Token values": x_token}

# 1. Define your header model
# class CommonHeaders(BaseModel):
#     # Reject any headers that aren't explicitly listed below
#     # model_config = {"extra": "forbid"}

#     host: str
#     save_data: bool
#     x_tag: list[str] = [] # Supports duplicate headers too!

# # 2. Use the model in your route
# @app.get("/items/grouped/")
# async def read_items(headers: Annotated[CommonHeaders, Header()]):
#     return headers


# from typing import Annotated
# from pydantic import BaseModel
# from fastapi import FastAPI, Header 
# app = FastAPI()

# class PostmanHeaders(BaseModel):
#     host: list[str] = []
#     user_agent: list[str] = []
#     x_tag: list[str] = []
    
#     cache_control: str | None = None
#     postman_token: str | None = None
#     accept: str | None = None
#     accept_encoding: str | None = None
#     connection: str | None = None
#     cookie: str | None = None
#     save_data: bool | None = None

# @app.get("/items/grouped/")
# async def read_items(headers: Annotated[PostmanHeaders, Header()]):
#     return headers.model_dump()

# ----------------------------------------------------------

# from fastapi import FastAPI
# from pydantic import BaseModel
# app = FastAPI()

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None
#     tags: list[str] = []


# @app.post("/items/")
# async def create_item(item: Item) -> Item:
#     return item


# @app.get("/items/")
# async def read_items() -> list[Item]:
#     return [
#         Item(name="Portal Gun", price=42.0),
#         Item(name="Plumbus", price=32.0),
#     ]


# from typing import Any
# from fastapi import FastAPI
# from pydantic import BaseModel
# app = FastAPI()

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float | None = None
#     tags: list[str] = []


# @app.post("/items/", response_model=Item)
# async def create_item(item: Item) -> Any:
#     return item


# @app.get("/items/", response_model=list[Item])
# async def read_items() -> Any:
#     return [
#         {"name": "Portal Gun", "price": 42.0},
#         {"name": "Plumbus", "price": 32.0},
#     ]


# from fastapi import FastAPI
# from pydantic import BaseModel, EmailStr
# app = FastAPI()

# class UserIn(BaseModel):
#     username: str
#     password: str
#     email: EmailStr
#     full_name: str | None = None

# @app.post("/user/")
# async def create_user(user: UserIn) -> UserIn:
#     return user


# from typing import Any
# from fastapi import FastAPI
# from pydantic import BaseModel, EmailStr
# app = FastAPI()

# class UserIn(BaseModel):
#     username: str
#     password: str
#     email: EmailStr
#     full_name: str | None = None


# class UserOut(BaseModel):
#     username: str
#     email: EmailStr
#     full_name: str | None = None


# @app.post("/user/", response_model=UserOut)
# async def create_user(user: UserIn) -> Any:
#     return user

# from fastapi import FastAPI
# from pydantic import BaseModel, EmailStr
# app = FastAPI()

# class BaseUser(BaseModel):
#     username: str
#     email: EmailStr
#     full_name: str | None = None

# class UserIn(BaseUser):
#     password: str

# @app.post("/user/")
# async def create_user(user: UserIn) -> BaseUser:
#     return user


# from fastapi import FastAPI, Response
# from fastapi.responses import JSONResponse, RedirectResponse
# app = FastAPI()

# @app.get("/portal")
# async def get_portal(teleport: bool = False) -> Response:
#     if teleport:
#         return RedirectResponse(url="https://www.youtube.com/watch?v=dQw4w9WgXcQ")
#     return JSONResponse(content={"message": "Here's your interdimensional portal."})


# from fastapi import FastAPI
# from pydantic import BaseModel
# app = FastAPI()

# class Item(BaseModel):
#     name: str
#     description: str | None = None
#     price: float
#     tax: float = 10.5

# items = {
#     "foo": {"name": "Foo", "price": 50.2},
#     "bar": {"name": "Bar", "description": "The Bar fighters", "price": 62, "tax": 20.2},
#     "baz": {
#         "name": "Baz",
#         "description": "There goes my baz",
#         "price": 50.2,
#         "tax": 10.5,
#     },
# }


# @app.get(
#     "/items/{item_id}/name",
#     response_model=Item,
#     response_model_include={"name", "description"},
# )
# async def read_item_name(item_id: str):
#     return items[item_id]


# @app.get("/items/{item_id}/public", response_model=Item, response_model_exclude={"tax"})
# async def read_item_public_data(item_id: str):
#     return items[item_id]


# ----------------------------------------------------------

# from fastapi import FastAPI
# from pydantic import BaseModel, EmailStr
# app = FastAPI()

# class UserIn(BaseModel):
#     username: str
#     password: str
#     email: EmailStr
#     full_name: str | None = None

# class UserOut(BaseModel):
#     username: str
#     email: EmailStr
#     full_name: str | None = None

# class UserInDB(BaseModel):
#     username: str
#     hashed_password: str
#     email: EmailStr
#     full_name: str | None = None

# def fake_password_hasher(raw_password: str):
#     return "supersecret" + raw_password

# def fake_save_user(user_in: UserIn):
#     hashed_password = fake_password_hasher(user_in.password)
#     user_in_db = UserInDB(**user_in.model_dump(), hashed_password=hashed_password)
#     print("User saved! ..not really")
#     return user_in_db


# @app.post("/user/", response_model=UserOut)
# async def create_user(user_in: UserIn):
#     user_saved = fake_save_user(user_in)
#     return user_saved


# from fastapi import FastAPI
# from pydantic import BaseModel, EmailStr
# app = FastAPI()

# class UserBase(BaseModel):
#     username: str
#     email: EmailStr
#     full_name: str | None = None

# class UserIn(UserBase):
#     password: str

# class UserOut(UserBase):
#     pass

# class UserInDB(UserBase):
#     hashed_password: str

# def fake_password_hasher(raw_password: str):
#     return "supersecret" + raw_password

# def fake_save_user(user_in: UserIn):
#     hashed_password = fake_password_hasher(user_in.password)
#     user_in_db = UserInDB(**user_in.model_dump(), hashed_password=hashed_password)
#     print("User saved! ..not really",user_in_db)
#     return user_in_db


# @app.post("/user/", response_model=UserOut)
# async def create_user(user_in: UserIn):
#     user_saved = fake_save_user(user_in)
#     return user_saved


# from fastapi import FastAPI , status
# app = FastAPI()

# @app.post("/items/", status_code=status.HTTP_201_CREATED)
# async def create_item(name: str):
#     return {"name": name}

# ----------------------------------------------------------

# from typing import Annotated
# from fastapi import FastAPI, Form

# app = FastAPI()

# @app.post("/login/")
# async def login(
#     username: Annotated[str, Form()],
#     password: Annotated[str, Form()]
# ):
#     return {"username": username}


# from typing import Annotated
# from fastapi import FastAPI, Form
# from pydantic import BaseModel
# app = FastAPI()

# class FormData(BaseModel):
#     username: str
#     password: str
#     model_config = {"extra": "forbid"}


# @app.post("/login/")
# async def login(data: Annotated[FormData, Form()]):
#     return data


# from fastapi import FastAPI, HTTPException
# app = FastAPI()

# items = {"foo": "The Foo Wrestlers"}

# @app.get("/items/{item_id}")
# async def read_item(item_id: str):
#     if item_id not in items:
#         raise HTTPException(status_code=404, detail="Item not found")
#     print("This will run only if product exists")
#     return {"item": items[item_id]}


# from fastapi import FastAPI, HTTPException
# app = FastAPI()

# items = {"foo": "The Foo Wrestlers"}

# @app.get("/items-header/{item_id}")
# async def read_item_header(item_id: str):
#     if item_id not in items:
#         raise HTTPException(
#             status_code=404,
#             detail="Item not found",
#             headers={"X-Error": "Product lookup failed"},
#         )
#     return {"item": items[item_id]}

# from fastapi import FastAPI, Request
# from fastapi.responses import JSONResponse

# class UnicornException(Exception):
#     def __init__(self, name: str):
#         self.name = name

# app = FastAPI()

# @app.exception_handler(UnicornException)
# async def unicorn_exception_handler(request: Request, exc: UnicornException):
#     return JSONResponse(
#         status_code=418,
#         content={"message": f"Oops! {exc.name} did something. There goes a rainbow..."},
#     )

# @app.get("/unicorns/{name}")
# async def read_unicorn(name: str):
#     if name == "yolo":
#         raise UnicornException(name=name)
#     return {"unicorn_name": name}


# from fastapi import FastAPI, Request
# from fastapi.responses import JSONResponse
# app = FastAPI()

# # -------------------------
# # Demo data
# # -------------------------

# products = {
#     1: {"name": "Laptop", "price": 800},
#     2: {"name": "Mouse", "price": 20},
#     3: {"name": "Keyboard", "price": 50},
# }

# # -------------------------
# # Custom Exception
# # -------------------------

# class ProductNotFoundException(Exception):
#     def __init__(self, product_id: int):
#         self.product_id = product_id

# # -------------------------
# # GLOBAL Exception Handler
# # -------------------------

# @app.exception_handler(ProductNotFoundException)
# async def product_not_found_handler(
#     request: Request,
#     exc: ProductNotFoundException
# ):
#     return JSONResponse(
#         status_code=404,
#         content={
#             "success": False,
#             "error": "PRODUCT_NOT_FOUND",
#             "message": f"Product {exc.product_id} was not found",
#         },
#     )


# # -------------------------
# # Endpoint 1
# # -------------------------

# @app.get("/products/{product_id}")
# async def get_product(product_id: int):

#     if product_id not in products:
#         raise ProductNotFoundException(product_id)

#     return {
#         "success": True,
#         "product": products[product_id],
#     }


# # -------------------------
# # Endpoint 2
# # -------------------------

# @app.delete("/products/{product_id}")
# async def delete_product(product_id: int):

#     if product_id not in products:
#         raise ProductNotFoundException(product_id)

#     deleted_product = products.pop(product_id)

#     return {
#         "success": True,
#         "message": f"{deleted_product['name']} deleted successfully",
#     }


# ----------------------------------------------------------

# from datetime import datetime
# from fastapi import FastAPI
# from fastapi.encoders import jsonable_encoder
# from pydantic import BaseModel

# fake_db = {}

# class Item(BaseModel):
#     title: str
#     timestamp: datetime
#     description: str | None = None

# app = FastAPI()

# @app.put("/items/{id}")
# def update_item(id: str, item: Item):
#     json_compatible_item_data = jsonable_encoder(item)
#     fake_db[id] = json_compatible_item_data


# from fastapi import FastAPI
# from fastapi.encoders import jsonable_encoder
# from pydantic import BaseModel
# app = FastAPI()

# class Item(BaseModel):
#     name: str | None = None
#     description: str | None = None
#     price: float | None = None
#     tax: float = 10.5
#     tags: list[str] = []

# items = {
#     "foo": {"name": "Foo", "price": 50.2},
#     "bar": {"name": "Bar", "description": "The bartenders", "price": 62, "tax": 20.2},
#     "baz": {"name": "Baz", "description": None, "price": 50.2, "tax": 10.5, "tags": []},
# }

# @app.get("/items/{item_id}", response_model=Item)
# async def read_item(item_id: str):
#     return items[item_id]

# @app.put("/items/{item_id}", response_model=Item)
# async def update_item(item_id: str, item: Item):
#     update_item_encoded = jsonable_encoder(item)
#     items[item_id] = update_item_encoded
#     return update_item_encoded


# from fastapi import FastAPI
# from fastapi.encoders import jsonable_encoder
# from pydantic import BaseModel
# app = FastAPI()

# class Item(BaseModel):
#     name: str | None = None
#     description: str | None = None
#     price: float | None = None
#     tax: float = 10.5
#     tags: list[str] = []

# items = {
#     "foo": {"name": "Foo", "price": 50.2},
#     "bar": {"name": "Bar", "description": "The bartenders", "price": 62, "tax": 20.2},
#     "baz": {"name": "Baz", "description": None, "price": 50.2, "tax": 10.5, "tags": []},
# }


# @app.get("/items/{item_id}", response_model=Item)
# async def read_item(item_id: str):
#     return items[item_id]


# @app.patch("/items/{item_id}")
# async def update_item(item_id: str, item: Item) -> Item:
#     stored_item_data = items[item_id]
#     print(stored_item_data)

#     stored_item_model = Item(**stored_item_data)
#     print(stored_item_model)

#     update_data = item.model_dump(exclude_unset=True)
#     updated_item = stored_item_model.model_copy(update=update_data)
#     print(updated_item)

#     items[item_id] = jsonable_encoder(updated_item)
#     return updated_item

# ----------------------------------------------------------

# from typing import Annotated
# from fastapi import Depends, FastAPI
# app = FastAPI()

# async def common_parameters(q: str | None = None, skip: int = 0, limit: int = 100):
#     return {"q": q, "skip": skip, "limit": limit}

# @app.get("/items/")
# async def read_items(commons: Annotated[dict, Depends(common_parameters)]):
#     return commons

# @app.get("/users/")
# async def read_users(commons: Annotated[dict, Depends(common_parameters)]):
#     return commons

# from typing import Annotated
# from fastapi import Depends, FastAPI
# app = FastAPI()

# fake_items_db = [
#     {"item_name": "Foo"}, 
#     {"item_name": "Bar"}, 
#     {"item_name": "Baz"}
#     ]

# class CommonQueryParams:
#     def __init__(self, q: str | None = None, skip: int = 0, limit: int = 100):
#         self.q = q
#         self.skip = skip
#         self.limit = limit

# @app.get("/items/")
# async def read_items(commons: Annotated[CommonQueryParams, Depends(CommonQueryParams)]):
#     response = {}
#     if commons.q:
#         response.update({"q": commons.q})
#     items = fake_items_db[commons.skip : commons.skip + commons.limit]
#     response.update({"items": items})
#     return response


# from typing import Annotated
# from fastapi import Cookie, Depends, FastAPI
# app = FastAPI()

# def query_extractor(q: str | None = None):
#     return q

# def query_or_cookie_extractor(
#     q: Annotated[str, Depends(query_extractor)],
#     last_query: Annotated[str | None, Cookie()] = None,
# ):
#     print(q)
#     print(last_query)
#     if not q:
#         return last_query
#     return q

# @app.get("/items/")
# async def read_query(
#     query_or_default: Annotated[str, Depends(query_or_cookie_extractor)],
# ):
#     return {"q_or_cookie": query_or_default}

# ----------------------------------------------------------
