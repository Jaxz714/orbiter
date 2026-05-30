"""WeChat Official Account (微信公众号) adapter."""

from typing import Any

from orbiter.adapters.base import BaseAdapter, ContentInput, PlatformContent


class WeixinAdapter(BaseAdapter):
    """Adapter for WeChat Official Account (微信公众号)."""

    name = "weixin"
    display_name = "微信公众号"
    icon = "💬"

    max_title_length = 64
    max_body_length = 20000
    supports_images = True
    supports_hashtags = False  # 公众号不用 hashtag
    supports_html = True
    supports_markdown = False  # 需要转换为 HTML

    def adapt(self, content: ContentInput, ai_transform: dict[str, Any] | None = None) -> PlatformContent:
        """Adapt content for WeChat Official Account."""
        if ai_transform:
            title = ai_transform.get("title", content.title)[:self.max_title_length]
            body = ai_transform.get("body", content.content)
            cover_text = ai_transform.get("cover_text", "")
        else:
            title = content.title[:self.max_title_length]
            body = content.content
            cover_text = ""

        # Generate SEO-friendly excerpt (公众号摘要)
        excerpt = content.summary[:120] if content.summary else body[:120]

        return PlatformContent(
            platform=self.name,
            title=title,
            body=body,
            cover_text=cover_text,
            metadata={
                "excerpt": excerpt,
                "author": content.author,
                "original_url": content.url,
                "html_format": True,
            },
        )

    def get_ai_prompt(self, content: ContentInput) -> str:
        return f"""请将以下内容改写为微信公众号文章风格。

要求：
1. 标题：{self.max_title_length}字以内，吸引点击但不标题党，可以用数字、提问等方式增加吸引力
2. 正文风格：
   - 专业但不晦涩，适合技术人员阅读
   - 使用清晰的段落分隔，每段3-5句话
   - 重要观点用加粗标注
   - 适当使用小标题分段（用 ## 格式）
   - 开头要有吸引力的 hook，不要以"今天"开头
   - 结尾要有总结或引发思考的问题
3. 生成一段120字以内的文章摘要(excerpt)
4. 生成一张封面图上的文案(cover_text)，5-10个字，要有冲击力
5. 总长度控制在{self.max_body_length}字以内

原始标题：{content.title}
原始标签：{', '.join(content.tags)}

原始内容：
{content.content}

请以JSON格式返回：
{{
  "title": "改写后的标题",
  "body": "改写后的正文(markdown格式)",
  "excerpt": "120字以内的摘要",
  "cover_text": "封面图文案"
}}"""

    def get_system_prompt(self) -> str:
        return """你是一位资深微信公众号内容编辑，擅长将技术内容改写为适合微信公众号阅读的文章。
你的风格：专业、有深度、善于用通俗的方式解释复杂概念，同时保持文章的可读性和吸引力。
你深知公众号读者的阅读习惯：碎片化、快速扫描、喜欢结构清晰的内容。"""
