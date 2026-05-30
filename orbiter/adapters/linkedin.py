"""LinkedIn adapter."""

from typing import Any

from orbiter.adapters.base import BaseAdapter, ContentInput, PlatformContent


class LinkedinAdapter(BaseAdapter):
    """Adapter for LinkedIn."""

    name = "linkedin"
    display_name = "LinkedIn"
    icon = "💼"

    max_title_length = 100
    max_body_length = 3000
    supports_images = True
    supports_hashtags = True
    supports_html = False
    supports_markdown = False

    def adapt(self, content: ContentInput, ai_transform: dict[str, Any] | None = None) -> PlatformContent:
        """Adapt content for LinkedIn."""
        if ai_transform:
            body = ai_transform.get("body", content.content)
            hashtags = ai_transform.get("hashtags", [])
        else:
            body = content.content[:self.max_body_length]
            hashtags = []

        return PlatformContent(
            platform=self.name,
            title=content.title,
            body=body,
            hashtags=hashtags,
            metadata={
                "style": "professional",
                "language": self.config.get("language", "en"),
            },
        )

    def get_ai_prompt(self, content: ContentInput) -> str:
        hashtag_count = self.config.get("hashtag_count", 5)
        return f"""将以下内容改写为 LinkedIn 帖子风格。

要求：
1. 正文：{self.max_body_length}字符以内
2. 风格：
   - 专业但不刻板
   - 使用短段落，每段1-2行（LinkedIn帖子要留白）
   - 开头用强hook抓住注意力（LinkedIn只显示前两行预览）
   - 使用"→""•""✅"等符号增加可读性
   - 可以适当分享个人见解和经验
   - 结尾用问题引导互动
3. 生成{hashtag_count}个相关hashtags（英文，LinkedIn标准）
4. 语气：professional, insightful, engaging

原始标题：{content.title}
原始内容：
{content.content}

请以JSON格式返回：
{{
  "body": "LinkedIn帖子正文",
  "hashtags": ["#tag1", "#tag2", ...],
  "cover_text": "配图文案(如需要)"
}}"""

    def get_system_prompt(self) -> str:
        return """你是一位LinkedIn内容策略专家，善于打造高互动率的职业社交内容。
你了解LinkedIn算法：前两行预览是关键，互动率决定分发，专业度决定信任。
你的风格：专业、有见地、善于用故事化方式传达专业观点。"""
