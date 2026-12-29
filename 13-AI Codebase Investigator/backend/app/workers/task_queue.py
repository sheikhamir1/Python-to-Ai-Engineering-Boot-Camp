import logging
import queue
import threading
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Optional

logger = logging.getLogger("ai_codebase_investigator")


class TaskStatus(str, Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"


@dataclass
class Task:
    task_id: str
    func: Callable[..., Any]
    args: tuple = field(default_factory=tuple)
    kwargs: dict = field(default_factory=dict)
    status: TaskStatus = TaskStatus.pending
    result: Any = None
    error: Optional[str] = None


class TaskQueue:
    def __init__(self) -> None:
        self._queue: queue.Queue[Task] = queue.Queue()
        self._tasks: dict[str, Task] = {}
        self._lock = threading.Lock()

    def enqueue(self, task: Task) -> None:
        with self._lock:
            self._tasks[task.task_id] = task
        self._queue.put(task)
        logger.debug("task enqueued task_id=%s queue_size=%s", task.task_id, self._queue.qsize())

    def dequeue(self) -> Optional[Task]:
        try:
            task = self._queue.get_nowait()
            task.status = TaskStatus.running
            return task
        except queue.Empty:
            return None

    def get_task(self, task_id: str) -> Optional[Task]:
        with self._lock:
            return self._tasks.get(task_id)

    def mark_completed(self, task_id: str, result: Any) -> None:
        with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task.status = TaskStatus.completed
                task.result = result

    def mark_failed(self, task_id: str, error: str) -> None:
        with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task.status = TaskStatus.failed
                task.error = error

    def task_done(self, task: Task) -> None:
        self._queue.task_done()


task_queue = TaskQueue()
