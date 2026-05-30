"""Base platform adapter interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class PlatformContent:
    """Content optimized for a specific platform."""

    platform: str
    title: str
    body: str
    hashtags: list[str] = field(default_factory=list)
    mentions: list[str] = field(default_factory=list)
    media_suggestions: list[str] = field(default_factory=list)
    cover_text: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def char_count(self) -> int:
        return len(self.body)

    @property
    def word_count(self) -> int:
        return len(self.body.split())


@dataclass
class ContentInput:
    """The original content to be distributed."""

    title: str
    content: str  # Markdown or plain text
    summary: str = ""
    tags: list[str] = field(default_factory=list)
    author: str = ""
    url: str = ""
    images: list[str] = field(default_factory=list)
    source_format: str = "markdown"


class BaseAdapter(ABC):
    """Abstract base class for platform adapters."""

    name: str = "base"
    display_name: str = "Base Platform"
    icon: str = "📱"

    # Platform constraints
    max_title_length: int = 100
    max_body_length: int = 5000
    supports_images: bool = True
    supports_hashtags: bool = True
    supports_html: bool = False
    supports_markdown: bool = False

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    @abstractmethod
    def adapt(self, content: ContentInput, ai_transform: dict[str, Any] | None = None) -> PlatformContent:
        """Adapt content for this platform.

        Args:
            content: The original content input.
            ai_transform: Pre-generated AI transformation result (title, body, hashtags, etc.)

        Returns:
            Platform-optimized content ready for publishing.
        """
        ...

    @abstractmethod
    def get_ai_prompt(self, content: ContentInput) -> str:
        """Return the AI prompt for transforming content to this platform's style."""
        ...

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this platform's AI transformation."""
        ...

    def get_platform_specs(self) -> dict[str, Any]:
        """Return platform specifications for the AI engine."""
        return {
            "name": self.name,
            "display_name": self.display_name,
            "max_title_length": self.max_title_length,
            "max_body_length": self.max_body_length,
            "supports_images": self.supports_images,
            "supports_hashtags": self.supports_hashtags,
            "supports_html": self.supports_html,
            "supports_markdown": self.supports_markdown,
            "config": self.config,
        }
