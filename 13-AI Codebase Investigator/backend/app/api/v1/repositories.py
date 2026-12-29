import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.ingestion.repository import normalize_repo_url
from app.models.project import Project
from app.models.repository import Repository
from app.models.user import User
from app.schemas.repository import RepositoryConnect, RepositoryRead
from app.services.indexing_service import IndexingService
from app.services.project_service import ProjectService
from app.workers.indexing_worker import start_worker, submit_indexing_job

logger = logging.getLogger("ai_codebase_investigator")

router = APIRouter()


def _get_owned_project(project_id: UUID, current_user: User, db: Session) -> Project:
    project = db.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return project


def _get_project_repository(project: Project, db: Session) -> Repository:
    if not project.repository_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Repository not connected.")
    repository = db.get(Repository, project.repository_id)
    if not repository:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Repository not found.")
    return repository


@router.post("/connect", response_model=RepositoryRead)
def connect_repository(
    project_id: UUID,
    data: RepositoryConnect,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RepositoryRead:
    project = _get_owned_project(project_id, current_user, db)
    project_service = ProjectService(db)
    repository = project_service.project_repository.attach_repository(
        project=project,
        url=normalize_repo_url(str(data.url)),
        branch=data.branch or "main",
    )
    db.commit()
    db.refresh(repository)
    return RepositoryRead.model_validate(repository)


@router.post("/index")
def index_repository(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    project = _get_owned_project(project_id, current_user, db)
    repository = _get_project_repository(project, db)
    logger.info("index requested project_id=%s repository_id=%s", project_id, repository.id)

    indexing_service = IndexingService(db)
    job = indexing_service.start_indexing(
        repository_id=str(repository.id),
        url=normalize_repo_url(repository.url),
        branch=repository.branch or "main",
        project_id=str(project_id),
    )
    db.commit()

    start_worker()
    submit_indexing_job(
        task_id=str(job.id),
        url=normalize_repo_url(repository.url),
        branch=repository.branch or "main",
        project_id=str(project_id),
        repository_id=str(repository.id),
    )
    status_value = job.status.value if hasattr(job.status, "value") else str(job.status)
    return {"job_id": str(job.id), "status": status_value}


@router.get("/", response_model=RepositoryRead)
def get_repository(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RepositoryRead:
    project = _get_owned_project(project_id, current_user, db)
    repository = _get_project_repository(project, db)
    return RepositoryRead.model_validate(repository)


@router.get("/status")
def repository_status(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    project = _get_owned_project(project_id, current_user, db)
    if not project.repository_id:
        return {"status": "not_connected"}
    repository = db.get(Repository, project.repository_id)
    if not repository:
        return {"status": "unknown"}
    status_value = repository.status.value if hasattr(repository.status, "value") else str(repository.status)
    return {"status": status_value}


@router.get("/index-progress")
def get_indexing_progress(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    project = _get_owned_project(project_id, current_user, db)
    if not project.repository_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No repository connected.")
    repository = _get_project_repository(project, db)
    indexing_service = IndexingService(db)
    return indexing_service.get_indexing_progress(str(repository.id))
