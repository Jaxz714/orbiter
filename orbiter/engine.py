"""AI content transformation engine — the brain of Orbiter."""

import asyncio
import json
import re
from typing import Any

import anthropic

from orbiter.adapters.base import BaseAdapter, ContentInput


class TransformEngine:
    """Uses Claude to transform content for each platform."""

    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model

    async def transform(
        self, content: ContentInput, adapter: BaseAdapter
    ) -> dict[str, Any]:
        """Transform content for a specific platform using AI.

        Args:
            content: The original content input.
            adapter: The platform adapter with transformation prompts.

        Returns:
            Transformed content dict (title, body, hashtags, etc.)
        """
        system_prompt = adapter.get_system_prompt()
        user_prompt = adapter.get_ai_prompt(content)

        try:
            # Run synchronous API call in thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.messages.create(
                    model=self.model,
                    max_tokens=4096,
                    system=system_prompt,
                    messages=[{"role": "user", "content": user_prompt}],
                ),
            )

            result_text = response.content[0].text
            return self._parse_json(result_text)

        except anthropic.APIError as e:
            return {
                "title": content.title,
                "body": content.content,
                "error": f"API error: {e}",
            }
        except Exception as e:
            return {
                "title": content.title,
                "body": content.content,
                "error": f"Transform error: {e}",
            }

    async def transform_all(
        self,
        content: ContentInput,
        adapters: dict[str, BaseAdapter],
    ) -> dict[str, dict[str, Any]]:
        """Transform content for multiple platforms concurrently.

        Args:
            content: The original content.
            adapters: Dict of platform_name -> adapter instances.

        Returns:
            Dict of platform_name -> transformed content.
        """
        tasks = {}
        for platform_name, adapter in adapters.items():
            tasks[platform_name] = self.transform(content, adapter)

        results = await asyncio.gather(*tasks.values(), return_exceptions=True)

        output = {}
        for platform_name, result in zip(tasks.keys(), results):
            if isinstance(result, Exception):
                output[platform_name] = {
                    "title": content.title,
                    "body": content.content,
                    "error": str(result),
                }
            else:
                output[platform_name] = result

        return output

    def generate_cover_prompt(
        self, content: ContentInput, platform: str, style: str = "modern"
    ) -> str:
        """Generate a prompt for cover image text/layout suggestions."""
        return f"""Based on this content, suggest a cover image concept for {platform}:

Title: {content.title}
Summary: {content.summary[:200]}

Return a JSON with:
{{
  "headline": "Main text on cover (5-8 words)",
  "subheadline": "Supporting text (3-5 words)",
  "style": "visual style description",
  "colors": ["primary hex color", "secondary hex color"],
  "layout": "layout description"
}}"""

    @staticmethod
    def _parse_json(text: str) -> dict[str, Any]:
        """Extract JSON from LLM response."""
        # Try direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try code block
        match = re.search(r"```(?:json)?\s*\n(.*?)\n```", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        # Try first { to last }
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                return json.loads(text[start:end])
            except json.JSONDecodeError:
                pass

        return {"body": text, "parse_error": True}
