"""CLI entry point for mimo-review-agent."""
import asyncio
import sys
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from pathlib import Path

from .config import ReviewConfig
from .diff_parser import parse_diff
from .reviewer import MiMoReviewer

console = Console()


SEVERITY_ICONS = {
    "critical": "[bold red]🔴[/]",
    "warning": "[yellow]⚠️[/]",
    "suggestion": "[blue]💡[/]",
    "info": "[dim]ℹ️[/]",
}


@click.group()
@click.option("--config", type=click.Path(exists=True), help="Config file path")
@click.option("--model", default=None, help="MiMo model override")
@click.pass_context
def main(ctx, config, model):
    """mimo-review-agent: AI code review powered by Xiaomi MiMo."""
    config_path = Path(config) if config else Path(".mimo-review.yaml")
    ctx.ensure_object(dict)
    ctx.obj["config"] = Review.load(config_path) if config_path.exists() else ReviewConfig()
    if model:
        ctx.obj["config"].model = model


@main.command()
@click.pass_context
def diff(ctx):
    """Review a git diff from stdin."""
    diff_text = sys.stdin.read()
    if not diff_text.strip():
        console.print("[red]No diff input received. Pipe a diff: git diff | mimo-review diff[/]")
        return

    config = ctx.obj["config"]
    changes = parse_diff(diff_text)

    if not changes:
        console.print("[yellow]No significant changes to review.[/]")
        return

    console.print(f"\n🔍 [bold]MiMo Code Review[/] — {len(changes)} file(s) changed\n")

    async def run():
        reviewer = MiMoReviewer(config)
        try:
            issues = await reviewer.review_diff(changes)
        finally:
            await reviewer.close()

        if not issues:
            console.print(Panel("[green]✅ No issues found! Code looks clean.[/]", title="Result"))
            return

        # Display issues
        table = Table(show_header=True, header_style="bold")
        table.add_column("Severity", width=10)
        table.add_column("File", style="cyan")
        table.add_column("Line", width=6, justify="right")
        table.add_column("Issue", style="white")
        table.add_column("Suggestion", style="dim")

        counts = {"critical": 0, "warning": 0, "suggestion": 0}
        for issue in sorted(issues, key=lambda i: ["critical", "warning", "suggestion"].index(i.severity)):
            icon = SEVERITY_ICONS.get(issue.severity, "")
            table.add_row(
                icon,
                issue.file,
                str(issue.line) if issue.line else "-",
                issue.message,
                issue.suggestion,
            )
            counts[issue.severity] = counts.get(issue.severity, 0) + 1

        console.print(table)
        console.print(f"\n📊 Summary: {counts['critical']} critical, {counts['warning']} warnings, {counts['suggestion']} suggestions")

    asyncio.run(run())


@main.command()
@click.argument("pr_url")
@click.pass_context
def pr(ctx, pr_url):
    """Review a GitHub pull request."""
    console.print(f"[bold]Reviewing PR:[/] {pr_url}")
    console.print("[yellow]GitHub integration requires: pip install mimo-review-agent[github][/]")
    # TODO: Implement GitHub PR fetch + review
    console.print("[dim]Coming soon — use 'git diff | mimo-review diff' for now[/]")


if __name__ == "__main__":
    main()
