import hashlib
import random
import re
import smtplib
import socket
import string

import dns.resolver

from . import core

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s.]+(\.[^@\s.]+)+$")

DISPOSABLE = {
    "mailinator.com", "guerrillamail.com", "10minutemail.com", "tempmail.com",
    "temp-mail.org", "yopmail.com", "sharklasers.com", "throwawaymail.com",
    "trashmail.com", "getnada.com", "maildrop.cc", "dispostable.com",
    "fakeinbox.com", "mintemail.com", "mytemp.email",
}

ROLE = {
    "admin", "administrator", "info", "support", "sales", "contact", "hello",
    "help", "billing", "accounts", "noreply", "no-reply", "postmaster",
    "webmaster", "abuse", "security", "office", "team", "marketing", "hr",
}


def _mx(domain):
    try:
        answers = dns.resolver.resolve(domain, "MX", lifetime=10)
        hosts = [str(r.exchange).rstrip(".") for r in sorted(answers, key=lambda r: r.preference)]
        return [h for h in hosts if h]
    except Exception:
        return []


def _smtp_probe(mx_host, addr, sender, timeout=15):
    """Best-effort mailbox check over port 25. Many networks block outbound
    25 entirely and many mail servers rate-limit or silently accept
    everything (catch-all), so this is informational, not proof."""
    try:
        smtp = smtplib.SMTP(mx_host, 25, timeout=timeout, local_hostname="probe.local")
    except (socket.timeout, OSError) as e:
        return "unreachable", type(e).__name__

    try:
        smtp.ehlo_or_helo_if_needed()
        code, _ = smtp.mail(sender)
        if code != 250:
            return "error", f"MAIL FROM -> {code}"
        code, resp = smtp.rcpt(addr)
        text = resp.decode("utf-8", "replace")[:200]
        if code in (250, 251):
            return "accepted", text
        if code in (550, 551, 553):
            return "rejected", text
        return "unknown", f"{code} {text}"
    except (socket.timeout, smtplib.SMTPServerDisconnected, OSError) as e:
        return "error", type(e).__name__
    finally:
        try:
            smtp.quit()
        except Exception:
            pass


def _gravatar(addr):
    h = hashlib.md5(addr.strip().lower().encode()).hexdigest()
    out = {"hash": h, "profile": None}
    try:
        r = core.get(f"https://gravatar.com/{h}.json", timeout=12)
        if r.status_code == 200:
            e = r.json().get("entry", [{}])[0]
            out["profile"] = {
                "display_name": e.get("displayName"),
                "real_name": (e.get("name") or {}).get("formatted"),
                "about": e.get("aboutMe"),
                "location": e.get("currentLocation"),
                "urls": [u.get("value") for u in e.get("urls", [])],
                "accounts": [
                    {"site": a.get("shortname"), "user": a.get("username"), "url": a.get("url")}
                    for a in e.get("accounts", [])
                ],
                "photo": (e.get("thumbnailUrl") or
                          (e.get("photos") or [{}])[0].get("value")),
            }
    except Exception:
        pass
    return out


def run(addr, deep=False, timeout=15):
    addr = addr.strip()
    report = {"target": addr, "valid_syntax": bool(EMAIL_RE.match(addr)), "sections": {}}

    if not report["valid_syntax"]:
        return report

    local, domain = addr.rsplit("@", 1)
    domain = domain.lower()

    report["sections"]["identity"] = {
        "local_part": local,
        "domain": domain,
        "role_account": local.lower() in ROLE,
        "disposable": domain in DISPOSABLE,
        "plus_tagged": "+" in local,
    }

    mx = _mx(domain)
    report["sections"]["dns"] = {"mx": mx, "deliverable_domain": bool(mx)}

    if mx:
        status, detail = _smtp_probe(mx[0], addr, f"probe@{domain}", timeout)
        section = {"status": status, "detail": detail, "catch_all": None}
        if status in ("accepted", "unknown"):
            rnd = "".join(random.choices(string.ascii_lowercase + string.digits, k=24))
            cstatus, _ = _smtp_probe(mx[0], f"{rnd}@{domain}", f"probe@{domain}", timeout)
            section["catch_all"] = cstatus == "accepted"
        report["sections"]["mailbox"] = section

    report["sections"]["gravatar"] = _gravatar(addr)

    if deep:
        from . import domain as dom
        report["sections"]["domain_intel"] = dom.run(domain, timeout=timeout)

    return report
