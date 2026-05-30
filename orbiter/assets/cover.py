"""Cover image generator for different platforms."""

import os
from pathlib import Path
from typing import Any

# Platform cover image dimensions
COVER_SPECS = {
    "weixin": {"width": 900, "height": 383, "style": "professional"},  # 公众号封面
    "xiaohongshu": {"width": 1080, "height": 1440, "style": "vibrant"},  # 小红书竖版
    "twitter": {"width": 1200, "height": 675, "style": "clean"},  # Twitter Card
    "zhihu": {"width": 1200, "height": 675, "style": "analytical"},  # 知乎
    "linkedin": {"width": 1200, "height": 627, "style": "professional"},  # LinkedIn
    "reddit": {"width": 1200, "height": 628, "style": "minimal"},  # Reddit
}

# Color palettes for different styles
COLOR_PALETTES = {
    "professional": {
        "bg": "#1a1a2e",
        "primary": "#16213e",
        "accent": "#e94560",
        "text": "#ffffff",
        "secondary_text": "#b0b0b0",
    },
    "vibrant": {
        "bg": "#ff6b6b",
        "primary": "#feca57",
        "accent": "#48dbfb",
        "text": "#ffffff",
        "secondary_text": "#2d3436",
    },
    "analytical": {
        "bg": "#0a192f",
        "primary": "#172a45",
        "accent": "#64ffda",
        "text": "#e6f1ff",
        "secondary_text": "#8892b0",
    },
    "clean": {
        "bg": "#f8f9fa",
        "primary": "#ffffff",
        "accent": "#1da1f2",
        "text": "#14171a",
        "secondary_text": "#657786",
    },
    "minimal": {
        "bg": "#ffffff",
        "primary": "#f5f5f5",
        "accent": "#ff4500",
        "text": "#1a1a1a",
        "secondary_text": "#777777",
    },
}


class CoverGenerator:
    """Generates platform-specific cover images using Pillow."""

    def __init__(self, output_dir: Path, font_path: str | None = None):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.font_path = font_path

    def generate(
        self,
        platform: str,
        headline: str,
        subheadline: str = "",
        style: str | None = None,
        colors: dict[str, str] | None = None,
        output_name: str | None = None,
    ) -> Path:
        """Generate a cover image for a specific platform.

        Args:
            platform: Platform name (weixin, xiaohongshu, twitter, etc.)
            headline: Main headline text
            subheadline: Supporting text
            style: Visual style override
            colors: Custom color palette
            output_name: Output filename (default: cover_{platform}.png)

        Returns:
            Path to generated image.
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            # Fallback: create a simple text file with the cover concept
            return self._generate_text_fallback(platform, headline, subheadline)

        spec = COVER_SPECS.get(platform, COVER_SPECS["twitter"])
        palette = colors or COLOR_PALETTES.get(
            style or spec["style"], COLOR_PALETTES["professional"]
        )

        width, height = spec["width"], spec["height"]

        # Create image
        img = Image.new("RGB", (width, height), palette["bg"])
        draw = ImageDraw.Draw(img)

        # Load font
        font_large = self._get_font(min(width // 12, 72))
        font_small = self._get_font(min(width // 20, 36))

        # Draw accent bar
        bar_height = height // 80
        draw.rectangle(
            [0, 0, width, bar_height],
            fill=palette["accent"],
        )

        # Draw headline
        headline_y = height // 3
        self._draw_centered_text(
            draw, headline, width, headline_y, font_large, palette["text"], max_width=width - 120
        )

        # Draw subheadline
        if subheadline:
            sub_y = headline_y + font_large.size + 30
            self._draw_centered_text(
                draw, subheadline, width, sub_y, font_small, palette["secondary_text"], max_width=width - 120
            )

        # Draw accent dot/decoration
        dot_y = height - height // 5
        dot_size = 8
        draw.ellipse(
            [width // 2 - dot_size, dot_y - dot_size, width // 2 + dot_size, dot_y + dot_size],
            fill=palette["accent"],
        )

        # Save
        filename = output_name or f"cover_{platform}.png"
        output_path = self.output_dir / filename
        img.save(output_path, "PNG", quality=95)

        return output_path

    def generate_all(
        self,
        headlines: dict[str, str],
        subheadline: str = "",
    ) -> dict[str, Path]:
        """Generate cover images for all specified platforms."""
        results = {}
        for platform, headline in headlines.items():
            results[platform] = self.generate(
                platform=platform,
                headline=headline,
                subheadline=subheadline,
            )
        return results

    def _get_font(self, size: int):
        """Get a font, falling back to default if custom font not available."""
        try:
            from PIL import ImageFont

            if self.font_path and os.path.exists(self.font_path):
                return ImageFont.truetype(self.font_path, size)

            # Try common system fonts
            font_paths = [
                "/System/Library/Fonts/PingFang.ttc",  # macOS Chinese
                "/System/Library/Fonts/STHeiti Medium.ttc",  # macOS Chinese
                "/System/Library/Fonts/Helvetica.ttc",  # macOS
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Linux
                "C:\\Windows\\Fonts\\msyh.ttc",  # Windows Chinese
                "C:\\Windows\\Fonts\\arial.ttf",  # Windows
            ]
            for fp in font_paths:
                if os.path.exists(fp):
                    return ImageFont.truetype(fp, size)

            return ImageFont.load_default()
        except Exception:
            return ImageFont.load_default()

    @staticmethod
    def _draw_centered_text(draw, text, width, y, font, color, max_width=None):
        """Draw centered text, wrapping if necessary."""
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]

            if max_width and text_width > max_width:
                # Simple wrapping
                chars_per_line = int(len(text) * max_width / text_width)
                lines = [text[i : i + chars_per_line] for i in range(0, len(text), chars_per_line)]
                for i, line in enumerate(lines):
                    line_bbox = draw.textbbox((0, 0), line, font=font)
                    line_width = line_bbox[2] - line_bbox[0]
                    line_height = line_bbox[3] - line_bbox[1]
                    x = (width - line_width) // 2
                    draw.text((x, y + i * (line_height + 8)), line, fill=color, font=font)
            else:
                x = (width - text_width) // 2
                draw.text((x, y), text, fill=color, font=font)
        except Exception:
            draw.text((width // 2 - 100, y), text[:30], fill=color, font=font)

    def _generate_text_fallback(self, platform: str, headline: str, subheadline: str) -> Path:
        """Fallback: save cover concept as text file."""
        spec = COVER_SPECS.get(platform, COVER_SPECS["twitter"])
        output_path = self.output_dir / f"cover_{platform}.txt"
        output_path.write_text(
            f"Platform: {platform}\n"
            f"Dimensions: {spec['width']}x{spec['height']}\n"
            f"Style: {spec['style']}\n"
            f"Headline: {headline}\n"
            f"Subheadline: {subheadline}\n",
            encoding="utf-8",
        )
        return output_path
