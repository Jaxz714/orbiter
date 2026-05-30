"""Zhihu (知乎) adapter."""

from typing import Any

from orbiter.adapters.base import BaseAdapter, ContentInput, PlatformContent


class ZhihuAdapter(BaseAdapter):
    """Adapter for Zhihu (知乎)."""

    name = "zhihu"
    display_name = "知乎"
    icon = "🔵"

    max_title_length = 50
    max_body_length = 10000
    supports_images = True
    supports_hashtags = False
    supports_html = False
    supports_markdown = True

    def adapt(self, content: ContentInput, ai_transform: dict[str, Any] | None = None) -> PlatformContent:
        """Adapt content for Zhihu."""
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
                "style": "analytical",
                "include_references": self.config.get("include_references", True),
            },
        )

    def get_ai_prompt(self, content: ContentInput) -> str:
        return f"""请将以下内容改写为知乎风格的文章/回答。

要求：
1. 标题：{self.max_title_length}字以内，知乎风格
   - 可以是提问式："如何评价/理解XXX？"
   - 或干货式："XXX深度解析：从原理到实践"
   - 避免标题党，知乎用户偏好理性客观
2. 正文风格：
   - {self.max_body_length}字以内
   - 分析深入、逻辑严密、有理有据
   - 适当引用数据、案例、论文等支撑观点
   - 使用markdown格式（标题、列表、代码块、引用）
   - 开头可以先给出结论，再展开论述
   - 结尾可以开放性讨论，引发思考
3. 可以在文末添加"参考资料"部分
4. 语气：专业、客观、不卑不亢

原始标题：{content.title}
原始内容：
{content.content}

请以JSON格式返回：
{{
  "title": "改写后的标题",
  "body": "改写后的正文(markdown格式)",
  "cover_text": "配图文案(如需要)"
}}"""

    def get_system_prompt(self) -> str:
        return """你是一位知乎资深创作者，善于用深度分析的方式解读技术话题。
你的风格：理性、客观、深入浅出，既能写深度长文也能写精炼回答。
你了解知乎读者的特点：求知欲强、注重逻辑、讨厌水文和营销感。"""
