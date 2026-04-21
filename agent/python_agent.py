"""Main agent loop entry point for NextAura Hybrid Code Generator."""

import argparse
import sys
from pathlib import Path
from datetime import datetime
from agent.config import get_config, reload_config
from agent.logger import get_logger, setup_logger
from agent.task_queue import Task
from agent.hybrid_router import HybridRouter
from agent.file_writer import FileWriter
from agent.syntax_check import SyntaxValidator
from agent.state_manager import StateManager
from agent.logger import LogContext


logger = get_logger(__name__)


class PythonAgent:
    """Main agent loop for code generation."""

    def __init__(self, state_file: str = "task_status.json"):
        """Initialize agent.
        
        Args:
            state_file: Path to task status file.
        """
        self.config = get_config()
        self.state = StateManager(state_file)
        self.router: HybridRouter | None = None
        self.file_writer: FileWriter | None = None
        self.validator = SyntaxValidator()

    def run(self, dag_file: str | None = None, resume: bool = False,
            single_task: str | None = None) -> bool:
        """Run the agent loop.
        
        Args:
            dag_file: Optional path to DAG JSON file to initialize.
            resume: Whether to resume from existing state.
            single_task: Optional task ID to run only that task.
            
        Returns:
            True if all tasks completed successfully.
        """
        with LogContext(logger, "agent_run"):
            # Load or initialize state
            if dag_file and not resume:
                self._initialize_from_dag(dag_file)
            elif not self.state.load():
                if not dag_file:
                    logger.error("No state file found and no DAG provided")
                    return False
            
            if self.state.queue is None:
                logger.error("No tasks loaded")
                return False
            
            # Initialize components
            self.router = HybridRouter()
            self.file_writer = FileWriter()
            
            # Start loop
            self.state.set_loop_active(True)
            self.state.save()
            
            success = True
            
            if single_task:
                # Run single task mode
                success = self._run_single_task(single_task)
            else:
                # Run full loop
                success = self._run_loop()
            
            # Cleanup
            if self.router:
                self.router.close()
            
            self.state.set_loop_active(False)
            self.state.save()
            
            # Print summary
            self._print_summary()
            
            return success

    def _initialize_from_dag(self, dag_file: str) -> None:
        """Initialize state from DAG file.
        
        Args:
            dag_file: Path to DAG JSON file.
        """
        import json
        
        with open(dag_file, "r") as f:
            data = json.load(f)
        
        tasks = data.get("tasks", [])
        project_name = data.get("meta", {}).get("root", "project")
        
        self.state.initialize(tasks, project_name)
        self.state.save()
        logger.info(f"Initialized from DAG: {dag_file}")

    def _run_loop(self) -> bool:
        """Run main agent loop.
        
        Returns:
            True if all tasks completed successfully.
        """
        max_iterations = 1000  # Safety limit
        iteration = 0
        
        while not self.state.is_complete() and iteration < max_iterations:
            iteration += 1
            
            # Get next ready task
            task = self.state.get_next_task()
            if not task:
                logger.warning("No ready tasks found, checking for blocked tasks")
                break
            
            # Execute task
            task_success = self._execute_task(task)
            
            # Update state
            if task_success:
                self.state.mark_task_complete(task.id, True)
            else:
                # Check retries
                retries = self.state.retry_task(task.id)
                if retries >= self.config.max_retries:
                    self.state.mark_task_complete(task.id, False)
                    logger.error(f"Task {task.id} failed after {retries} retries")
                else:
                    logger.warning(f"Task {task.id} will be retried (attempt {retries + 1})")
            
            # Save progress
            self.state.save()
        
        if iteration >= max_iterations:
            logger.error("Max iterations reached, stopping loop")
            return False
        
        return self.state.get_progress()["failed"] == 0

    def _run_single_task(self, task_id: str) -> bool:
        """Run a single task.
        
        Args:
            task_id: Task ID to execute.
            
        Returns:
            True if task succeeded.
        """
        task = self.state.queue.get_task(task_id) if self.state.queue else None
        if not task:
            logger.error(f"Task not found: {task_id}")
            return False
        
        return self._execute_task(task)

    def _execute_task(self, task: Task) -> bool:
        """Execute a single task.
        
        Args:
            task: Task to execute.
            
        Returns:
            True if task succeeded.
        """
        with LogContext(logger, "execute_task", task_id=task.id):
            self.state.mark_task_running(task.id)
            
            try:
                # Route and generate code
                if not self.router:
                    raise RuntimeError("Router not initialized")
                
                code, source = self.router.route_task(task)
                logger.info(f"Generated code from {source} for task {task.id}")
                
                # Validate syntax
                if self.config.enable_syntax_check:
                    language = self.router._detect_language(task)
                    is_valid, error_msg = self.validator.validate(code, language)
                    
                    if not is_valid:
                        logger.error(f"Syntax validation failed: {error_msg}")
                        return False
                
                # Determine output path
                if not task.generated_file:
                    task.generated_file = self._infer_file_path(task)
                
                # Write file
                if not self.file_writer:
                    raise RuntimeError("FileWriter not initialized")
                
                file_path = self.file_writer.write(
                    task.generated_file,
                    code,
                    create_dirs=True,
                    overwrite=True
                )
                
                # Compute hash
                file_hash = self.file_writer.compute_hash(file_path)
                task.hash = file_hash
                
                logger.info(f"Successfully wrote {file_path}")
                return True
                
            except Exception as e:
                logger.error(f"Task execution failed: {e}", exc_info=True)
                return False

    def _infer_file_path(self, task: Task) -> str:
        """Infer file path from task.
        
        Args:
            task: Task to infer path for.
            
        Returns:
            Inferred file path.
        """
        # Default paths based on task patterns
        task_id_lower = task.id.lower()
        
        if "pkce" in task_id_lower:
            return "src-tauri/src/auth/pkce.rs"
        elif "oauth_callback" in task_id_lower:
            return "src/utils/oauth_callback.py"
        elif "provider_catalog" in task_id_lower:
            return "src/data/providers.json"
        elif "token_keychain" in task_id_lower or "token_storage" in task_id_lower:
            return "src-tauri/src/auth/token_keychain.rs"
        elif "react" in task_id_lower or "component" in task_id_lower:
            return f"src/components/{task.name.replace(' ', '_')}.jsx"
        elif "rust" in task_id_lower or "tauri" in task_id_lower:
            return f"src-tauri/src/{task.name.replace(' ', '_').lower()}.rs"
        elif "python" in task_id_lower or "py" in task_id_lower:
            return f"src/{task.name.replace(' ', '_').lower()}.py"
        
        # Default fallback
        return f"generated/{task.id.replace('.', '/')}.txt"

    def _print_summary(self) -> None:
        """Print build summary."""
        stats = self.state.get_stats()
        progress = stats.get("progress", {})
        
        print("\n" + "=" * 60)
        print("BUILD SUMMARY")
        print("=" * 60)
        print(f"Total tasks:     {progress.get('total', 0)}")
        print(f"Completed:       {progress.get('completed', 0)}")
        print(f"Failed:          {progress.get('failed', 0)}")
        print(f"Success rate:    {progress.get('percent', 0):.1f}%")
        print(f"Status:          {'SUCCESS' if progress.get('failed', 0) == 0 else 'PARTIAL'}")
        print("=" * 60 + "\n")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="NextAura Hybrid Code Generator Agent"
    )
    parser.add_argument(
        "--dag",
        type=str,
        help="Path to DAG JSON file for initialization"
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from existing state"
    )
    parser.add_argument(
        "--task",
        type=str,
        help="Run a single task by ID"
    )
    parser.add_argument(
        "--state",
        type=str,
        default="task_status.json",
        help="Path to state file (default: task_status.json)"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logger(level="INFO")
    
    # Run agent
    agent = PythonAgent(state_file=args.state)
    success = agent.run(
        dag_file=args.dag,
        resume=args.resume,
        single_task=args.task
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
