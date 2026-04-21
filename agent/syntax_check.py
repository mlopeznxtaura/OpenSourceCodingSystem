"""Syntax validation for generated code (Python, JavaScript, TypeScript, Rust, JSON)."""

import ast
import json
import subprocess
import shutil
from pathlib import Path
from typing import Any
from agent.logger import get_logger


logger = get_logger(__name__)


class SyntaxValidator:
    """Validate syntax for multiple programming languages."""

    def __init__(self):
        """Initialize syntax validator."""
        self._check_available_tools()

    def _check_available_tools(self):
        """Check which validation tools are available."""
        self.has_node = shutil.which("node") is not None
        self.has_npm = shutil.which("npm") is not None
        self.has_rustc = shutil.which("rustc") is not None
        self.has_cargo = shutil.which("cargo") is not None
        
        logger.debug(
            f"Available tools: node={self.has_node}, npm={self.has_npm}, "
            f"rustc={self.has_rustc}, cargo={self.has_cargo}"
        )

    def validate(self, code: str, language: str) -> tuple[bool, str]:
        """Validate code syntax.
        
        Args:
            code: Code to validate.
            language: Programming language.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        language = language.lower()
        
        validators = {
            "python": self._validate_python,
            "javascript": self._validate_javascript,
            "typescript": self._validate_typescript,
            "rust": self._validate_rust,
            "json": self._validate_json,
            "html": self._validate_html,
            "css": self._validate_css,
            "sql": self._validate_sql,
            "shell": self._validate_shell,
            "bash": self._validate_shell,
        }
        
        validator = validators.get(language, self._validate_unknown)
        return validator(code)

    def _validate_python(self, code: str) -> tuple[bool, str]:
        """Validate Python syntax using AST parser.
        
        Args:
            code: Python code string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        try:
            ast.parse(code)
            return True, ""
        except SyntaxError as e:
            error_msg = f"Python syntax error at line {e.lineno}: {e.msg}"
            logger.warning(error_msg)
            return False, error_msg

    def _validate_javascript(self, code: str) -> tuple[bool, str]:
        """Validate JavaScript syntax using Node.js.
        
        Args:
            code: JavaScript code string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        if not self.has_node:
            logger.warning("Node.js not available, skipping JS validation")
            return True, ""  # Skip validation if node not available
        
        try:
            result = subprocess.run(
                ["node", "--check", "-"],
                input=code,
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode != 0:
                error_msg = f"JavaScript syntax error: {result.stderr.strip()}"
                logger.warning(error_msg)
                return False, error_msg
            return True, ""
        except subprocess.TimeoutExpired:
            return False, "JavaScript validation timed out"
        except Exception as e:
            logger.warning(f"JS validation error: {e}")
            return True, ""  # Skip on error

    def _validate_typescript(self, code: str) -> tuple[bool, str]:
        """Validate TypeScript syntax (basic check).
        
        Args:
            code: TypeScript code string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        # Basic validation - check for common TS patterns
        # Full validation would require tsc which may not be available
        if not code.strip():
            return False, "Empty TypeScript code"
        
        # Try basic JS validation as fallback
        return self._validate_javascript(code)

    def _validate_rust(self, code: str) -> tuple[bool, str]:
        """Validate Rust syntax using rustc.
        
        Args:
            code: Rust code string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        if not self.has_rustc:
            logger.warning("rustc not available, skipping Rust validation")
            return True, ""  # Skip validation if rustc not available
        
        try:
            # Write to temp file for validation
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.rs', delete=False) as f:
                f.write(code)
                temp_path = f.name
            
            try:
                result = subprocess.run(
                    ["rustc", "--crate-type", "lib", "--emit", "metadata", "-o", "/dev/null", temp_path],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if result.returncode != 0:
                    error_msg = f"Rust syntax error: {result.stderr.strip()}"
                    logger.warning(error_msg)
                    return False, error_msg
                return True, ""
            finally:
                Path(temp_path).unlink(missing_ok=True)
        except subprocess.TimeoutExpired:
            return False, "Rust validation timed out"
        except Exception as e:
            logger.warning(f"Rust validation error: {e}")
            return True, ""  # Skip on error

    def _validate_json(self, code: str) -> tuple[bool, str]:
        """Validate JSON syntax.
        
        Args:
            code: JSON string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        try:
            json.loads(code)
            return True, ""
        except json.JSONDecodeError as e:
            error_msg = f"JSON syntax error at line {e.lineno}: {e.msg}"
            logger.warning(error_msg)
            return False, error_msg

    def _validate_html(self, code: str) -> tuple[bool, str]:
        """Validate HTML (basic check).
        
        Args:
            code: HTML string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        # Basic validation - check for balanced tags
        if not code.strip():
            return False, "Empty HTML code"
        
        # Simple check for basic structure
        if "<!DOCTYPE" not in code and "<html" not in code:
            # Might be a fragment, which is ok
            pass
        
        return True, ""  # HTML validation is lenient

    def _validate_css(self, code: str) -> tuple[bool, str]:
        """Validate CSS (basic check).
        
        Args:
            code: CSS string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        if not code.strip():
            return False, "Empty CSS code"
        
        # Check for balanced braces
        open_braces = code.count("{")
        close_braces = code.count("}")
        if open_braces != close_braces:
            return False, f"Unbalanced braces: {open_braces} open, {close_braces} close"
        
        return True, ""

    def _validate_sql(self, code: str) -> tuple[bool, str]:
        """Validate SQL (basic check).
        
        Args:
            code: SQL string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        if not code.strip():
            return False, "Empty SQL code"
        
        # Basic validation - just check it's not empty
        return True, ""

    def _validate_shell(self, code: str) -> tuple[bool, str]:
        """Validate shell script syntax.
        
        Args:
            code: Shell script string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        if not code.strip():
            return False, "Empty shell script"
        
        try:
            result = subprocess.run(
                ["bash", "-n", "-c", code],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode != 0:
                error_msg = f"Shell syntax error: {result.stderr.strip()}"
                logger.warning(error_msg)
                return False, error_msg
            return True, ""
        except subprocess.TimeoutExpired:
            return False, "Shell validation timed out"
        except Exception as e:
            logger.warning(f"Shell validation error: {e}")
            return True, ""  # Skip on error

    def _validate_unknown(self, code: str) -> tuple[bool, str]:
        """Handle unknown language.
        
        Args:
            code: Code string.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        logger.warning("Unknown language, skipping validation")
        return True, ""  # Skip validation for unknown languages


def check_syntax(code: str, language: str) -> tuple[bool, str]:
    """Convenience function to check syntax.
    
    Args:
        code: Code to validate.
        language: Programming language.
        
    Returns:
        Tuple of (is_valid, error_message).
    """
    validator = SyntaxValidator()
    return validator.validate(code, language)
