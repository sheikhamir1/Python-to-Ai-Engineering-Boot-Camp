from sqlalchemy.orm import Session

from app.models.project import Project
from app.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreate


class ProjectService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.project_repository = ProjectRepository(db)

    def create_project(self, user_id: str, data: ProjectCreate) -> Project:
        return self.project_repository.create(
            user_id=user_id,
            name=data.name.strip(),
            description=data.description.strip() if data.description else None,
        )

    def get_projects_for_user(self, user_id: str) -> list[Project]:
        return self.project_repository.get_by_user(user_id=user_id)

    def get_project(self, project_id: str) -> Project | None:
        return self.project_repository.get_by_id(project_id=project_id)

    def update_project(self, project: Project, name: str | None = None, description: str | None = None) -> Project:
        updates = {}
        if name is not None:
            updates["name"] = name.strip()
        if description is not None:
            updates["description"] = description.strip() if description else None
        return self.project_repository.update(project, **updates)

    def delete_project(self, project: Project) -> None:
        self.project_repository.delete(project)
