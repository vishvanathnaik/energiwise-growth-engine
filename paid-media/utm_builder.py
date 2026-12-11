"""Build and validate UTM-tagged URLs according to paid-media/utm-tracking-plan.md.

Usage:
  python3 paid-media/utm_builder.py --source meta --medium paid-social --objective leads \
      --product pv-speicher --region bb-ber --month 202701 --content c2-29cent_4x5_v1 \
      --url https://energiwise.example/fuer-familien [--term a1-family]
  python3 paid-media/utm_builder.py --selftest
"""
import argparse
import re
import sys
from urllib.parse import urlencode, urlparse

SOURCES = {"google", "bing", "meta", "linkedin", "youtube", "newsletter", "crm", "referral"}
MEDIUMS = {"cpc", "paid-social", "organic-social", "email", "referral", "video", "display"}
OBJECTIVES = {"awareness", "traffic", "leads", "retarget", "nurture", "referral"}
PRODUCTS = {"pv-speicher", "speicher-nachruesten", "ems", "brand"}
REGIONS = {"bb-ber", "hh", "muc", "all"}
TOKEN = re.compile(r"^[a-z0-9-]+$")
CONTENT = re.compile(r"^[a-z0-9-]+(_[a-z0-9-]+)*$")


class UtmError(ValueError):
    pass


def build(url, source, medium, objective, product, region, month, content, term=None):
    errs = []
    if not (source in SOURCES or source.startswith("partner-")): errs.append(f"source '{source}' not allowed")
    if medium not in MEDIUMS: errs.append(f"medium '{medium}' not allowed")
    if objective not in OBJECTIVES: errs.append(f"objective '{objective}' not allowed")
    if product not in PRODUCTS: errs.append(f"product '{product}' not allowed")
    if region not in REGIONS: errs.append(f"region '{region}' not allowed")
    if not re.fullmatch(r"20\d{2}(0[1-9]|1[0-2])", month): errs.append(f"month '{month}' must be yyyymm")
    if not CONTENT.match(content): errs.append(f"content '{content}' must be lowercase tokens joined by _")
    if term and not (TOKEN.match(term) or term == "{keyword}"): errs.append(f"term '{term}' invalid")
    p = urlparse(url)
    if p.scheme != "https" or not p.netloc: errs.append("url must be absolute https")
    if p.query: errs.append("url must not already contain a query string")
    if errs:
        raise UtmError("; ".join(errs))
    params = {"utm_source": source, "utm_medium": medium, "utm_campaign": f"{objective}_{product}_{region}_{month}", "utm_content": content}
    if term:
        params["utm_term"] = term
    return f"{url}?{urlencode(params, safe='{}')}"


def selftest():
    ok = build("https://energiwise.example/fuer-familien", "meta", "paid-social", "leads", "pv-speicher", "bb-ber", "202701", "c2-29cent_4x5_v1", "a1-family")
    assert "utm_campaign=leads_pv-speicher_bb-ber_202701" in ok, ok
    for bad in [dict(source="Facebook"), dict(month="2027-01"), dict(content="C2 Ad")]:
        args = dict(url="https://energiwise.example/", source="meta", medium="paid-social", objective="leads", product="pv-speicher", region="bb-ber", month="202701", content="c2")
        args.update(bad)
        try:
            build(**args)
            raise AssertionError(f"expected failure for {bad}")
        except UtmError:
            pass
    print("utm_builder selftest: OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    for a in ["url", "source", "medium", "objective", "product", "region", "month", "content", "term"]:
        ap.add_argument(f"--{a}")
    a = ap.parse_args()
    if a.selftest:
        selftest(); sys.exit(0)
    try:
        print(build(a.url, a.source, a.medium, a.objective, a.product, a.region, a.month, a.content, a.term))
    except (UtmError, TypeError) as e:
        print(f"ERROR: {e}", file=sys.stderr); sys.exit(2)
