from sqlalchemy import select
from sqlalchemy.orm import Session

from app.architecture.analyzer import FileInfo, RepositoryAnalyzer
from app.architecture.dependency_graph import build_dependency_graph
from app.architecture.service_map import map_services
from app.models.code_chunk import CodeChunk
from app.models.file import File
from app.models.repository import Repository


class ArchitectureService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.analyzer = RepositoryAnalyzer()

    def get_architecture(self, project_id: str) -> dict:
        stmt = (
            select(File)
            .join(Repository, File.repository_id == Repository.id)
            .where(Repository.project_id == project_id)
            .order_by(File.path.asc())
        )
        files = self.db.execute(stmt).scalars().unique().all()

        file_infos: list[FileInfo] = []
        file_contents: list[tuple[str, str]] = []
        for file in files:
            chunks = (
                self.db.query(CodeChunk)
                .filter(CodeChunk.file_id == file.id)
                .order_by(CodeChunk.start_line.asc())
                .all()
            )
            content = "\n".join(chunk.content for chunk in chunks)
            raw_file_type = file.file_type
            file_type = raw_file_type.value if hasattr(raw_file_type, "value") else str(raw_file_type)
            file_infos.append(
                FileInfo(path=file.path, language=file.language or "", content=content, file_type=file_type)
            )
            file_contents.append((file.path, content))

        components = self.analyzer.analyze(file_infos)
        graph = build_dependency_graph(file_contents)
        services = map_services(file_contents)

        return {
            "project_id": project_id,
            "components": [
                {
                    "type": c.type,
                    "name": c.name,
                    "file_count": c.file_count,
                    "files": c.files,
                    "dependencies": c.dependencies,
                }
                for c in components
            ],
            "dependency_graph": {
                "nodes": [{"name": name, "file_paths": node.file_paths} for name, node in graph.nodes.items()],
                "edges": [{"from": source, "to": target} for source, target in graph.edges],
            },
            "services": [
                {
                    "name": s["name"],
                    "file_count": s["file_count"],
                    "files": s["files"],
                }
                for s in services.services
            ],
        }
