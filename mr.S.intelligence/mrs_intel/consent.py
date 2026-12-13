"""First-run (and version-bump) ethical-use agreement.

This tool only ever reads public, already-published data: it checks
whether a handle/profile page exists, reads public MX/DNS/WHOIS records,
and parses a phone number's public numbering-plan metadata. It does not
access private accounts, bypass logins, or pull data that isn't already
public. The agreement exists so a user can't claim later they didn't
know what the tool does or doesn't cover.
"""

import json
from pathlib import Path

from . import __version__

AGREEMENT_VERSION = 1

AGREEMENT_TEXT = f"""\
[brand]Mr.S Intelligence v{__version__}[/]
[accent]Ethical use agreement[/]

This tool only looks up information that is already public:
  • whether a username exists on a public platform (HTTP response only)
  • public DNS / MX / WHOIS records for a domain
  • public numbering-plan metadata for a phone number (carrier, region)

It does NOT log in anywhere, bypass authentication, access private
data, or touch any system you don't have permission to query.

By continuing you agree that:
  1. You will only run this against targets you own, or have explicit
     permission to investigate (yourself, your own infra, a client under
     a signed agreement, a CTF/lab environment, etc).
  2. You will not use results to harass, stalk, impersonate, or
     intimidate anyone.
  3. You are responsible for complying with the laws that apply to you,
     including your local cybercrime / data-protection law.

Type [accent]I AGREE[/] to continue, or anything else to exit.
"""


def _state_path() -> Path:
    base = Path.home() / ".mrs-intel"
    base.mkdir(parents=True, exist_ok=True)
    return base / "agreement.json"


def already_accepted() -> bool:
    p = _state_path()
    if not p.exists():
        return False
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data.get("version") == AGREEMENT_VERSION
    except Exception:
        return False


def record_acceptance() -> None:
    _state_path().write_text(
        json.dumps({"version": AGREEMENT_VERSION}), encoding="utf-8"
    )


def gate(console) -> bool:
    """Show the agreement if needed. Returns True if the user may proceed."""
    if already_accepted():
        return True
    console.print(AGREEMENT_TEXT)
    answer = console.input("[accent]> [/]").strip()
    if answer.upper() == "I AGREE":
        record_acceptance()
        return True
    console.print("[bad]Agreement not accepted — exiting.[/]")
    return False
