"""State manager for task_status.json persistence."""

import json
from pathlib import Path
from datetime import datetime
from typing import Any
from agent.task_queue import TaskQueue, Task
from agent.logger import get_logger


logger = get_logger(__name__)


class StateManager:
    """Manage build state in task_status.json."""

    def __init__(self, state_file: str | Path = "task_status.json"):
        """Initialize state manager.
        
        Args:
            state_file: Path to state file.
        """
        self.state_file = Path(state_file)
        self.queue: TaskQueue | None = None
        self.meta: dict[str, Any] = {}

    def load(self) -> bool:
        """Load state from file.
        
        Returns:
            True if loaded successfully, False if file doesn't exist.
        """
        if not self.state_file.exists():
            logger.warning(f"State file not found: {self.state_file}")
            return False
        
        try:
            with open(self.state_file, "r") as f:
                data = json.load(f)
            
            self.meta = data.get("meta", {})
            self.queue = TaskQueue.from_dict(data)
            
            logger.info(f"Loaded state from {self.state_file}: {self.meta.get('totalTasks', 0)} tasks")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load state: {e}")
            return False

    def save(self) -> bool:
        """Save state to file.
        
        Returns:
            True if saved successfully.
        """
        if self.queue is None:
            logger.error("No state to save")
            return False
        
        try:
            # Ensure parent directory exists
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                "version": "1.0",
                "generated": self.meta.get("generated", datetime.now().isoformat()),
                "meta": self.get_meta(),
                "tasks": [task.to_dict() for task in self.queue.tasks.values()],
            }
            
            with open(self.state_file, "w") as f:
                json.dump(data, f, indent=2)
            
            logger.debug(f"Saved state to {self.state_file}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save state: {e}")
            return False

    def initialize(self, tasks: list[dict[str, Any]], project_name: str = "project") -> None:
        """Initialize new state from task list.
        
        Args:
            tasks: List of task dictionaries.
            project_name: Project name.
        """
        task_objects = []
        for task_data in tasks:
            task = Task(
                id=task_data["id"],
                name=task_data["name"],
                description=task_data.get("desc", ""),
                generated_file=task_data.get("generatedFile"),
                dependencies=task_data.get("dependencies", []),
            )
            task_objects.append(task)
        
        self.queue = TaskQueue(task_objects)
        self.meta = {
            "root": project_name,
            "loopActive": False,
            "completedAt": None,
            "totalTasks": len(task_objects),
            "completedTasks": 0,
            "failedTasks": 0,
            "generated": datetime.now().isoformat(),
        }
        
        logger.info(f"Initialized state with {len(task_objects)} tasks")

    def get_meta(self) -> dict[str, Any]:
        """Get current metadata with computed values.
        
        Returns:
            Metadata dictionary.
        """
        if self.queue is None:
            return self.meta
        
        stats = self.queue.get_stats()
        self.meta["completedTasks"] = stats.get("done", 0)
        self.meta["failedTasks"] = stats.get("failed", 0)
        self.meta["totalTasks"] = len(self.queue.tasks)
        
        return self.meta

    def mark_task_complete(self, task_id: str, success: bool = True, 
                           file_hash: str | None = None) -> None:
        """Mark a task as complete.
        
        Args:
            task_id: Task identifier.
            success: Whether task succeeded.
            file_hash: SHA256 hash of generated file.
        """
        if self.queue is None:
            logger.error("No queue loaded")
            return
        
        task = self.queue.get_task(task_id)
        if task:
            self.queue.mark_complete(task_id, success)
            if file_hash:
                task.hash = file_hash
            task.test_passed = success
            logger.debug(f"Marked task {task_id} as {'complete' if success else 'failed'}")

    def mark_task_running(self, task_id: str) -> None:
        """Mark a task as running.
        
        Args:
            task_id: Task identifier.
        """
        if self.queue is None:
            logger.error("No queue loaded")
            return
        
        self.queue.mark_running(task_id)
        logger.debug(f"Marked task {task_id} as running")

    def retry_task(self, task_id: str) -> int:
        """Increment retry count for a task.
        
        Args:
            task_id: Task identifier.
            
        Returns:
            New retry count.
        """
        if self.queue is None:
            logger.error("No queue loaded")
            return 0
        
        return self.queue.increment_retry(task_id)

    def get_next_task(self) -> Task | None:
        """Get next ready task.
        
        Returns:
            Next task to execute, or None.
        """
        if self.queue is None:
            return None
        return self.queue.get_next_task()

    def is_complete(self) -> bool:
        """Check if all tasks are complete.
        
        Returns:
            True if all tasks are done or failed.
        """
        if self.queue is None:
            return False
        
        stats = self.queue.get_stats()
        pending = stats.get("pending", 0) + stats.get("running", 0)
        return pending == 0

    def set_loop_active(self, active: bool) -> None:
        """Set loop active flag.
        
        Args:
            active: Whether loop is active.
        """
        self.meta["loopActive"] = active
        if active:
            logger.info("Build loop started")
        else:
            self.meta["completedAt"] = datetime.now().isoformat()
            logger.info("Build loop completed")

    def get_progress(self) -> dict[str, Any]:
        """Get current progress information.
        
        Returns:
            Progress dictionary with stats.
        """
        meta = self.get_meta()
        total = meta.get("totalTasks", 0)
        completed = meta.get("completedTasks", 0)
        
        return {
            "total": total,
            "completed": completed,
            "failed": meta.get("failedTasks", 0),
            "percent": (completed / total * 100) if total > 0 else 0,
            "is_complete": self.is_complete(),
            "loop_active": meta.get("loopActive", False),
        }

    def get_stats(self) -> dict[str, Any]:
        """Get detailed statistics.
        
        Returns:
            Statistics dictionary.
        """
        if self.queue is None:
            return {}
        
        return {
            "meta": self.get_meta(),
            "queue_stats": self.queue.get_stats(),
            "progress": self.get_progress(),
        }
