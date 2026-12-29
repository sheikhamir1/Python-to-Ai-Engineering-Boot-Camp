from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.project import Project
from app.models.user import User
from app.schemas.search import SearchResultRead
from app.services.search_service import SearchService

router = APIRouter()


@router.post("/", response_model=list[SearchResultRead])
def search(
    project_id: UUID,
    query: str = Query(..., min_length=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SearchResultRead]:
    project = db.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    service = SearchService(db)
    chunks = service.search_code(query=query, project_id=str(project_id))
    return [SearchResultRead.model_validate(c) for c in chunks]
