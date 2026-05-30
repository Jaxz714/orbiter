"""Twitter/X adapter."""

from typing import Any

from orbiter.adapters.base import BaseAdapter, ContentInput, PlatformContent


class TwitterAdapter(BaseAdapter):
    """Adapter for Twitter/X."""

    name = "twitter"
    display_name = "Twitter/X"
    icon = "🐦"

    max_title_length = 100  # For thread first tweet hook
    max_body_length = 280
    supports_images = True
    supports_hashtags = True
    supports_html = False
    supports_markdown = False

    def adapt(self, content: ContentInput, ai_transform: dict[str, Any] | None = None) -> PlatformContent:
        """Adapt content for Twitter/X."""
        if ai_transform:
            body = ai_transform.get("body", "")
            hashtags = ai_transform.get("hashtags", [])
        else:
            body = content.content[:self.max_body_length]
            hashtags = content.tags[:3]

        return PlatformContent(
            platform=self.name,
            title=content.title,
            body=body,
            hashtags=hashtags,
            metadata={
                "thread_mode": self.config.get("thread_mode", True),
                "max_tweets": self.config.get("max_tweets", 10),
                "is_thread": ai_transform.get("is_thread", False) if ai_transform else False,
                "tweets": ai_transform.get("tweets", [body]) if ai_transform else [body],
            },
        )

    def get_ai_prompt(self, content: ContentInput) -> str:
        max_tweets = self.config.get("max_tweets", 10)
        thread_mode = self.config.get("thread_mode", True)

        return f"""将以下内容改写为 Twitter/X 推文风格。

要求：
{"1. 支持推文串(Thread)模式，最多" + str(max_tweets) + "条推文" if thread_mode else "1. 单条推文，" + str(self.max_body_length) + "字符以内"}
2. 第一条推文要有hook，让人想继续看
3. 每条推文{self.max_body_length}字符以内
4. 风格：简洁有力、信息密度高
5. 适当使用emoji但不要过度
6. 生成3个相关hashtags（英文）
7. 最后一条推文加 CTA（关注/转发/讨论）

原始标题：{content.title}
原始内容：
{content.content}

请以JSON格式返回：
{{
  "body": "第一条推文内容(主推文)",
  "is_thread": {"true" if thread_mode else "false"},
  "tweets": ["推文1", "推文2", ...],
  "hashtags": ["tag1", "tag2", "tag3"],
  "cover_text": "配图文案(如需要)"
}}"""

    def get_system_prompt(self) -> str:
        return """你是一位Twitter/X内容创作专家，善于用最少的字数传达最有价值的信息。
你了解推特的传播机制：hook > 价值 > CTA，以及Thread的节奏感。
你的风格：简洁、犀利、信息密度高，让人忍不住想转发。"""
