"""LLM code generator using Ollama API."""

import json
import httpx
from typing import Any
from agent.config import get_config
from agent.logger import get_logger


logger = get_logger(__name__)


class LLMPromptBuilder:
    """Build prompts for code generation tasks."""

    SYSTEM_PROMPT = """You are an expert code generator. Generate clean, secure, well-documented code.

Requirements:
- Follow language best practices and style guides
- Include error handling and input validation
- Add inline comments and docstrings
- Never include hardcoded secrets or credentials
- Use parameterized queries for database operations
- Generate only the requested code, no explanations outside comments

Output ONLY the code, nothing else."""

    @classmethod
    def build_prompt(cls, task_id: str, task_name: str, description: str, 
                     file_path: str, language: str, context: str = "") -> str:
        """Build a complete prompt for code generation.
        
        Args:
            task_id: Unique task identifier.
            task_name: Human-readable task name.
            description: Task description.
            file_path: Target file path for generated code.
            language: Programming language.
            context: Additional context (related files, requirements).
            
        Returns:
            Complete prompt string.
        """
        prompt = f"""Task: {task_name}
ID: {task_id}
Description: {description}
Target File: {file_path}
Language: {language}
"""
        if context:
            prompt += f"\nContext:\n{context}\n"
        
        prompt += "\nGenerate the complete code for this task."
        return prompt


class LLMCoder:
    """Generate code using Ollama LLM API."""

    def __init__(self):
        """Initialize LLM coder with configuration."""
        self.config = get_config()
        self.client = httpx.Client(timeout=self.config.timeout_seconds)

    def generate(self, task_id: str, task_name: str, description: str,
                 file_path: str, language: str, context: str = "") -> str:
        """Generate code for a task using the LLM.
        
        Args:
            task_id: Unique task identifier.
            task_name: Human-readable task name.
            description: Task description.
            file_path: Target file path.
            language: Programming language.
            context: Additional context.
            
        Returns:
            Generated code string.
            
        Raises:
            RuntimeError: If generation fails.
        """
        prompt = LLMPromptBuilder.build_prompt(
            task_id, task_name, description, file_path, language, context
        )

        payload = {
            "model": self.config.ollama_model,
            "prompt": prompt,
            "system": LLMPromptBuilder.SYSTEM_PROMPT,
            "stream": False,
            "options": {
                "temperature": 0.2,  # Low temperature for deterministic code
                "top_p": 0.9,
            }
        }

        logger.debug(f"Sending generation request for task {task_id}")
        
        try:
            response = self.client.post(
                self.config.ollama_url,
                json=payload,
                headers={"Content-Type": "application/json"},
            )
            response.raise_for_status()
            
            result = response.json()
            code = result.get("response", "")
            
            if not code:
                raise RuntimeError("Empty response from LLM")
            
            # Clean up code - extract from markdown blocks if present
            code = self._extract_code(code)
            
            logger.info(f"Generated {len(code)} characters for task {task_id}")
            return code
            
        except httpx.HTTPError as e:
            logger.error(f"HTTP error during generation: {e}")
            raise RuntimeError(f"LLM API request failed: {e}")
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            raise RuntimeError(f"Invalid JSON response from LLM: {e}")
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            raise RuntimeError(f"Code generation failed: {e}")

    def _extract_code(self, text: str) -> str:
        """Extract code from markdown blocks if present.
        
        Args:
            text: Raw LLM response.
            
        Returns:
            Extracted code without markdown formatting.
        """
        # Handle markdown code blocks
        if "```" in text:
            parts = text.split("```")
            # Usually code is in the second block (index 1)
            if len(parts) >= 3:
                # Remove language identifier from first line
                code = parts[1]
                if "\n" in code:
                    code = code.split("\n", 1)[1]
                return code.strip()
        
        return text.strip()

    def validate_response(self, code: str, language: str) -> bool:
        """Basic validation of generated code.
        
        Args:
            code: Generated code.
            language: Programming language.
            
        Returns:
            True if code passes basic validation.
        """
        if not code or len(code) < 10:
            logger.warning("Generated code too short")
            return False
        
        # Check for common error patterns
        error_patterns = [
            "error:",
            "Error:",
            "ERROR:",
            "Traceback",
            "Exception:",
        ]
        
        for pattern in error_patterns:
            if pattern in code:
                logger.warning(f"Potential error pattern found: {pattern}")
                return False
        
        return True

    def close(self):
        """Close HTTP client."""
        self.client.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
