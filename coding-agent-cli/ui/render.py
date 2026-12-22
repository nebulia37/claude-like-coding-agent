from rich.console import Console
from rich.padding import Padding
from rich.panel import Panel
from rich.text import Text


console = Console(highlight=False)

def print_step(label: str, content: str = "")-> None:
    console.print(label)
    if content:
        console.print(Padding(content, (0,0,0,2)))
    console.print()

def print_welcome_banner(title: str) -> None:
    body = Text.assemble(
        ("✻ ", "bright_magenta"),
        (f"欢迎使用 {title}\n\n", "bold"),
        ("  /help ", "cyan"),
        ("查看可用命令", "dim"),
    )
    console.print(Panel(body, border_style="bright_blue", padding=(0, 1), width=48))
    console.print()