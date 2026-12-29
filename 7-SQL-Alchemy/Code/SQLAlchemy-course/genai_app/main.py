from fastapi import FastAPI

from genai_app import models 
from genai_app.database import engine
from genai_app.routers import chat

models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="GenAI History API")

# 3. Plug in the router!
# This takes all the routes from chat.py and attaches them to the main app
app.include_router(chat.router)

# Note: As your app grows, you just keep plugging in new routers here:
# app.include_router(users.router)
# app.include_router(prompts.router)
# app.include_router(billing.router)
