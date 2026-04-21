"""Configuration loader for NextAura Hybrid Code Generator."""

import os
from pathlib import Path
from dotenv import load_dotenv


class Config:
    """Load and manage configuration from environment variables."""

    def __init__(self):
        """Initialize configuration by loading .env file."""
        # Load .env from project root
        env_path = Path(__file__).parent.parent / ".env"
        load_dotenv(env_path)

        # Ollama configuration
        self.ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "codellama:7b")

        # Generation settings
        self.output_dir = Path(os.getenv("OUTPUT_DIR", "./output"))
        self.max_retries = int(os.getenv("MAX_RETRIES", "3"))
        self.timeout_seconds = int(os.getenv("TIMEOUT_SECONDS", "60"))
        self.rate_limit_delay = float(os.getenv("RATE_LIMIT_DELAY", "0.5"))

        # Validation settings
        self.enable_syntax_check = os.getenv("ENABLE_SYNTAX_CHECK", "true").lower() == "true"
        self.enable_security_audit = os.getenv("ENABLE_SECURITY_AUDIT", "true").lower() == "true"

        # Logging
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.log_file = os.getenv("LOG_FILE", "agent.log")

    @property
    def ollama_url(self) -> str:
        """Get full Ollama API URL."""
        return f"{self.ollama_host}/api/generate"

    def validate(self) -> bool:
        """Validate configuration is complete.
        
        Returns:
            True if configuration is valid, raises ValueError otherwise.
        """
        if not self.ollama_host:
            raise ValueError("OLLAMA_HOST must be set")
        if not self.ollama_model:
            raise ValueError("OLLAMA_MODEL must be set")
        if self.max_retries < 0:
            raise ValueError("MAX_RETRIES must be non-negative")
        if self.timeout_seconds <= 0:
            raise ValueError("TIMEOUT_SECONDS must be positive")
        return True

    def __repr__(self) -> str:
        """Return string representation of config."""
        return (
            f"Config(ollama_host={self.ollama_host}, "
            f"ollama_model={self.ollama_model}, "
            f"output_dir={self.output_dir})"
        )


# Global config instance
_config: Config | None = None


def get_config() -> Config:
    """Get or create global configuration instance.
    
    Returns:
        Config instance with loaded environment variables.
    """
    global _config
    if _config is None:
        _config = Config()
        _config.validate()
    return _config


def reload_config() -> Config:
    """Reload configuration from environment.
    
    Returns:
        Fresh Config instance.
    """
    global _config
    _config = Config()
    _config.validate()
    return _config
