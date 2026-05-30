"""Configuration management for Orbiter."""

import os
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG_DIR = Path.home() / ".orbiter"
DEFAULT_CONFIG_FILE = DEFAULT_CONFIG_DIR / "config.yaml"

DEFAULT_CONFIG = {
    "llm": {
        "provider": "anthropic",
        "model": "claude-sonnet-4-20250514",
        "api_key": None,
    },
    "content": {
        "default_language": "zh",
        "default_tone": "professional",  # professional | casual | academic | storytelling
        "default_audience": "tech",  # tech | general | business | academic
        "source_format": "markdown",  # markdown | plain
    },
    "platforms": {
        "weixin": {
            "enabled": True,
            "max_length": 20000,
            "style": "professional",
            "include_cover": True,
            "html_template": "default",
        },
        "xiaohongshu": {
            "enabled": True,
            "max_length": 1000,
            "max_images": 9,
            "style": "engaging",
            "emoji_density": "high",
            "hashtag_count": 5,
        },
        "twitter": {
            "enabled": True,
            "max_length": 280,
            "thread_mode": True,  # Split into thread if over limit
            "max_tweets": 10,
            "include_media": True,
        },
        "zhihu": {
            "enabled": True,
            "max_length": 10000,
            "style": "analytical",
            "include_references": True,
        },
        "linkedin": {
            "enabled": True,
            "max_length": 3000,
            "style": "professional",
            "include_hashtags": True,
            "hashtag_count": 5,
        },
        "reddit": {
            "enabled": True,
            "max_length": 10000,
            "style": "casual",
            "include_tldr": True,
            "target_subreddit": None,
        },
    },
    "output": {
        "dir": str(DEFAULT_CONFIG_DIR / "output"),
        "preview_format": "terminal",  # terminal | html
        "save_all": True,
    },
}


class Config:
    """Manages Orbiter configuration."""

    def __init__(self, config_path: str | None = None):
        self.path = Path(config_path) if config_path else DEFAULT_CONFIG_FILE
        self._data: dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        if self.path.exists():
            with open(self.path) as f:
                user_config = yaml.safe_load(f) or {}
            self._data = self._deep_merge(DEFAULT_CONFIG, user_config)
        else:
            self._data = DEFAULT_CONFIG.copy()
            self._data["llm"]["api_key"] = os.environ.get("ANTHROPIC_API_KEY", "")

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "w") as f:
            yaml.dump(self._data, f, default_flow_style=False, allow_unicode=True)

    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split(".")
        value = self._data
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        keys = key.split(".")
        data = self._data
        for k in keys[:-1]:
            data = data.setdefault(k, {})
        data[keys[-1]] = value

    @property
    def api_key(self) -> str:
        key = self.get("llm.api_key") or os.environ.get("ANTHROPIC_API_KEY", "")
        if not key:
            raise ValueError("No API key. Set ANTHROPIC_API_KEY or edit ~/.orbiter/config.yaml")
        return key

    @property
    def output_dir(self) -> Path:
        path = Path(self.get("output.dir", str(DEFAULT_CONFIG_DIR / "output")))
        path.mkdir(parents=True, exist_ok=True)
        return path

    def get_platform_config(self, platform: str) -> dict[str, Any]:
        return self.get(f"platforms.{platform}", {})

    def get_enabled_platforms(self) -> list[str]:
        platforms = self.get("platforms", {})
        return [name for name, cfg in platforms.items() if cfg.get("enabled", True)]

    @staticmethod
    def _deep_merge(base: dict, override: dict) -> dict:
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = Config._deep_merge(result[key], value)
            else:
                result[key] = value
        return result

    @classmethod
    def init_config(cls, config_path: str | None = None) -> "Config":
        config = cls.__new__(cls)
        config.path = Path(config_path) if config_path else DEFAULT_CONFIG_FILE
        config._data = DEFAULT_CONFIG.copy()
        config._data["llm"]["api_key"] = os.environ.get("ANTHROPIC_API_KEY", "")
        config.save()
        return config
