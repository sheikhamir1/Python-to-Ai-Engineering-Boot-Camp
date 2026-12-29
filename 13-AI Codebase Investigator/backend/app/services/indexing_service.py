import logging
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.ingestion.pipeline import ingest_repository
from app.ingestion.repository import checkout_branch, clone_repository, force_rmtree, get_repo_metadata
from app.models.indexing_job import IndexingJob, IndexingJobStatus
from app.models.repository import Repository, RepositoryStatus

logger = logging.getLogger("ai_codebase_investigator")


class IndexingService:
    def __init__(self, db: Session) -> None:
        self.db = db

    # ------------------------------------------------------------------
    # Job helpers
    # ------------------------------------------------------------------
    def get_job(self, job_id: str) -> Optional[IndexingJob]:
        return self.db.get(IndexingJob, job_id)

    def get_open_job(self, repository_id: str) -> Optional[IndexingJob]:
        stmt = (
            select(IndexingJob)
            .where(
                IndexingJob.repository_id == repository_id,
                IndexingJob.status.in_([IndexingJobStatus.queued, IndexingJobStatus.processing]),
            )
            .order_by(IndexingJob.created_at.desc())
        )
        return self.db.execute(stmt).scalars().first()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def start_indexing(self, repository_id: str, url: str, branch: str, project_id: str) -> IndexingJob:
        """Create a queued indexing job for the repository.

        If an open (queued/processing) job already exists for the repository it
        is returned instead of creating a duplicate.
        """
        job = self.get_open_job(repository_id)
        if job is None:
            job = IndexingJob(
                repository_id=repository_id,
                status=IndexingJobStatus.queued,
            )
            self.db.add(job)
            self.db.flush()
            logger.info("created indexing job id=%s repository_id=%s", job.id, repository_id)
        else:
            logger.info("reusing open indexing job id=%s repository_id=%s", job.id, repository_id)
        repo = self.db.get(Repository, repository_id)
        if repo:
            repo.status = RepositoryStatus.indexing
            repo.index_progress = 0
            self.db.add(repo)
            self.db.flush()
        return job

    def run_indexing(self, job: IndexingJob, url: str, branch: str, project_id: str) -> IndexingJob:
        if job is None:
            raise ValueError("run_indexing requires a job instance")
        if job.status == IndexingJobStatus.completed:
            logger.info("job %s already completed, skipping", job.id)
            return job

        job.status = IndexingJobStatus.processing
        job.started_at = datetime.now(timezone.utc)
        job.error_message = None
        repo = self.db.get(Repository, job.repository_id)
        if repo:
            repo.status = RepositoryStatus.indexing
            repo.index_progress = 0
        self.db.commit()
        logger.info("indexing started job_id=%s repository_id=%s url=%s branch=%s", job.id, job.repository_id, url, branch)

        repo_path: Optional[str] = None
        try:
            self._set_progress(repo, 10)
            repo_path, actual_branch = clone_repository(url, branch, settings.REPOSITORY_WORKSPACE)
            self._set_progress(repo, 20)

            try:
                metadata = get_repo_metadata(repo_path)
                if repo and metadata.get("commit_hash"):
                    repo.commit_hash = metadata["commit_hash"]
                    self.db.commit()
            except Exception as meta_exc:
                logger.warning("could not read repo metadata: %s", meta_exc)

            checkout_target = actual_branch or branch
            if checkout_target:
                try:
                    checkout_branch(repo_path, checkout_target)
                except Exception as checkout_exc:
                    logger.warning("branch checkout failed, using cloned state: %s", checkout_exc)
            self._set_progress(repo, 30)

            def _progress_callback(files_processed: int, files_total: int) -> None:
                if repo and files_total > 0:
                    ingest_pct = min((files_processed / files_total) * 70, 70)
                    self._set_progress(repo, int(30 + ingest_pct))

            result = ingest_repository(
                repo_path,
                str(job.repository_id),
                project_id,
                self.db,
                settings.MAX_FILE_SIZE,
                progress_callback=_progress_callback,
            )

            job.files_total = result["files_total"]
            job.files_processed = result["files_processed"]
            job.chunks_created = result["chunks_created"]
            job.status = IndexingJobStatus.completed
            job.completed_at = datetime.now(timezone.utc)
            if repo:
                repo.index_progress = 100
                repo.status = RepositoryStatus.indexed
                repo.last_indexed_at = datetime.now(timezone.utc)
            self.db.commit()
            logger.info(
                "indexing completed job_id=%s files=%s/%s chunks=%s",
                job.id, result["files_processed"], result["files_total"], result["chunks_created"],
            )
        except Exception as exc:
            logger.exception("indexing failed for job_id=%s: %s", getattr(job, "id", None), exc)
            self._mark_failed(job, repo, exc)
        finally:
            if repo_path:
                try:
                    force_rmtree(repo_path)
                except Exception as cleanup_exc:
                    logger.warning("repo cleanup failed for %s: %s", repo_path, cleanup_exc)
        return job

    def get_indexing_progress(self, repository_id: str) -> dict:
        repo = self.db.get(Repository, repository_id)
        if not repo:
            return {"status": "not_found", "progress": 0}
        status_value = repo.status.value if hasattr(repo.status, "value") else str(repo.status)
        return {"status": status_value, "progress": repo.index_progress}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _set_progress(self, repo: Optional[Repository], progress: int) -> None:
        if not repo:
            return
        repo.index_progress = progress
        self.db.commit()

    def _mark_failed(self, job: IndexingJob, repo: Optional[Repository], exc: Exception) -> None:
        self.db.rollback()
        try:
            fresh_job = self.db.get(IndexingJob, job.id) if getattr(job, "id", None) else None
            if fresh_job is not None:
                fresh_job.status = IndexingJobStatus.failed
                fresh_job.error_message = str(exc)
                fresh_job.completed_at = datetime.now(timezone.utc)
            repo_id = repo.id if repo is not None else getattr(job, "repository_id", None)
            fresh_repo = self.db.get(Repository, repo_id) if repo_id else None
            if fresh_repo is not None:
                fresh_repo.status = RepositoryStatus.failed
                if (fresh_repo.index_progress or 0) < 30:
                    fresh_repo.index_progress = 10
            self.db.commit()
        except Exception:
            logger.exception("failed to persist indexing failure state")
            self.db.rollback()
