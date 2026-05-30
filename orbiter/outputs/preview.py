"""Preview output — renders content in terminal or HTML for review."""

import json
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from orbiter.adapters.base import PlatformContent

console = Console()


def preview_terminal(results: dict[str, PlatformContent]) -> None:
    """Preview all platform content in the terminal using Rich."""
    console.print("\n[bold cyan]🌍 Orbiter — Content Preview[/bold cyan]\n")

    for platform, content in results.items():
        # Platform header
        title = f"{content.icon if hasattr(content, 'icon') else '📱'} {content.display_name if hasattr(content, 'display_name') else platform}"
        if hasattr(content, 'icon'):
            title = f"{content.icon} {platform}"
        else:
            title = f"📱 {platform}"

        # Build body text
        body_parts = []

        # Title
        body_parts.append(f"[bold]📝 Title:[/bold] {content.title}")
        body_parts.append(f"[dim]({len(content.title)} chars)[/dim]")
        body_parts.append("")

        # Body preview (first 500 chars)
        body_preview = content.body[:500]
        if len(content.body) > 500:
            body_preview += "\n..."
        body_parts.append(f"[bold]📄 Body:[/bold]")
        body_parts.append(body_preview)
        body_parts.append(f"\n[dim]({content.char_count} chars total)[/dim]")

        # Hashtags
        if content.hashtags:
            body_parts.append(f"\n[bold]🏷️ Hashtags:[/bold] {' '.join('#' + t for t in content.hashtags)}")

        # Cover text
        if content.cover_text:
            body_parts.append(f"\n[bold]🎨 Cover text:[/bold] {content.cover_text}")

        # Media suggestions
        if content.media_suggestions:
            body_parts.append(f"\n[bold]🖼️ Media suggestions:[/bold]")
            for s in content.media_suggestions[:3]:
                body_parts.append(f"  • {s}")

        console.print(Panel(
            "\n".join(body_parts),
            title=title,
            border_style="blue",
            padding=(1, 2),
        ))
        console.print()


def preview_html(results: dict[str, PlatformContent], output_dir: Path) -> Path:
    """Generate an HTML preview of all platform content."""
    html_parts = [
        "<!DOCTYPE html>",
        "<html><head><meta charset='utf-8'>",
        "<title>Orbiter Preview</title>",
        "<style>",
        "body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; background: #f5f5f5; }",
        ".card { background: white; border-radius: 12px; padding: 24px; margin: 20px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }",
        ".platform-name { font-size: 20px; font-weight: bold; margin-bottom: 16px; }",
        ".title { font-size: 16px; color: #333; margin-bottom: 12px; }",
        ".body { font-size: 14px; line-height: 1.8; color: #555; white-space: pre-wrap; }",
        ".meta { font-size: 12px; color: #999; margin-top: 12px; }",
        ".hashtags { color: #1da1f2; }",
        ".cover { background: #f0f0f0; padding: 8px 12px; border-radius: 6px; display: inline-block; }",
        "</style></head><body>",
        "<h1>🌍 Orbiter Content Preview</h1>",
    ]

    for platform, content in results.items():
        html_parts.append(f"""
        <div class="card">
            <div class="platform-name">{platform}</div>
            <div class="title"><strong>Title:</strong> {content.title}</div>
            <div class="body">{content.body}</div>
            <div class="meta">
                <span>{content.char_count} chars</span>
                {'<span class="hashtags"> | ' + ' '.join('#' + t for t in content.hashtags) + '</span>' if content.hashtags else ''}
                {f'<div class="cover">🎨 Cover: {content.cover_text}</div>' if content.cover_text else ''}
            </div>
        </div>
        """)

    html_parts.append("</body></html>")

    output_path = output_dir / "preview.html"
    output_path.write_text("\n".join(html_parts), encoding="utf-8")
    return output_path


def save_outputs(results: dict[str, PlatformContent], output_dir: Path) -> dict[str, Path]:
    """Save all platform outputs to individual files."""
    output_dir.mkdir(parents=True, exist_ok=True)
    saved = {}

    for platform, content in results.items():
        # Save as markdown
        md_path = output_dir / f"{platform}.md"
        md_content = f"# {content.title}\n\n{content.body}"
        if content.hashtags:
            md_content += f"\n\n---\n{' '.join('#' + t for t in content.hashtags)}"
        md_path.write_text(md_content, encoding="utf-8")
        saved[platform] = md_path

        # Save as JSON
        json_path = output_dir / f"{platform}.json"
        json_data = {
            "platform": platform,
            "title": content.title,
            "body": content.body,
            "hashtags": content.hashtags,
            "cover_text": content.cover_text,
            "char_count": content.char_count,
            "metadata": content.metadata,
        }
        json_path.write_text(json.dumps(json_data, ensure_ascii=False, indent=2), encoding="utf-8")

    return saved
