from fastapi import APIRouter
from app.api.v1 import auth, architecture, chat, conversations, documents, files, projects, repositories, search
api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(repositories.router, prefix="/projects/{project_id}/repository", tags=["repositories"])
api_router.include_router(files.router, prefix="/projects/{project_id}/files", tags=["files"])
api_router.include_router(search.router, prefix="/projects/{project_id}/search", tags=["search"])
api_router.include_router(chat.router, prefix="/projects/{project_id}/chat", tags=["chat"])
api_router.include_router(conversations.router, prefix="/projects/{project_id}/conversations", tags=["conversations"])
api_router.include_router(architecture.router, prefix="/projects/{project_id}/architecture", tags=["architecture"])
api_router.include_router(documents.router, prefix="/projects/{project_id}/documents", tags=["documents"])