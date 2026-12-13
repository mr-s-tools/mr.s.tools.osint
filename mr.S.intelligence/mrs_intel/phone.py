import phonenumbers
from phonenumbers import carrier, geocoder
from phonenumbers import timezone as pn_tz


def run(raw, timeout=15):
    raw = raw.strip()
    if not raw.startswith("+"):
        return {"target": raw, "error": "include the country code, starting with +"}
    try:
        n = phonenumbers.parse(raw, None)
    except phonenumbers.NumberParseException as e:
        return {"target": raw, "error": str(e)}

    return {
        "target": raw,
        "valid": phonenumbers.is_valid_number(n),
        "possible": phonenumbers.is_possible_number(n),
        "e164": phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.E164),
        "international": phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.INTERNATIONAL),
        "national": phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.NATIONAL),
        "country_code": n.country_code,
        "region": phonenumbers.region_code_for_number(n),
        "carrier": carrier.name_for_number(n, "en") or None,
        "line_type": {0: "fixed line", 1: "mobile", 2: "fixed line or mobile", 3: "toll free",
                      4: "premium rate", 5: "shared cost", 6: "voip", 7: "personal",
                      8: "pager", 9: "uan", 10: "voicemail"}.get(phonenumbers.number_type(n), "unknown"),
        "location": geocoder.description_for_number(n, "en") or None,
        "timezones": list(pn_tz.time_zones_for_number(n)),
    }
