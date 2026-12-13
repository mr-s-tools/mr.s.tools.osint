import argparse
import sys

from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.prompt import Prompt

from . import __version__, consent, email as email_mod, domain as domain_mod
from . import phone as phone_mod, username as username_mod, report
from .report import console
from .sites import SITES
from .theme import BANNER, TAGLINE


def _emit(payload, args):
    if getattr(args, "json", None):
        report.write_json(args.json, payload)
    if getattr(args, "html", None):
        report.write_html(args.html, payload)


# --------------------------------------------------------------- commands

def cmd_user(args):
    try:
        with Progress(SpinnerColumn(), TextColumn("{task.description}"),
                      BarColumn(), TextColumn("{task.completed}/{task.total}"),
                      console=console, transient=True) as prog:
            task = prog.add_task("scanning platforms", total=len(SITES))
            results = username_mod.scan(
                args.handle, threads=args.threads, timeout=args.timeout,
                progress=lambda _: prog.advance(task))
    except ValueError as e:
        console.print(f"[bad]{e}[/]")
        return 2

    found = report.render_username(args.handle, results, args.all)
    _emit({"username": results}, args)
    return 0 if found else 1


def cmd_email(args):
    data = email_mod.run(args.address, deep=args.deep, timeout=args.timeout)
    console.print(f"[brand]email[/] {args.address}")
    if not data["valid_syntax"]:
        console.print("[bad]invalid syntax[/]")
        return 2
    for name, section in data["sections"].items():
        report.render_section(name, section)
    _emit(data, args)
    return 0


def cmd_phone(args):
    data = phone_mod.run(args.number, timeout=args.timeout)
    report.render_section("phone", data)
    _emit(data, args)
    return 0


def cmd_domain(args):
    data = domain_mod.run(args.domain, timeout=args.timeout)
    report.render_section("domain", data)
    _emit(data, args)
    return 0


def cmd_all(args):
    payload = {}
    if not any((args.handle, args.address, args.number, args.domain)):
        console.print("[bad]give at least one of --handle --address --number --domain[/]")
        return 2
    if args.handle:
        try:
            payload["username"] = username_mod.scan(args.handle, threads=args.threads, timeout=args.timeout)
        except ValueError as e:
            console.print(f"[bad]{e}[/]")
            return 2
        report.render_username(args.handle, payload["username"], args.all)
    if args.address:
        payload["email"] = email_mod.run(args.address, deep=True, timeout=args.timeout)
    if args.number:
        payload["phone"] = phone_mod.run(args.number, timeout=args.timeout)
    if args.domain:
        payload["domain"] = domain_mod.run(args.domain, timeout=args.timeout)
    for key in ("email", "phone", "domain"):
        if key in payload:
            report.render_section(key, payload[key])
    _emit(payload, args)
    return 0


def cmd_sites(args):
    for s in SITES:
        console.print(f"[bold]{s['name']}[/]  [dim]{s['url']}[/]")
    console.print(f"\n{len(SITES)} platforms")
    return 0


# --------------------------------------------------------------- argparse

def build_parser():
    p = argparse.ArgumentParser(
        prog="mrs-intel", description="Username / email / phone / domain OSINT recon")
    p.add_argument("-V", "--version", action="version", version=f"mrs-intel {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    def common(sp):
        sp.add_argument("-j", "--json", metavar="FILE", help="write JSON report")
        sp.add_argument("-H", "--html", metavar="FILE", help="write HTML report")
        sp.add_argument("-t", "--timeout", type=int, default=15, help="per-request timeout")
        sp.add_argument("-T", "--threads", type=lambda v: max(1, int(v)), default=12, help="concurrency")

    u = sub.add_parser("user", help="enumerate a handle across platforms")
    u.add_argument("handle")
    u.add_argument("-a", "--all", action="store_true", help="also show misses")
    common(u)
    u.set_defaults(func=cmd_user)

    e = sub.add_parser("email", help="validate an address, MX, SMTP, Gravatar")
    e.add_argument("address")
    e.add_argument("--deep", action="store_true", help="also recon the mail domain")
    common(e)
    e.set_defaults(func=cmd_email)

    ph = sub.add_parser("phone", help="parse and enrich a number")
    ph.add_argument("number")
    common(ph)
    ph.set_defaults(func=cmd_phone)

    d = sub.add_parser("domain", help="DNS, WHOIS, geolocation, subdomains")
    d.add_argument("domain")
    common(d)
    d.set_defaults(func=cmd_domain)

    a = sub.add_parser("all", help="run every module on a target")
    a.add_argument("--handle")
    a.add_argument("--address")
    a.add_argument("--number")
    a.add_argument("--domain")
    a.add_argument("-a", "--all", action="store_true")
    common(a)
    a.set_defaults(func=cmd_all)

    s = sub.add_parser("sites", help="list supported platforms")
    s.set_defaults(func=cmd_sites)
    return p


# ------------------------------------------------------- interactive mode
# Used when mrs-intel is launched with no arguments at all (e.g. a double
# click on the .exe). Asks what to look up instead of just exiting.

class _Args:
    """Lightweight stand-in for argparse.Namespace with sane defaults."""
    def __init__(self, **kw):
        self.json = None
        self.html = None
        self.timeout = 15
        self.threads = 12
        self.all = False
        for k, v in kw.items():
            setattr(self, k, v)


def interactive():
    console.print(BANNER)
    console.print(TAGLINE)
    console.print()

    if not consent.gate(console):
        return 1

    console.print("[brand]What do you want to look up?[/]")
    console.print("  [accent]1[/] username   [accent]2[/] email   "
                  "[accent]3[/] phone   [accent]4[/] domain   [accent]5[/] list platforms")
    choice = Prompt.ask("choice", choices=["1", "2", "3", "4", "5"], default="1")

    if choice == "1":
        handle = Prompt.ask("handle")
        show_all = Prompt.ask("show misses too? (y/N)", default="n").lower().startswith("y")
        return cmd_user(_Args(handle=handle, all=show_all))
    if choice == "2":
        address = Prompt.ask("email address")
        deep = Prompt.ask("also recon the mail domain? (y/N)", default="n").lower().startswith("y")
        return cmd_email(_Args(address=address, deep=deep))
    if choice == "3":
        number = Prompt.ask("phone number (with country code, e.g. +1...)")
        return cmd_phone(_Args(number=number))
    if choice == "4":
        domain = Prompt.ask("domain")
        return cmd_domain(_Args(domain=domain))
    return cmd_sites(_Args())


# --------------------------------------------------------------- entry

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv

    if not argv:
        try:
            code = interactive()
            console.input("\npress Enter to exit")
            return code
        except (KeyboardInterrupt, EOFError):
            console.print("\n[warn]interrupted[/]")
            return 130

    args = build_parser().parse_args(argv)
    if not consent.gate(console):
        return 1
    console.print(BANNER)
    try:
        return args.func(args)
    except KeyboardInterrupt:
        console.print("\n[warn]interrupted[/]")
        return 130
