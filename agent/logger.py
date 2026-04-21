"""Logging setup for NextAura Hybrid Code Generator."""

import logging
import sys
from pathlib import Path
from datetime import datetime


def setup_logger(
    name: str = "nextaura",
    log_file: str | None = None,
    level: str = "INFO",
) -> logging.Logger:
    """Set up and return a configured logger.
    
    Args:
        name: Logger name (default: "nextaura")
        log_file: Optional path to log file. If None, only console output.
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance.
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # Clear existing handlers to avoid duplicates
    logger.handlers.clear()

    # Create formatter with timestamp and module info
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler (always enabled)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.DEBUG)
    logger.addHandler(console_handler)

    # File handler (optional)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path)
        file_handler.setFormatter(formatter)
        file_handler.setLevel(logging.DEBUG)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str = "nextaura") -> logging.Logger:
    """Get or create a logger with the given name.
    
    Args:
        name: Logger name.
    
    Returns:
        Logger instance.
    """
    logger = logging.getLogger(name)
    
    # If logger has no handlers, set it up with defaults
    if not logger.handlers:
        from agent.config import get_config
        
        try:
            config = get_config()
            logger = setup_logger(
                name=name,
                log_file=config.log_file if config.log_file else None,
                level=config.log_level,
            )
        except Exception:
            # Fallback if config not available
            logger = setup_logger(name=name, level="INFO")
    
    return logger


class LogContext:
    """Context manager for structured logging."""

    def __init__(self, logger: logging.Logger, operation: str, **kwargs):
        """Initialize logging context.
        
        Args:
            logger: Logger instance.
            operation: Operation name for context.
            **kwargs: Additional context data to log.
        """
        self.logger = logger
        self.operation = operation
        self.context = kwargs
        self.start_time = None

    def __enter__(self):
        """Enter context - log start."""
        self.start_time = datetime.now()
        self.logger.info(
            f"Starting {self.operation}",
            extra={"context": self.context},
        )
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context - log completion or error."""
        duration = (datetime.now() - self.start_time).total_seconds()
        
        if exc_type is None:
            self.logger.info(
                f"Completed {self.operation} in {duration:.2f}s",
                extra={"context": self.context, "duration": duration},
            )
        else:
            self.logger.error(
                f"Failed {self.operation} after {duration:.2f}s: {exc_val}",
                extra={"context": self.context, "error": str(exc_val)},
                exc_info=True,
            )
        return False  # Don't suppress exceptions
