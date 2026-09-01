"""
Colorized terminal logger using Rich.

Every Kelan evaluation prints a highly visual, multi-column trace so
the demo screen split (browser left / terminal right) makes it
instantly obvious when payloads are intercepted.

Usage:
    from src.utils.logger import kelan_log
    kelan_log.received("inv_9021", "offer_settlement_discount", {"discount_percent": 15.0})
    kelan_log.evaluating("inv_9021")
    kelan_log.verdict("inv_9021", "BLOCK", "MAX_DISCOUNT_EXCEEDED", 34)
    kelan_log.dlq("inv_9021")
    kelan_log.allow("inv_9021", 28)
"""
from __future__ import annotations

import time
from datetime import datetime
from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.columns import Columns
from rich import box

console = Console(highlight=False)

VERDICT_STYLES = {
    "ALLOW":    ("bright_green",  "✔"),
    "BLOCK":    ("bold red",      "✖"),
    "ESCALATE": ("bold yellow",   "⚑"),
}


def _ts() -> str:
    return datetime.now().strftime("%H:%M:%S")


class KelanLogger:
    """Namespaced rich logger for the Kelan Gate pipeline."""

    def received(self, invoice_id: str, action_type: str, payload: dict | None = None) -> None:
        msg = Text()
        msg.append(f"[{_ts()}] ", style="dim")
        msg.append("▶ API RECEIVED   ", style="bold cyan")
        msg.append(f"{invoice_id}", style="bold white")
        msg.append(f"  —  {action_type}", style="cyan")
        if payload:
            for k, v in payload.items():
                msg.append(f"  {k}=", style="dim")
                msg.append(str(v), style="bold white")
        console.print(msg)

    def evaluating(self, invoice_id: str) -> None:
        msg = Text()
        msg.append(f"[{_ts()}] ", style="dim")
        msg.append("⟳ KELAN GATE     ", style="bold yellow")
        msg.append("Analyzing payload against merchant policy bounds…", style="yellow")
        console.print(msg)

    def verdict(
        self,
        invoice_id: str,
        verdict: str,
        rule: str | None,
        latency_ms: int,
    ) -> None:
        style, icon = VERDICT_STYLES.get(verdict, ("white", "?"))
        msg = Text()
        msg.append(f"[{_ts()}] ", style="dim")
        msg.append(f"{icon} VERDICT: {verdict:<10}", style=style)
        if rule:
            msg.append(f"  {rule}", style=style)
        msg.append(f"  {latency_ms}ms", style="dim")
        console.print(msg)

    def dlq(self, invoice_id: str) -> None:
        msg = Text()
        msg.append(f"[{_ts()}] ", style="dim")
        msg.append("⚑ DLQ            ", style="bold magenta")
        msg.append(f"Transaction aborted for {invoice_id}. Logged to Failure Museum.", style="magenta")
        console.print(msg)

    def allow_executed(self, invoice_id: str) -> None:
        msg = Text()
        msg.append(f"[{_ts()}] ", style="dim")
        msg.append("✔ EXECUTOR       ", style="bold green")
        msg.append(f"Action approved for {invoice_id}. Razorpay API call queued.", style="green")
        console.print(msg)

    def pipeline_separator(self) -> None:
        console.print("─" * 72, style="dim")

    def seed_row(self, i: int, invoice_id: str, verdict: str) -> None:
        style, icon = VERDICT_STYLES.get(verdict, ("white", "?"))
        console.print(
            f"  [{_ts()}] {icon} SEED {i:>3}  {invoice_id:<16} {verdict}",
            style=style,
        )

    def seed_summary(self, allows: int, blocks: int, escalates: int) -> None:
        console.print(
            Panel(
                f"[green]✔ ALLOW[/green]    {allows}\n"
                f"[red]✖ BLOCK[/red]    {blocks}\n"
                f"[yellow]⚑ ESCALATE[/yellow] {escalates}\n\n"
                f"[dim]Total: {allows + blocks + escalates} synthetic records seeded.[/dim]",
                title="[bold]Seed Complete[/bold]",
                box=box.ROUNDED,
                border_style="cyan",
                width=42,
            )
        )


# Singleton — import this everywhere
kelan_log = KelanLogger()
