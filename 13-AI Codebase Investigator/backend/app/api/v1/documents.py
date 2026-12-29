from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.file import File, FileType
from app.models.project import Project
from app.models.user import User
from app.schemas.file import FileRead

router = APIRouter()


@router.get("/", response_model=list[FileRead])
def list_documents(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[FileRead]:
    project = db.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    if not project.repository_id:
        return []
    documents = db.execute(
        select(File)
        .where(
            File.repository_id == project.repository_id,
            File.file_type == FileType.documentation,
        )
        .order_by(File.path.asc())
    ).scalars().all()
    return [FileRead.model_validate(d) for d in documents]
