"""Task queue management with DAG-based topological sorting."""

import json
from pathlib import Path
from typing import Any
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class Task:
    """Represents a single generation task."""

    id: str
    name: str
    description: str
    status: str = "pending"  # pending, running, done, blocked, failed
    generated_file: str | None = None
    hash: str | None = None
    test_passed: bool = False
    retries: int = 0
    result: str | None = None
    dependencies: list[str] = field(default_factory=list)
    updated_at: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert task to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "desc": self.description,
            "status": self.status,
            "generatedFile": self.generated_file,
            "hash": self.hash,
            "testPassed": self.test_passed,
            "retries": self.retries,
            "result": self.result,
            "updatedAt": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        """Create Task from dictionary."""
        return cls(
            id=data["id"],
            name=data["name"],
            description=data.get("desc", ""),
            status=data.get("status", "pending"),
            generated_file=data.get("generatedFile"),
            hash=data.get("hash"),
            test_passed=data.get("testPassed", False),
            retries=data.get("retries", 0),
            result=data.get("result"),
            dependencies=data.get("dependencies", []),
            updated_at=data.get("updatedAt"),
        )


class TaskQueue:
    """Manage task queue with DAG-based topological sorting."""

    def __init__(self, tasks: list[Task] | None = None):
        """Initialize task queue.
        
        Args:
            tasks: Optional list of initial tasks.
        """
        self.tasks: dict[str, Task] = {}
        self.dependencies: dict[str, set[str]] = defaultdict(set)
        self.dependents: dict[str, set[str]] = defaultdict(set)
        
        if tasks:
            for task in tasks:
                self.add_task(task)

    def add_task(self, task: Task) -> None:
        """Add a task to the queue.
        
        Args:
            task: Task to add.
        """
        self.tasks[task.id] = task
        
        # Build dependency graph
        for dep_id in task.dependencies:
            self.dependencies[task.id].add(dep_id)
            self.dependents[dep_id].add(task.id)

    def get_task(self, task_id: str) -> Task | None:
        """Get task by ID.
        
        Args:
            task_id: Task identifier.
            
        Returns:
            Task if found, None otherwise.
        """
        return self.tasks.get(task_id)

    def get_pending_tasks(self) -> list[Task]:
        """Get all pending tasks.
        
        Returns:
            List of pending tasks.
        """
        return [t for t in self.tasks.values() if t.status == "pending"]

    def get_ready_tasks(self) -> list[Task]:
        """Get tasks that are ready to execute (all dependencies met).
        
        Returns:
            List of ready tasks.
        """
        ready = []
        for task in self.get_pending_tasks():
            if self._are_dependencies_met(task):
                ready.append(task)
        return ready

    def _are_dependencies_met(self, task: Task) -> bool:
        """Check if all dependencies for a task are completed.
        
        Args:
            task: Task to check.
            
        Returns:
            True if all dependencies are met, False otherwise.
        """
        for dep_id in task.dependencies:
            dep_task = self.tasks.get(dep_id)
            if not dep_task or dep_task.status != "done":
                return False
        return True

    def get_next_task(self) -> Task | None:
        """Get the next task to execute using topological sort.
        
        Returns:
            Next ready task, or None if no tasks are ready.
        """
        ready_tasks = self.get_ready_tasks()
        if not ready_tasks:
            return None
        # Return first ready task (could be enhanced with priority)
        return ready_tasks[0]

    def topological_sort(self) -> list[Task]:
        """Perform topological sort on all tasks.
        
        Returns:
            List of tasks in execution order.
        """
        # Kahn's algorithm
        in_degree = {task.id: len(task.dependencies) for task in self.tasks.values()}
        queue = [task for task in self.tasks.values() if in_degree[task.id] == 0]
        result = []

        while queue:
            task = queue.pop(0)
            result.append(task)
            
            for dependent_id in self.dependents[task.id]:
                in_degree[dependent_id] -= 1
                if in_degree[dependent_id] == 0:
                    dep_task = self.tasks.get(dependent_id)
                    if dep_task:
                        queue.append(dep_task)

        # Check for cycles
        if len(result) != len(self.tasks):
            raise ValueError("Circular dependency detected in task graph")

        return result

    def mark_complete(self, task_id: str, success: bool = True) -> None:
        """Mark a task as complete.
        
        Args:
            task_id: Task identifier.
            success: Whether task completed successfully.
        """
        task = self.tasks.get(task_id)
        if task:
            from datetime import datetime
            task.updated_at = datetime.now().isoformat()
            task.status = "done" if success else "failed"

    def mark_running(self, task_id: str) -> None:
        """Mark a task as running.
        
        Args:
            task_id: Task identifier.
        """
        task = self.tasks.get(task_id)
        if task:
            task.status = "running"

    def increment_retry(self, task_id: str) -> int:
        """Increment retry count for a task.
        
        Args:
            task_id: Task identifier.
            
        Returns:
            New retry count.
        """
        task = self.tasks.get(task_id)
        if task:
            task.retries += 1
            task.status = "pending"
            return task.retries
        return 0

    def get_stats(self) -> dict[str, int]:
        """Get queue statistics.
        
        Returns:
            Dictionary with task counts by status.
        """
        stats = defaultdict(int)
        for task in self.tasks.values():
            stats[task.status] += 1
        return dict(stats)

    def to_dict(self) -> dict[str, Any]:
        """Convert queue to dictionary for JSON serialization."""
        return {
            "tasks": [task.to_dict() for task in self.tasks.values()],
            "stats": self.get_stats(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskQueue":
        """Create TaskQueue from dictionary."""
        tasks = [Task.from_dict(t) for t in data.get("tasks", [])]
        return cls(tasks)


def load_task_queue(file_path: str | Path) -> TaskQueue:
    """Load task queue from JSON file.
    
    Args:
        file_path: Path to task_status.json file.
        
    Returns:
        Loaded TaskQueue instance.
    """
    with open(file_path, "r") as f:
        data = json.load(f)
    return TaskQueue.from_dict(data)


def save_task_queue(queue: TaskQueue, file_path: str | Path) -> None:
    """Save task queue to JSON file.
    
    Args:
        queue: TaskQueue to save.
        file_path: Path to output file.
    """
    with open(file_path, "w") as f:
        json.dump(queue.to_dict(), f, indent=2)
