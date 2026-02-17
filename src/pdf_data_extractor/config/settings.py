"""Production-ready configuration management with environment variable support."""

import os
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import yaml

    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


class Settings:
    """Centralized configuration management with environment variable support."""

    def __init__(self, config_file: Optional[Path] = None):
        """
        Initialize settings from config file and environment variables.

        Args:
            config_file: Optional path to config YAML file
        """
        self._base_dir = Path(__file__).parent.parent.parent.parent
        self._config_file = config_file or (self._base_dir / "config.yaml")
        self._config: Dict[str, Any] = {}
        self._load_config()

    def _load_config(self) -> None:
        """Load configuration from file and environment variables."""
        # Default configuration
        self._config = {
            "default_pdf": str(
                self._base_dir / "PDF book file 2017v2ab (15th Jan. 2019)_ Final.pdf"
            ),
            "default_output": str(self._base_dir / "PDF_extracted_tables.xlsx"),
            "merge_from": "Page_15_Table_1",
            "export_format": "excel",
            "no_merge": False,
            "page_range": None,
            "resume_on_error": True,
            "infer_types": True,
            "drop_empty_columns": False,
            "deduplicate": False,
            "log_level": "INFO",
            "log_file": None,
            "max_file_size_mb": 100,
            "timeout_seconds": 300,
        }

        # Load from YAML file if available
        if YAML_AVAILABLE and self._config_file.exists():
            try:
                with open(self._config_file, encoding="utf-8") as f:
                    file_config = yaml.safe_load(f) or {}
                for key, value in file_config.items():
                    if value is not None and key in self._config:
                        if key in ["default_pdf", "default_output", "log_file"]:
                            p = Path(value)
                            if not p.is_absolute():
                                p = self._base_dir / p
                            self._config[key] = str(p)
                        else:
                            self._config[key] = value
            except Exception:
                pass  # Use defaults if config file is invalid

        # Override with environment variables (prefixed with PDF_EXTRACT_)
        env_prefix = "PDF_EXTRACT_"
        for key in self._config:
            env_key = f"{env_prefix}{key.upper()}"
            env_value = os.getenv(env_key)
            if env_value is not None:
                # Convert string to appropriate type
                if isinstance(self._config[key], bool):
                    self._config[key] = env_value.lower() in ("true", "1", "yes")
                elif isinstance(self._config[key], int):
                    try:
                        self._config[key] = int(env_value)
                    except ValueError:
                        pass
                elif isinstance(self._config[key], float):
                    try:
                        self._config[key] = float(env_value)
                    except ValueError:
                        pass
                else:
                    self._config[key] = env_value

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.

        Args:
            key: Configuration key
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        return self._config.get(key, default)

    @property
    def log_level(self) -> str:
        """Get log level."""
        return self._config.get("log_level", "INFO")

    @property
    def log_file(self) -> Optional[Path]:
        """Get log file path."""
        log_file = self._config.get("log_file")
        return Path(log_file) if log_file else None

    @property
    def max_file_size_mb(self) -> int:
        """Get maximum file size in MB."""
        return self._config.get("max_file_size_mb", 100)

    @property
    def timeout_seconds(self) -> int:
        """Get processing timeout in seconds."""
        return self._config.get("timeout_seconds", 300)


def load_settings(config_file: Optional[Path] = None) -> Settings:
    """
    Load settings instance.

    Args:
        config_file: Optional path to config file

    Returns:
        Settings instance
    """
    return Settings(config_file)
