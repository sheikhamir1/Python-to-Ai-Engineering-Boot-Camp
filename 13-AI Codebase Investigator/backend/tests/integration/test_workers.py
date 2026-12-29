from unittest.mock import MagicMock, patch
import pytest
from app.workers.indexing_worker import _process_indexing_task
from app.workers.task_queue import Task, task_queue
def test_worker_enqueues_task_with_db_session(db_session):
    task = Task(
        task_id="integration-task-1",
        func=_process_indexing_task,
        args=("integration-task-1",),
        kwargs={
            "url": "https://github.com/example/repo",
            "branch": "main",
            "project_id": "project-1",
            "repository_id": "repo-1",
        },
    )
    task_queue.enqueue(task)
    stored = task_queue.get_task("integration-task-1")
    assert stored is not None
    assert stored.status.value == "pending"
def test_worker_task_can_be_retrieved_from_queue(db_session):
    task = Task(
        task_id="integration-task-2",
        func=_process_indexing_task,
        args=("integration-task-2",),
        kwargs={
            "url": "https://github.com/example/repo",
            "branch": "main",
            "project_id": "project-1",
            "repository_id": "repo-1",
        },
    )
    task_queue.enqueue(task)
    retrieved = task_queue.get_task("integration-task-2")
    assert retrieved is not None
    assert retrieved.task_id == "integration-task-2"
    assert retrieved.kwargs["url"] == "https://github.com/example/repo"
    assert "db" not in retrieved.kwargs
def test_worker_queue_supports_multiple_tasks(db_session):
    for i in range(3):
        task = Task(
            task_id=f"integration-task-{i}",
            func=_process_indexing_task,
            args=(f"integration-task-{i}",),
            kwargs={
                "url": "https://github.com/example/repo",
                "branch": "main",
                "project_id": "project-1",
                "repository_id": "repo-1",
            },
        )
        task_queue.enqueue(task)
    for i in range(3):
        stored = task_queue.get_task(f"integration-task-{i}")
        assert stored is not None
        assert stored.status.value == "pending"