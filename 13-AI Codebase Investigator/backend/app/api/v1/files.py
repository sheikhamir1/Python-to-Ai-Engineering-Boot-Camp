from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.code_chunk import CodeChunk
from app.models.file import File
from app.models.project import Project
from app.models.user import User
from app.schemas.file import FileContentRead, FileRead

router = APIRouter()


def _get_owned_project(project_id: UUID, current_user: User, db: Session) -> Project:
    project = db.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return project


def _get_project_file(project: Project, file_path: str, db: Session) -> File:
    if not project.repository_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found.")
    file_obj = db.execute(
        select(File).where(File.repository_id == project.repository_id, File.path == file_path)
    ).scalar_one_or_none()
    if not file_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found.")
    return file_obj


@router.get("/", response_model=list[FileRead])
def list_files(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[FileRead]:
    project = _get_owned_project(project_id, current_user, db)
    if not project.repository_id:
        return []
    files = db.execute(
        select(File).where(File.repository_id == project.repository_id).order_by(File.path.asc())
    ).scalars().all()
    return [FileRead.model_validate(f) for f in files]


@router.get("/{file_path:path}/content", response_model=FileContentRead)
def get_file_content(
    project_id: UUID,
    file_path: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileContentRead:
    project = _get_owned_project(project_id, current_user, db)
    file_obj = _get_project_file(project, file_path, db)
    chunks = db.execute(
        select(CodeChunk)
        .where(CodeChunk.file_id == file_obj.id)
        .order_by(CodeChunk.start_line.asc())
    ).scalars().all()
    content = "\n".join(chunk.content for chunk in chunks)
    return FileContentRead(
        id=file_obj.id,
        path=file_obj.path,
        language=file_obj.language,
        file_type=file_obj.file_type,
        content=content,
    )


@router.get("/{file_path:path}", response_model=FileRead)
def get_file(
    project_id: UUID,
    file_path: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileRead:
    project = _get_owned_project(project_id, current_user, db)
    file_obj = _get_project_file(project, file_path, db)
    return FileRead.model_validate(file_obj)
