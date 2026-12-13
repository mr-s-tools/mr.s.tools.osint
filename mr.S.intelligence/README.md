# Mr.S Intelligence

Public-source OSINT recon: check a username across dozens of platforms,
sanity-check an email address (syntax, MX, Gravatar), parse a phone
number's public numbering-plan metadata, or pull DNS/WHOIS/subdomain
data for a domain.

**Everything this tool touches is already public.** It does not log
into anything, bypass authentication, or access private data. See
[Scope & limits](#scope--limits) below.

## Install

```
pip install -r requirements.txt
python main.py
```

Or build a standalone Windows exe:

```
build.bat
```
This produces `dist\mrs-intel.exe`. **Run it from a terminal** (`mrs-intel.exe user somehandle`)
to see subcommand output, or just double-click it — v2 now includes an
interactive menu that runs automatically when there are no arguments.

## Usage

```
mrs-intel user <handle>     [-a/--all] [-j report.json] [-H report.html]
mrs-intel email <address>   [--deep]
mrs-intel phone <number>    (include country code, e.g. +15551234567)
mrs-intel domain <domain>
mrs-intel all --handle X --address Y --number Z --domain W
mrs-intel sites              # list every platform checked
```

Flags common to every lookup: `-t/--timeout` (seconds), `-T/--threads`
(username scan concurrency), `-j/--json FILE`, `-H/--html FILE`.

## What's new in v2

- **Fixed false positives**: a block/captcha page on a platform used to
  get reported as "found" because it returned HTTP 200. It's now
  recognized and reported as `blocked` instead, so results are no
  longer wrong on sites that rate-limit or challenge the scanner.
- Fixed a broken import (`main.py` pointed at a package name that
  didn't exist, which is almost certainly why double-clicking the old
  exe looked like it "needed cmd" — it was crashing instantly).
- No-argument interactive mode for double-click use.
- A first-run ethical-use agreement (see below).
- Rebuilt terminal and HTML report output.
- Removed the old single-file script so there's one implementation to
  maintain, not two.

## First run

The first time you run `mrs-intel`, it shows a short ethical-use agreement
and asks you to type `I AGREE`. This is recorded locally
(`~/.mrs-intel/agreement.json`) so you only see it once per version.

## Scope & limits

| Module    | What it actually does                                           |
|-----------|-------------------------------------------------------------------|
| `user`    | Sends a normal GET to each platform's public profile URL and reads the HTTP response — same as opening the page in a browser. |
| `email`   | Checks syntax, looks up public MX records, and (best-effort) opens an SMTP handshake to see if a mail server accepts the address. Many providers block this or accept everything, so treat it as a hint, not proof. |
| `phone`   | Parses the number against the public international numbering plan — country, region, carrier range, timezone. No lookup against any private database. |
| `domain`  | Public DNS, WHOIS, IP geolocation, and certificate-transparency subdomain data — all already published for anyone to query. |

This tool does **not**: brute-force logins, bypass 2FA/CAPTCHAs, access
anything behind authentication, scrape private profile data, or touch
systems you don't have permission to query.

## Legal

You're responsible for how you use this. Only run it against targets
you own or have explicit permission to investigate. See `LICENSE` for
the full terms, and the agreement shown on first launch.
