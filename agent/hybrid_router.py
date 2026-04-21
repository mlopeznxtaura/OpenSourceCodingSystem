"""Hybrid router to route tasks to template or LLM generator."""

from typing import Any
from agent.task_queue import Task
from agent.template_coder import TemplateCoder
from agent.llm_coder import LLMCoder
from agent.logger import get_logger


logger = get_logger(__name__)


# Mapping of task patterns to template names
TEMPLATE_MAP: dict[str, str] = {
    "pkce": "pkce_rust",
    "pkce_rfc7636": "pkce_rust",
    "oauth_callback": "oauth_callback_python",
    "provider_catalog": "provider_catalog_json",
    "token_keychain": "token_keychain_rust",
    "token_storage": "token_keychain_rust",
}


class HybridRouter:
    """Route tasks to appropriate code generator (template or LLM)."""

    def __init__(self):
        """Initialize hybrid router with template and LLM coders."""
        self.template_coder = TemplateCoder()
        self.llm_coder = LLMCoder()
        self._custom_mappings: dict[str, str] = TEMPLATE_MAP.copy()

    def add_template_mapping(self, task_pattern: str, template_name: str) -> None:
        """Add a custom task-to-template mapping.
        
        Args:
            task_pattern: Pattern to match in task ID or name.
            template_name: Name of template to use.
        """
        self._custom_mappings[task_pattern] = template_name
        logger.debug(f"Added template mapping: {task_pattern} -> {template_name}")

    def route_task(self, task: Task) -> tuple[str, str]:
        """Route a task and generate code.
        
        Args:
            task: Task to route.
            
        Returns:
            Tuple of (generated_code, source) where source is 'template' or 'llm'.
            
        Raises:
            RuntimeError: If code generation fails.
        """
        template_name = self._find_template(task)
        
        if template_name:
            logger.info(f"Routing task {task.id} to template: {template_name}")
            code = self.template_coder.generate(template_name)
            return code, "template"
        else:
            logger.info(f"Routing task {task.id} to LLM")
            language = self._detect_language(task)
            code = self.llm_coder.generate(
                task_id=task.id,
                task_name=task.name,
                description=task.description,
                file_path=task.generated_file or "",
                language=language,
            )
            return code, "llm"

    def _find_template(self, task: Task) -> str | None:
        """Find matching template for a task.
        
        Args:
            task: Task to find template for.
            
        Returns:
            Template name if found, None otherwise.
        """
        task_id_lower = task.id.lower()
        task_name_lower = task.name.lower()
        desc_lower = task.description.lower()
        
        # Check all mappings
        for pattern, template_name in self._custom_mappings.items():
            pattern_lower = pattern.lower()
            
            # Check if pattern matches task ID, name, or description
            if (pattern_lower in task_id_lower or 
                pattern_lower in task_name_lower or 
                pattern_lower in desc_lower):
                
                # Verify template exists
                if self.template_coder.has_template(template_name):
                    return template_name
                else:
                    logger.warning(f"Template {template_name} not found for pattern {pattern}")
        
        return None

    def _detect_language(self, task: Task) -> str:
        """Detect programming language from task.
        
        Args:
            task: Task to detect language for.
            
        Returns:
            Language name (python, rust, javascript, typescript, etc.).
        """
        task_id_lower = task.id.lower()
        file_path = task.generated_file or ""
        
        # Check file extension first
        if file_path.endswith(".py"):
            return "python"
        elif file_path.endswith(".rs"):
            return "rust"
        elif file_path.endswith(".ts") or file_path.endswith(".tsx"):
            return "typescript"
        elif file_path.endswith(".js") or file_path.endswith(".jsx"):
            return "javascript"
        elif file_path.endswith(".json"):
            return "json"
        
        # Check task ID for hints
        if "rust" in task_id_lower or "tauri" in task_id_lower:
            return "rust"
        elif "python" in task_id_lower or "py" in task_id_lower:
            return "python"
        elif "react" in task_id_lower or "jsx" in task_id_lower:
            return "javascript"
        elif "typescript" in task_id_lower or "ts" in task_id_lower:
            return "typescript"
        
        # Default to python
        return "python"

    def should_use_template(self, task: Task) -> bool:
        """Check if a task should use a template.
        
        Args:
            task: Task to check.
            
        Returns:
            True if template should be used, False for LLM.
        """
        return self._find_template(task) is not None

    def close(self):
        """Clean up resources."""
        self.llm_coder.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
