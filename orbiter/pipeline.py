"""Main pipeline — orchestrates content transformation across platforms."""

import asyncio
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from orbiter.adapters import ALL_ADAPTERS
from orbiter.adapters.base import BaseAdapter, ContentInput, PlatformContent
from orbiter.assets.cover import CoverGenerator
from orbiter.config import Config
from orbiter.engine import TransformEngine
from orbiter.outputs.preview import preview_html, preview_terminal, save_outputs

console = Console()


class Pipeline:
    """Orchestrates the full content transformation pipeline."""

    def __init__(self, config: Config):
        self.config = config
        self.engine = TransformEngine(
            api_key=config.api_key,
            model=config.get("llm.model", "claude-sonnet-4-20250514"),
        )

    async def run(
        self,
        content: ContentInput,
        platforms: list[str] | None = None,
        generate_covers: bool = True,
        preview: bool = True,
        output_format: str = "both",  # terminal | html | both
    ) -> dict[str, PlatformContent]:
        """Run the full transformation pipeline.

        Args:
            content: The original content to transform.
            platforms: Specific platforms to target (None = all enabled).
            generate_covers: Whether to generate cover images.
            preview: Whether to show preview.
            output_format: Preview format.

        Returns:
            Dict of platform -> transformed content.
        """
        console.print("\n[bold cyan]🌍 Orbiter — Multi-Platform Content Distribution[/bold cyan]\n")

        # Determine target platforms
        enabled = platforms or self.config.get_enabled_platforms()
        adapters: dict[str, BaseAdapter] = {}

        for name in enabled:
            if name in ALL_ADAPTERS:
                platform_config = self.config.get_platform_config(name)
                adapters[name] = ALL_ADAPTERS[name](config=platform_config)
            else:
                console.print(f"[yellow]⚠️ Unknown platform: {name}[/yellow]")

        if not adapters:
            console.print("[red]❌ No valid platforms selected.[/red]")
            return {}

        console.print(f"[green]📋 Target platforms: {', '.join(adapters.keys())}[/green]\n")

        # Step 1: AI Transform for all platforms
        console.print("[bold cyan]🧠 Transforming content for each platform...[/bold cyan]\n")

        transforms = {}
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            for platform_name, adapter in adapters.items():
                task = progress.add_task(f"Transforming for {platform_name}...", total=None)
                result = await self.engine.transform(content, adapter)
                transforms[platform_name] = result
                error = result.get("error")
                if error:
                    progress.update(task, completed=True, description=f"⚠️ {platform_name}: {error[:50]}")
                else:
                    progress.update(task, completed=True, description=f"✅ {platform_name}")

        # Step 2: Build PlatformContent objects
        results: dict[str, PlatformContent] = {}
        for platform_name, adapter in adapters.items():
            results[platform_name] = adapter.adapt(content, transforms.get(platform_name))

        # Step 3: Generate cover images
        if generate_covers:
            console.print("\n[bold cyan]🎨 Generating cover images...[/bold cyan]\n")
            cover_gen = CoverGenerator(output_dir=self.config.output_dir / "covers")
            cover_headlines = {}

            for platform_name, pc in results.items():
                cover_text = pc.cover_text or pc.title[:20]
                cover_headlines[platform_name] = cover_text

            try:
                covers = cover_gen.generate_all(cover_headlines)
                for platform_name, path in covers.items():
                    console.print(f"  ✅ {platform_name}: {path}")
                    results[platform_name].metadata["cover_path"] = str(path)
            except Exception as e:
                console.print(f"  [yellow]⚠️ Cover generation issue: {e}[/yellow]")

        # Step 4: Save outputs
        console.print("\n[bold cyan]💾 Saving outputs...[/bold cyan]\n")
        saved = save_outputs(results, self.config.output_dir / "platforms")
        for platform_name, path in saved.items():
            console.print(f"  📄 {platform_name}: {path}")

        # Step 5: Preview
        if preview:
            if output_format in ("terminal", "both"):
                preview_terminal(results)
            if output_format in ("html", "both"):
                html_path = preview_html(results, self.config.output_dir)
                console.print(f"\n[green]🌐 HTML preview: {html_path}[/green]")

        # Summary
        console.print("\n" + "=" * 50)
        console.print(f"[bold green]✅ Done! {len(results)} platform versions generated.[/bold green]")
        console.print(f"[dim]Output directory: {self.config.output_dir}[/dim]")

        return results
