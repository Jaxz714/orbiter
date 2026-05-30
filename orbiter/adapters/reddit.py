"""Reddit adapter."""

from typing import Any

from orbiter.adapters.base import BaseAdapter, ContentInput, PlatformContent


class RedditAdapter(BaseAdapter):
    """Adapter for Reddit."""

    name = "reddit"
    display_name = "Reddit"
    icon = "📖"

    max_title_length = 300
    max_body_length = 10000
    supports_images = True
    supports_hashtags = False  # Reddit doesn't use hashtags
    supports_html = False
    supports_markdown = True

    def adapt(self, content: ContentInput, ai_transform: dict[str, Any] | None = None) -> PlatformContent:
        """Adapt content for Reddit."""
        if ai_transform:
            title = ai_transform.get("title", content.title)
            body = ai_transform.get("body", content.content)
        else:
            title = content.title
            body = content.content

        return PlatformContent(
            platform=self.name,
            title=title,
            body=body,
            metadata={
                "subreddit": self.config.get("target_subreddit"),
                "include_tldr": self.config.get("include_tldr", True),
                "flair": ai_transform.get("flair", "") if ai_transform else "",
            },
        )

    def get_ai_prompt(self, content: ContentInput) -> str:
        subreddit = self.config.get("target_subreddit", "")
        return f"""将以下内容改写为 Reddit 帖子风格。

要求：
1. 标题：{self.max_title_length}字符以内
   - Reddit风格：直接、informative、不clickbait
   - 如果是分享型：清晰描述内容价值
   - 如果是讨论型：提出引发讨论的问题
2. 正文风格：
   - {self.max_body_length}字符以内
   - 使用Reddit markdown格式
   - 开门见山，直接给干货
   - 可以用引用块、代码块、列表等
   - 语气随意但有料
   - {"结尾加 TL;DR 总结" if self.config.get("include_tldr", True) else ""}
3. 建议合适的subreddit（如果未指定）
4. Reddit不用hashtags

{f"目标subreddit: r/{subreddit}" if subreddit else "建议合适的subreddit"}

原始标题：{content.title}
原始内容：
{content.content}

请以JSON格式返回：
{{
  "title": "Reddit帖子标题",
  "body": "帖子正文(reddit markdown格式)",
  "tldr": "TL;DR总结(一句话)",
  "subreddit": "建议的subreddit",
  "flair": "帖子flair(如适用)"
}}"""

    def get_system_prompt(self) -> str:
        return """你是一位Reddit资深用户，熟悉各subreddit的文化和规则。
你的风格：直接、干货、不过度包装，Reddit用户最讨厌营销感和虚伪。
你了解Reddit文化：TL;DR是礼貌、AMA是互动、原创内容比转发更受尊重。"""
