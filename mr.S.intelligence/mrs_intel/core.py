import random
import threading

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

UA_POOL = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:123.0) Gecko/20100101 Firefox/123.0",
]

_local = threading.local()


def session() -> requests.Session:
    """One session per thread; retries on transient junk."""
    s = getattr(_local, "s", None)
    if s is not None:
        return s
    s = requests.Session()
    retry = Retry(total=2, backoff_factor=0.6,
                  status_forcelist=(429, 500, 502, 503, 504),
                  allowed_methods=frozenset({"GET", "POST", "HEAD"}))
    adapter = HTTPAdapter(max_retries=retry, pool_connections=32, pool_maxsize=32)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    s.headers.update({
        "User-Agent": random.choice(UA_POOL),
        "Accept": "text/html,application/json;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    })
    _local.s = s
    return s


def get(url, timeout=15, **kw):
    return session().get(url, timeout=timeout, allow_redirects=True, **kw)


def post(url, timeout=15, **kw):
    return session().post(url, timeout=timeout, **kw)


def head(url, timeout=10, **kw):
    return session().head(url, timeout=timeout, allow_redirects=True, **kw)
