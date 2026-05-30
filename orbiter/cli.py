"""CLI interface for Orbiter."""

import asyncio
import os
from pathlib import Path

import click
from rich.console import Console

from orbiter.adapters import ALL_ADAPTERS
from orbiter.adapters.base import ContentInput
from orbiter.config import Config

console = Console()


@click.group()
@click.option("--config", "-c", "config_path", default=None, help="Path to config file")
@click.pass_context
def main(ctx, config_path):
    """🌍 Orbiter — One-click multi-platform content distribution.

    Write once, publish everywhere with AI-optimized formatting
    for each platform (WeChat, Xiaohongshu, Twitter, Zhihu, LinkedIn, Reddit).
    """
    ctx.ensure_object(dict)
    ctx.obj["config_path"] = config_path


@main.command()
@click.pass_context
def init(ctx):
    """Initialize Orbiter configuration."""
    config_path = ctx.obj.get("config_path")
    config = Config.init_config(config_path)
    console.print(f"[green]✅ Configuration created at {config.path}[/green]")
    console.print(f"\nEdit it to customize platform settings:")
    console.print(f"  [cyan]{config.path}[/cyan]")
    console.print(f"\nThen run:")
    console.print(f"  [cyan]orbiter distribute --file article.md[/cyan]")


@main.command("distribute")
@click.option("--file", "-f", "file_path", required=True, help="Path to content file (markdown/txt)")
@click.option("--title", "-t", default=None, help="Override title")
@click.option("--platform", "-p", multiple=True, help="Target platform(s) (default: all enabled)")
@click.option("--no-covers", is_flag=True, help="Skip cover image generation")
@click.option("--no-preview", is_flag=True, help="Skip preview")
@click.option("--preview-format", type=click.Choice(["terminal", "html", "both"]), default="terminal")
@click.option("--tone", type=click.Choice(["professional", "casual", "academic", "storytelling"]), default=None)
@click.pass_context
def distribute(ctx, file_path, title, platform, no_covers, no_preview, preview_format, tone):
    """Transform and distribute content across platforms."""
    config = _load_config(ctx)

    # Read content file
    path = Path(file_path)
    if not path.exists():
        console.print(f"[red]❌ File not found: {file_path}[/red]")
        return

    raw_content = path.read_text(encoding="utf-8")

    # Extract title from first heading if not provided
    if not title:
        for line in raw_content.split("\n"):
            line = line.strip()
            if line.startswith("# "):
                title = line[2:].strip()
                break
        if not title:
            title = path.stem.replace("-", " ").replace("_", " ").title()

    # Extract tags from content (look for tags line or YAML front matter)
    tags = _extract_tags(raw_content)

    content = ContentInput(
        title=title,
        content=raw_content,
        summary=raw_content[:200].replace("\n", " "),
        tags=tags,
        source_format="markdown",
    )

    from orbiter.pipeline import Pipeline

    pipeline = Pipeline(config)
    platforms = list(platform) if platform else None

    asyncio.run(pipeline.run(
        content=content,
        platforms=platforms,
        generate_covers=not no_covers,
        preview=not no_preview,
        output_format=preview_format,
    ))


@main.command()
@click.option("--platform", "-p", multiple=True, help="Platforms to list")
@click.pass_context
def platforms(ctx, platform):
    """List all supported platforms and their configurations."""
    config = _load_config(ctx)

    console.print("\n[bold cyan]🌍 Supported Platforms[/bold cyan]\n")

    from rich.table import Table

    table = Table(show_header=True, header_style="bold")
    table.add_column("Platform", style="cyan")
    table.add_column("Display Name")
    table.add_column("Max Length")
    table.add_column("Hashtags")
    table.add_column("HTML")
    table.add_column("Markdown")
    table.add_column("Enabled")

    for name, adapter_cls in ALL_ADAPTERS.items():
        adapter = adapter_cls()
        pc = config.get_platform_config(name)
        enabled = pc.get("enabled", True)

        table.add_row(
            name,
            f"{adapter.icon} {adapter.display_name}",
            str(adapter.max_body_length),
            "✅" if adapter.supports_hashtags else "❌",
            "✅" if adapter.supports_html else "❌",
            "✅" if adapter.supports_markdown else "❌",
            "✅" if enabled else "❌",
        )

    console.print(table)
    console.print()


@main.command()
@click.argument("platform")
@click.option("--enabled/--disabled", default=True, help="Enable or disable platform")
@click.pass_context
def enable(ctx, platform, enabled):
    """Enable or disable a platform."""
    config = _load_config(ctx)
    config.set(f"platforms.{platform}.enabled", enabled)
    config.save()
    status = "enabled" if enabled else "disabled"
    console.print(f"[green]✅ {platform} {status}[/green]")


@main.command()
@click.pass_context
def doctor(ctx):
    """Check configuration and connectivity."""
    config = _load_config(ctx)
    console.print("\n[bold cyan]🌍 Orbiter Configuration Status[/bold cyan]\n")

    # API key
    try:
        key = config.api_key
        masked = key[:8] + "..." + key[-4:] if len(key) > 12 else "***"
        console.print(f"  ✅ API Key: {masked}")
    except ValueError:
        console.print("  ❌ API Key: Not configured")

    console.print(f"  📦 Model: {config.get('llm.model', 'N/A')}")
    console.print(f"  📁 Output: {config.output_dir}")

    # Platforms
    console.print(f"\n  [bold]Platforms:[/bold]")
    for name, adapter_cls in ALL_ADAPTERS.items():
        adapter = adapter_cls()
        pc = config.get_platform_config(name)
        enabled = pc.get("enabled", True)
        status = "[green]✅[/green]" if enabled else "[red]❌[/red]"
        console.print(f"    {status} {adapter.icon} {adapter.display_name} (max {adapter.max_body_length} chars)")

    console.print()


def _load_config(ctx) -> Config:
    config_path = ctx.obj.get("config_path")
    return Config(config_path)


def _extract_tags(content: str) -> list[str]:
    """Extract tags from content (YAML front matter or explicit tag line)."""
    tags = []

    # Check YAML front matter
    if content.startswith("---"):
        end = content.find("---", 3)
        if end > 0:
            import yaml
            try:
                frontmatter = yaml.safe_load(content[3:end])
                if isinstance(frontmatter, dict):
                    tags = frontmatter.get("tags", [])
                    if isinstance(tags, str):
                        tags = [t.strip() for t in tags.split(",")]
            except Exception:
                pass

    # Check for explicit tags line
    if not tags:
        for line in content.split("\n"):
            lower = line.lower().strip()
            if lower.startswith("tags:") or lower.startswith("标签:"):
                tag_str = line.split(":", 1)[1].strip()
                tags = [t.strip().strip("#") for t in tag_str.split(",")]
                break

    return tags


if __name__ == "__main__":
    main()
