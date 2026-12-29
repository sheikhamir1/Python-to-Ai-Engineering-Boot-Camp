from unittest.mock import MagicMock, patch
import pytest
from app.workers import indexing_worker
from app.workers.indexing_worker import (
    _process_indexing_task,
    start_worker,
    stop_worker,
    submit_indexing_job,
)
from app.workers.task_queue import Task, TaskStatus, task_queue
def test_submit_indexing_job_enqueues_task():
    task = submit_indexing_job(
        task_id="task-1",
        url="https://github.com/example/repo",
        branch="main",
        project_id="project-1",
        repository_id="repo-1",
    )
    assert task.task_id == "task-1"
    assert task.status == TaskStatus.pending
    stored = task_queue.get_task("task-1")
    assert stored is not None
    assert stored.kwargs["url"] == "https://github.com/example/repo"
    assert "db" not in stored.kwargs
def test_worker_processes_successful_job():
    mock_db = MagicMock()
    mock_service = MagicMock()
    mock_job = MagicMock()
    mock_job.id = "job-1"
    mock_job.status.value = "completed"
    mock_service.start_indexing.return_value = mock_job
    mock_service.run_indexing.return_value = mock_job
    with patch.object(indexing_worker, "_create_db_session", return_value=mock_db), \
         patch.object(indexing_worker, "IndexingService", return_value=mock_service):
        task = Task(
            task_id="task-success",
            func=_process_indexing_task,
            args=("task-success",),
            kwargs={
                "url": "https://github.com/example/repo",
                "branch": "main",
                "project_id": "project-1",
                "repository_id": "repo-1",
            },
        )
        task_queue.enqueue(task)
        _process_indexing_task(task)
    stored = task_queue.get_task("task-success")
    assert stored.status == TaskStatus.completed
    assert stored.result["job_id"] == "job-1"
def test_worker_handles_failed_job():
    mock_db = MagicMock()
    mock_service = MagicMock()
    mock_service.start_indexing.side_effect = RuntimeError("git clone failed")
    with patch.object(indexing_worker, "_create_db_session", return_value=mock_db), \
         patch.object(indexing_worker, "IndexingService", return_value=mock_service):
        task = Task(
            task_id="task-fail",
            func=_process_indexing_task,
            args=("task-fail",),
            kwargs={
                "url": "https://github.com/example/repo",
                "branch": "main",
                "project_id": "project-1",
                "repository_id": "repo-1",
            },
        )
        task_queue.enqueue(task)
        _process_indexing_task(task)
    stored = task_queue.get_task("task-fail")
    assert stored.status == TaskStatus.failed
    assert "git clone failed" in stored.error
def test_start_worker_creates_daemon_thread():
    start_worker()
    assert indexing_worker._worker_thread is not None
    assert indexing_worker._worker_thread.is_alive()
    assert indexing_worker._worker_thread.daemon is True
def test_start_worker_idempotent():
    start_worker()
    first_thread = indexing_worker._worker_thread
    start_worker()
    assert indexing_worker._worker_thread is first_thread
def test_stop_worker_sets_event():
    start_worker()
    stop_worker()
    assert indexing_worker._stop_event.is_set()