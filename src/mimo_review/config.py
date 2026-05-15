"""Configuration management for mimo-review-agent."""
import os
from dataclasses import dataclass, field
from pathlib import Path
import yaml


@dataclass
class ReviewConfig:
    model: str = "mimo-v2.5-reasoning"
    api_base: str = "https://api.xiaomimimo.com/v1"
    api_key: str = ""
    review_depth: str = "standard"  # quick | standard | deep
    max_files: int = 50
    max_chunk_tokens: int = 8000
    ignore_patterns: list[str] = field(default_factory=lambda: ["*.lock", "vendor/**"])
    rules: dict = field(default_factory=lambda: {"security": "strict", "style": "relaxed"})

    @classmethod
    def load(cls, config_path: Path | None = None) -> "ReviewConfig":
        config = cls()
        config.api_key = os.environ.get("MIMO_API_KEY", "")

        if config_path and config_path.exists():
            with open(config_path) as f:
                data = yaml.safe_load(f) or {}
            for k, v in data.items():
                if hasattr(config, k):
                    setattr(config, k, v)

        return config
