from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.repository import Repository, RepositoryStatus


class ProjectRepository:
    """Data access for projects and their (single) connected repository."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, user_id, name: str, description: Optional[str] = None) -> Project:
        project = Project(user_id=user_id, name=name, description=description)
        self.db.add(project)
        self.db.flush()
        return project

    def get_by_id(self, project_id) -> Optional[Project]:
        return self.db.get(Project, project_id)

    def get_by_user(self, user_id) -> list[Project]:
        stmt = select(Project).where(Project.user_id == user_id).order_by(Project.created_at.desc())
        return list(self.db.execute(stmt).scalars().all())

    def update(self, project: Project, **updates) -> Project:
        for field, value in updates.items():
            setattr(project, field, value)
        self.db.add(project)
        self.db.flush()
        return project

    def delete(self, project: Project) -> None:
        self.db.delete(project)
        self.db.flush()

    def get_repository_for_project(self, project_id) -> Optional[Repository]:
        stmt = select(Repository).where(Repository.project_id == project_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def attach_repository(self, project: Project, url: str, branch: str = "main") -> Repository:
        """Connect a repository to a project.

        A project has at most one repository (Repositories.project_id is
        unique), so calling this again with a different URL updates the
        existing connection and resets its indexing state.
        """
        repository = self.get_repository_for_project(project.id)
        normalized_branch = branch or "main"
        if repository is None:
            repository = Repository(
                project_id=project.id,
                url=url,
                branch=normalized_branch,
                status=RepositoryStatus.connected,
                index_progress=0,
            )
            self.db.add(repository)
            self.db.flush()
        else:
            if repository.url != url or repository.branch != normalized_branch:
                repository.url = url
                repository.branch = normalized_branch
                repository.status = RepositoryStatus.connected
                repository.index_progress = 0
            self.db.add(repository)
            self.db.flush()
        project.repository_id = repository.id
        self.db.add(project)
        self.db.flush()
        return repository
