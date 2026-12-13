import re
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import core
from .sites import SITES

HANDLE_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")

BLOCK_CODES = (401, 403, 429, 999)

# Phrases that show up on anti-bot / challenge pages. These get served with
# HTTP 200, which used to make this tool report "found" on a page that is
# actually just a captcha wall, not a profile. Checked before anything else.
BLOCK_MARKERS = (
    "<title>just a moment", "<title>attention required", "<title>access denied",
    "verify you are a human", "checking your browser", "cf-browser-verification",
    "px-captcha",
)


def _probe(site, username, timeout):
    url = site["url"].format(u=username)
    try:
        r = core.get(url, timeout=timeout)
    except Exception as e:
        return {"site": site["name"], "url": url, "status": "error", "detail": type(e).__name__}

    body = r.text[:200_000].lower()
    code = r.status_code

    if any(marker in body for marker in BLOCK_MARKERS):
        return {"site": site["name"], "url": url, "status": "blocked", "detail": "challenge page"}

    if code in BLOCK_CODES:
        return {"site": site["name"], "url": url, "status": "blocked", "detail": f"HTTP {code}"}

    if code in (404, 410):
        return {"site": site["name"], "url": url, "status": "not_found", "detail": f"HTTP {code}"}
    if code != 200:
        return {"site": site["name"], "url": url, "status": "blocked", "detail": f"HTTP {code}"}

    if site.get("absent") and site["absent"] in body:
        return {"site": site["name"], "url": url, "status": "not_found", "detail": "HTTP 200 / absent marker"}

    if site.get("present"):
        if site["present"].lower() in body:
            return {"site": site["name"], "url": url, "status": "found", "detail": "present marker"}
        return {"site": site["name"], "url": url, "status": "not_found", "detail": "marker missing"}

    return {"site": site["name"], "url": url, "status": "found", "detail": "HTTP 200"}


def scan(username, threads=12, timeout=15, progress=None):
    if not HANDLE_RE.match(username):
        raise ValueError("handle must be 1-64 chars: letters, digits, . _ -")

    results = []
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = {pool.submit(_probe, s, username, timeout): s for s in SITES}
        for fut in as_completed(futures):
            res = fut.result()
            results.append(res)
            if progress:
                progress(res)

    order = {"found": 0, "blocked": 1, "error": 2, "not_found": 3}
    results.sort(key=lambda r: (order[r["status"]], r["site"].lower()))
    return results
