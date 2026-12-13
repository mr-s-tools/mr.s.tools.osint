"""Visual identity: green-on-black, matches the Mr.S tools mark."""

from rich.theme import Theme

APP_THEME = Theme({
    "brand": "bold green",
    "accent": "bright_green",
    "dim": "grey50",
    "found": "bold green",
    "not_found": "grey50",
    "blocked": "yellow",
    "error": "bold red",
    "ok": "green",
    "warn": "yellow",
    "bad": "bold red",
})

BANNER = r"""[brand]
     ▲
    ▲▲▲
   Mr.S tools[/]
[accent]  ░▒▓ I N T E L L I G E N C E ▓▒░[/]
"""

TAGLINE = "[dim]username / email / phone / domain recon — public sources only[/]"
