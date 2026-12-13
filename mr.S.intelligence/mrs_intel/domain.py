import dns.resolver

from . import core

RECORD_TYPES = ("A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA")


def _records(domain, rtype):
    try:
        return [str(r).strip('"') for r in dns.resolver.resolve(domain, rtype, lifetime=10)]
    except Exception:
        return []


def run(domain, timeout=15):
    domain = domain.strip().lower().split("://")[-1].split("/")[0].rstrip(".")
    out = {"domain": domain, "dns": {}, "whois": None, "geo": [], "subdomains": []}

    for rtype in RECORD_TYPES:
        vals = _records(domain, rtype)
        if vals:
            out["dns"][rtype] = vals

    try:
        import whois
        w = whois.whois(domain)
        out["whois"] = {
            k: (v if isinstance(v, (str, int, list)) else str(v))
            for k, v in dict(w).items()
            if v and k in ("registrar", "creation_date", "expiration_date",
                           "updated_date", "name_servers", "emails", "org",
                           "country", "name", "status")
        }
    except Exception as e:
        out["whois"] = {"error": type(e).__name__}

    ips = out["dns"].get("A", [])[:8]
    if ips:
        try:
            r = core.post("http://ip-api.com/batch",
                          json=[{"query": ip} for ip in ips], timeout=12)
            if r.status_code == 200:
                out["geo"] = [
                    {k: d.get(k) for k in ("query", "country", "regionName", "city",
                                           "isp", "org", "as", "lat", "lon", "timezone")}
                    for d in r.json()
                ]
        except Exception:
            pass

    try:
        r = core.get(f"https://crt.sh/?q=%25.{domain}&output=json", timeout=25)
        if r.status_code == 200:
            names = set()
            for row in r.json():
                for n in row.get("name_value", "").splitlines():
                    n = n.strip().lower().lstrip("*.")
                    if n and (n == domain or n.endswith("." + domain)):
                        names.add(n)
            out["subdomains"] = sorted(names)[:300]
    except Exception:
        pass

    return out
