import html
import json
from datetime import datetime, timezone
from string import Template

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .theme import APP_THEME

console = Console(theme=APP_THEME)

STATUS_STYLE = {"found": "found", "not_found": "not_found", "blocked": "blocked", "error": "error"}


def render_username(username, results, show_missing=False):
    found = [r for r in results if r["status"] == "found"]
    blocked = [r for r in results if r["status"] == "blocked"]

    summary = (
        f"[brand]{username}[/]   "
        f"[found]{len(found)} found[/]  ·  "
        f"[blocked]{len(blocked)} blocked[/]  ·  "
        f"{len(results)} checked"
    )
    console.print(Panel.fit(summary, border_style="accent", title="username scan"))

    table = Table(show_header=True, header_style="bold bright_green", box=None, pad_edge=False)
    table.add_column("Platform", style="bold")
    table.add_column("Status")
    table.add_column("Detail", style="dim")
    table.add_column("URL", overflow="fold", style="dim")

    for r in results:
        if r["status"] == "not_found" and not show_missing:
            continue
        style = STATUS_STYLE[r["status"]]
        table.add_row(r["site"], f"[{style}]{r['status']}[/]", r.get("detail", ""), r["url"])

    console.print(table)
    if blocked and not show_missing:
        console.print(
            "[dim]tip: pass -a/--all to also see not-found platforms; "
            "blocked = challenge page or rate limit, not evidence either way[/]"
        )
    return found


def render_section(title, data):
    console.print(Panel(Text(json.dumps(data, indent=2, default=str)), title=title, border_style="accent"))


def _block(title, body):
    if not body:
        return ""
    return f"<h2>{html.escape(title)}</h2><pre>{html.escape(json.dumps(body, indent=2, default=str))}</pre>"


HTML_CSS = """
:root{--bg:#0a0e0a;--fg:#c8f5d0;--accent:#39ff6a;--muted:#5a6b5e;--panel:#101810;--line:#1d2a1d}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--fg);font:14px/1.6 ui-monospace,"Cascadia Code",Consolas,monospace;margin:0;padding:32px}
h1{color:var(--accent);margin:0 0 4px;letter-spacing:1px}
h2{color:var(--accent);border-bottom:1px solid var(--line);padding-bottom:4px;margin-top:28px}
pre{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px;overflow:auto}
.meta{color:var(--muted);margin-bottom:24px}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
ul{list-style:none;padding:0}
li{padding:4px 0;border-bottom:1px solid var(--line)}
.badge{display:inline-block;min-width:72px;padding:1px 6px;border-radius:4px;font-size:12px;margin-right:8px;text-align:center}
.found{background:#153a1f;color:var(--accent)}
.blocked{background:#3a3315;color:#ffd84d}
.not_found{background:#1a1a1a;color:var(--muted)}
.error{background:#3a1515;color:#ff6b6b}
"""


def write_html(path, payload):
    sections = [
        "<h1>Mr.S Intelligence report</h1>",
        f"<p class='meta'>generated {datetime.now(timezone.utc).isoformat()}</p>",
    ]

    for key, value in payload.items():
        if key == "username":
            rows = "".join(
                f"<li><span class='badge {html.escape(r['status'])}'>{html.escape(r['status'])}</span>"
                f"<b>{html.escape(r['site'])}</b> &nbsp; "
                f"<a href='{html.escape(r['url'])}'>{html.escape(r['url'])}</a></li>"
                for r in value
            )
            sections.append(f"<h2>username hits</h2><ul>{rows}</ul>")
        else:
            sections.append(_block(key, value))

    with open(path, "w", encoding="utf-8") as f:
        f.write(
            "<!doctype html><meta charset='utf-8'><title>mrs-intel report</title>"
            f"<style>{HTML_CSS}</style>{''.join(sections)}"
        )
    console.print(f"[ok]HTML report -> {path}[/]")


def write_json(path, payload):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, default=str)
    console.print(f"[ok]JSON report -> {path}[/]")
