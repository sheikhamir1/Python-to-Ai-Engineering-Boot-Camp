import logging
import threading
from typing import Optional

from sqlalchemy.orm import Session

from app.services.indexing_service import IndexingService
from app.workers.task_queue import Task, task_queue

logger = logging.getLogger("ai_codebase_investigator")

_worker_thread: Optional[threading.Thread] = None
_stop_event = threading.Event()


def _create_db_session() -> Session:
    from app.db.session import SessionLocal

    return SessionLocal()


def _process_indexing_task(task: Task) -> None:
    url = task.kwargs.get("url", "")
    branch = task.kwargs.get("branch", "")
    project_id = task.kwargs.get("project_id", "")
    repository_id = task.kwargs.get("repository_id", "")
    logger.info("processing task_id=%s repository_id=%s", task.task_id, repository_id)

    db = _create_db_session()
    try:
        service = IndexingService(db)
        job = service.start_indexing(
            repository_id=repository_id,
            url=url,
            branch=branch,
            project_id=project_id,
        )
        db.commit()
        result_job = service.run_indexing(job, url, branch, project_id)
        db.commit()
        status_value = result_job.status.value if hasattr(result_job.status, "value") else str(result_job.status)
        task_queue.mark_completed(task.task_id, {"job_id": str(result_job.id), "status": status_value})
    except Exception as exc:
        logger.exception("indexing task %s failed: %s", task.task_id, exc)
        error_message = str(exc)
        try:
            db.rollback()
            from app.models.repository import Repository, RepositoryStatus

            repo = db.get(Repository, repository_id)
            if repo:
                repo.status = RepositoryStatus.failed
                if (repo.index_progress or 0) < 30:
                    repo.index_progress = 10
                db.add(repo)
            db.commit()
        except Exception:
            logger.exception("error while marking repository as failed")
            db.rollback()
        task_queue.mark_failed(task.task_id, error_message)
    finally:
        db.close()


def _worker_loop() -> None:
    logger.info("indexing worker loop started")
    while not _stop_event.is_set():
        task = task_queue.dequeue()
        if task is None:
            _stop_event.wait(timeout=0.5)
            continue
        try:
            _process_indexing_task(task)
        except Exception as exc:
            logger.exception("unexpected error in task %s: %s", task.task_id, exc)
            task_queue.mark_failed(task.task_id, str(exc))
        finally:
            task_queue.task_done(task)


def start_worker() -> None:
    global _worker_thread
    if _worker_thread is not None and _worker_thread.is_alive():
        return
    _stop_event.clear()
    _worker_thread = threading.Thread(target=_worker_loop, daemon=True)
    _worker_thread.start()


def stop_worker() -> None:
    _stop_event.set()
    if _worker_thread is not None:
        _worker_thread.join(timeout=2)


def submit_indexing_job(
    task_id: str,
    url: str,
    branch: str,
    project_id: str,
    repository_id: str,
) -> Task:
    task = Task(
        task_id=task_id,
        func=_process_indexing_task,
        args=(task_id,),
        kwargs={
            "url": url,
            "branch": branch,
            "project_id": project_id,
            "repository_id": repository_id,
        },
    )
    task_queue.enqueue(task)
    return task
