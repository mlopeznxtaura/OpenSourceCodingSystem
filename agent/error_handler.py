"""
NextAura Hybrid Code Generator - Error Handler Module
Centralized error handling with validation rule compliance.
"""

import logging
import traceback
from typing import Dict, Any, Optional, Callable
from functools import wraps
from datetime import datetime

from logger import setup_logger

logger = setup_logger(__name__)


class ValidationError(Exception):
    """Raised when validation rules are violated."""
    
    def __init__(self, message: str, rule_id: int = None, severity: str = 'high'):
        self.message = message
        self.rule_id = rule_id
        self.severity = severity
        super().__init__(self.message)


class SecurityError(Exception):
    """Raised when security vulnerabilities are detected."""
    
    def __init__(self, message: str, vulnerability_type: str = 'unknown'):
        self.message = message
        self.vulnerability_type = vulnerability_type
        super().__init__(self.message)


class ErrorHandler:
    """Centralized error handler with logging and user-safe messages."""
    
    def __init__(self):
        self.error_counts: Dict[str, int] = {}
        self.last_error: Optional[Dict[str, Any]] = None
    
    def handle_exception(
        self, 
        exc: Exception, 
        context: str = 'unknown',
        log_stack_trace: bool = True
    ) -> Dict[str, Any]:
        """Handle an exception and return user-safe error info."""
        error_id = f"{context}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Log full details internally (never expose to users)
        if log_stack_trace:
            logger.error(f"Error {error_id} in {context}: {exc}", exc_info=True)
        else:
            logger.error(f"Error {error_id} in {context}: {exc}")
        
        # Track error counts
        error_type = type(exc).__name__
        self.error_counts[error_type] = self.error_counts.get(error_type, 0) + 1
        self.last_error = {
            'error_id': error_id,
            'type': error_type,
            'context': context,
            'timestamp': datetime.now().isoformat()
        }
        
        # Return user-safe message (no stack traces or sensitive info)
        user_message = self._get_user_safe_message(exc)
        
        return {
            'error_id': error_id,
            'user_message': user_message,
            'type': error_type,
            'recoverable': self._is_recoverable(exc)
        }
    
    def _get_user_safe_message(self, exc: Exception) -> str:
        """Generate a user-safe error message without sensitive details."""
        if isinstance(exc, ValidationError):
            return f"Validation failed: {exc.message}"
        elif isinstance(exc, SecurityError):
            return "Security validation failed. Please review your input."
        elif isinstance(exc, ValueError):
            # Truncate and sanitize - never expose raw error which may contain secrets
            return "Invalid input provided. Please check your request."
        elif isinstance(exc, TimeoutError):
            return "Operation timed out. Please try again."
        elif isinstance(exc, MemoryError):
            return "Out of memory. Please try with smaller input."
        else:
            return "An unexpected error occurred. Please try again."
    
    def _is_recoverable(self, exc: Exception) -> bool:
        """Determine if the error is recoverable."""
        non_recoverable = [MemoryError, SystemExit, KeyboardInterrupt]
        return not any(isinstance(exc, t) for t in non_recoverable)
    
    def get_error_summary(self) -> Dict[str, Any]:
        """Get summary of errors encountered."""
        return {
            'total_errors': sum(self.error_counts.values()),
            'error_counts': dict(self.error_counts),
            'last_error': self.last_error
        }
    
    def reset_counts(self):
        """Reset error counts."""
        self.error_counts.clear()
        self.last_error = None


def validate_input(rule_id: int, severity: str = 'high'):
    """Decorator for input validation with rule compliance."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                error_handler = ErrorHandler()
                result = error_handler.handle_exception(e, context=func.__name__)
                if severity == 'critical':
                    raise ValidationError(result['user_message'], rule_id, severity) from e
                logger.warning(f"Validation warning in {func.__name__}: {result['user_message']}")
                return result
        return wrapper
    return decorator


def secure_operation(vulnerability_check: str = 'general'):
    """Decorator for security-sensitive operations."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except SecurityError as e:
                logger.critical(f"Security violation in {func.__name__}: {e.vulnerability_type}")
                raise
            except Exception as e:
                error_handler = ErrorHandler()
                result = error_handler.handle_exception(e, context=func.__name__)
                raise SecurityError(result['user_message'], vulnerability_check) from e
        return wrapper
    return decorator


# Global error handler instance
global_error_handler = ErrorHandler()


def get_error_handler() -> ErrorHandler:
    """Get the global error handler instance."""
    return global_error_handler
