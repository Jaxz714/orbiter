"""Xiaohongshu (小红书) adapter."""

from typing import Any

from orbiter.adapters.base import BaseAdapter, ContentInput, PlatformContent


class XiaohongshuAdapter(BaseAdapter):
    """Adapter for Xiaohongshu (小红书)."""

    name = "xiaohongshu"
    display_name = "小红书"
    icon = "📕"

    max_title_length = 20
    max_body_length = 1000
    supports_images = True
    supports_hashtags = True
    supports_html = False
    supports_markdown = False

    def adapt(self, content: ContentInput, ai_transform: dict[str, Any] | None = None) -> PlatformContent:
        """Adapt content for Xiaohongshu."""
        if ai_transform:
            title = ai_transform.get("title", content.title)[:self.max_title_length]
            body = ai_transform.get("body", content.content)[:self.max_body_length]
            hashtags = ai_transform.get("hashtags", content.tags[:5])
            cover_text = ai_transform.get("cover_text", "")
        else:
            title = content.title[:self.max_title_length]
            body = content.content[:self.max_body_length]
            hashtags = content.tags[:5]
            cover_text = ""

        return PlatformContent(
            platform=self.name,
            title=title,
            body=body,
            hashtags=hashtags,
            cover_text=cover_text,
            media_suggestions=ai_transform.get("image_suggestions", []) if ai_transform else [],
            metadata={
                "emoji_density": self.config.get("emoji_density", "high"),
                "image_count": self.config.get("max_images", 9),
            },
        )

    def get_ai_prompt(self, content: ContentInput) -> str:
        hashtag_count = self.config.get("hashtag_count", 5)
        return f"""请将以下内容改写为小红书笔记风格。

要求：
1. 标题：{self.max_title_length}字以内，小红书爆款标题风格
   - 可以用emoji开头
   - 用数字、对比、悬念等增加吸引力
   - 例如："5个必学的XX技巧🔥"、"原来XX还能这样用！"
2. 正文风格：
   - {self.max_body_length}字以内
   - 口语化、亲切、像在和朋友聊天
   - 大量使用emoji（每2-3句话至少1个emoji）
   - 用换行分段，每段1-2句话
   - 使用"✅""❗""💡"等符号做要点标记
   - 结尾引导互动（"你们觉得呢？""收藏起来慢慢看~"）
3. 生成{hashtag_count}个相关话题标签(hashtags)，不要加#号前缀
4. 生成封面图文案(cover_text)，5-8个字
5. 建议3-5张配图的方向(image_suggestions)

原始标题：{content.title}
原始内容：
{content.content}

请以JSON格式返回：
{{
  "title": "改写后的标题",
  "body": "改写后的正文",
  "hashtags": ["标签1", "标签2", ...],
  "cover_text": "封面图文案",
  "image_suggestions": ["配图建议1", "配图建议2", ...]
}}"""

    def get_system_prompt(self) -> str:
        return """你是一位小红书爆款内容创作者，精通小红书平台的内容规则和用户喜好。
你的风格：活泼、亲切、善于用emoji表达情感，能让复杂的知识变得有趣易懂。
你了解小红书的算法偏好：标题吸引力、内容互动率、标签精准度是关键。"""
