"""Search eBay in 12 countries for a car part, through eBay's official Browse API.

Setup, once:
  1. Make a free account at https://developer.ebay.com and create a Production keyset.
  2. In PowerShell, run these two lines with your own keys, then open a new PowerShell window:
       setx EBAY_CLIENT_ID "your App ID (Client ID)"
       setx EBAY_CLIENT_SECRET "your Cert ID (Client Secret)"

Use (Parts Finder builds this line for you):
  python ebay_search.py --en "Nissan Patrol Y61 Dashboard" --de "Nissan Patrol Y61 Armaturenbrett" --car "Nissan Patrol Y61"
  python ebay_search.py --pn 12345-67890
  python ebay_search.py --selftest
Results open in your browser as ebay-results.html.
"""
import argparse
import base64
import html
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

API = "https://api.ebay.com"
# marketplace, country, drive side, which words it searches with (en, de, or car = car name only)
MARKETS = [
    ("EBAY_US", "USA", "LHD", "en"),
    ("EBAY_CA", "Canada", "LHD", "en"),
    ("EBAY_DE", "Germany", "LHD", "de"),
    ("EBAY_AT", "Austria", "LHD", "de"),
    ("EBAY_CH", "Switzerland", "LHD", "de"),
    ("EBAY_FR", "France", "LHD", "car"),
    ("EBAY_IT", "Italy", "LHD", "car"),
    ("EBAY_ES", "Spain", "LHD", "car"),
    ("EBAY_NL", "Netherlands", "LHD", "car"),
    ("EBAY_GB", "United Kingdom", "RHD", "en"),
    ("EBAY_IE", "Ireland", "RHD", "en"),
    ("EBAY_AU", "Australia", "RHD", "en"),
]
BUY = {"FIXED_PRICE": "Buy it now", "AUCTION": "Auction", "BEST_OFFER": "Best offer"}
SETUP = """eBay keys not found.
1. Make a free account at https://developer.ebay.com and create a Production keyset.
2. In PowerShell run, with your own keys:
     setx EBAY_CLIENT_ID "your App ID"
     setx EBAY_CLIENT_SECRET "your Cert ID"
3. Open a new PowerShell window and run this again."""


def words_for(kind, a):
    if a.pn:
        return a.pn
    return {"en": a.en, "de": a.de or a.en, "car": a.car or a.en}[kind]


def get_token(cid, secret):
    basic = base64.b64encode(f"{cid}:{secret}".encode()).decode()
    body = urllib.parse.urlencode({"grant_type": "client_credentials",
                                   "scope": "https://api.ebay.com/oauth/api_scope"}).encode()
    req = urllib.request.Request(API + "/identity/v1/oauth2/token", data=body, headers={
        "Authorization": "Basic " + basic, "Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["access_token"]


def search_url(q, limit):
    return API + "/buy/browse/v1/item_summary/search?" + urllib.parse.urlencode({"q": q, "limit": limit})


def search(token, market, q, limit):
    req = urllib.request.Request(search_url(q, limit), headers={
        "Authorization": "Bearer " + token, "X-EBAY-C-MARKETPLACE-ID": market})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("itemSummaries", [])


def e(v):
    return html.escape(str(v if v is not None else ""))


def safe(url):
    return url if isinstance(url, str) and url.startswith("https://") else ""


def card(it):
    price = it.get("price") or {}
    img = safe((it.get("image") or {}).get("imageUrl") or ((it.get("thumbnailImages") or [{}])[0]).get("imageUrl"))
    seller = it.get("seller") or {}
    fb = seller.get("feedbackPercentage")
    bits = [it.get("condition"), (it.get("itemLocation") or {}).get("country"),
            f"seller {fb}%" if fb else None,
            ", ".join(BUY.get(b, b) for b in it.get("buyingOptions") or []) or None]
    return (f'<a class="it" href="{e(safe(it.get("itemWebUrl")))}" target="_blank" rel="noopener">'
            + (f'<img src="{e(img)}" alt="" loading="lazy">' if img else '<span class="noimg"></span>')
            + f'<span><b>{e(it.get("title"))}</b><span class="pr">{e(price.get("value"))} {e(price.get("currency"))}</span>'
            + f'<span class="meta">{e(" · ".join(b for b in bits if b))}</span></span></a>')


def section(label, drive, q, items, err):
    body = "".join(card(i) for i in items) or f'<p class="none">{e(err or "No listings found.")}</p>'
    return (f'<section><h2>{e(label)} <span class="tag {drive.lower()}">{drive}</span> '
            f'<small>{len(items)} results for "{e(q)}"</small></h2><div class="grid">{body}</div></section>')


def page(title, sections, total):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>eBay results</title>
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ece0c8,#191611);--panel:light-dark(#fbf7ef,#231f18);--ink:light-dark(#1c1a16,#efe8da);--mute:light-dark(#5e574b,#b3a993);--line:light-dark(#d3c3a3,#3b3428);--acc:light-dark(#1d6fb8,#78b6ee)}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;padding:24px max(4vw,16px);background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,sans-serif}}
h1{{font-size:clamp(28px,4vw,40px);line-height:1.1;margin:0 0 4px}}h2{{font-size:20px;margin:28px 0 8px;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline}}
small,.meta,.none{{color:var(--mute);font-size:13px;font-weight:400}}
.tag{{font-size:12px;padding:3px 6px;border:1px solid currentColor;border-radius:4px}}.lhd{{color:var(--acc)}}.rhd{{color:var(--mute)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px}}
.it{{display:grid;grid-template-columns:88px minmax(0,1fr);gap:10px;padding:10px;background:var(--panel);border:1px solid var(--line);border-radius:8px;color:inherit;text-decoration:none}}
.it:hover{{border-color:var(--acc)}}.it img,.noimg{{width:88px;height:88px;object-fit:cover;border-radius:4px;background:var(--line)}}
.it b{{display:block;font-weight:600;overflow-wrap:anywhere}}.pr{{display:block;font-weight:700;color:var(--acc);white-space:nowrap}}
</style></head><body><h1>{total} eBay listings</h1>
<p class="meta">{e(title)}. Prices are in each site's currency, before shipping and UAE duty. LHD = left-hand-drive country, RHD = right-hand-drive country.</p>
{''.join(sections)}</body></html>"""


def selftest():
    a = argparse.Namespace(en="Patrol Y61 dash", de=None, car="Patrol Y61", pn=None)
    assert words_for("de", a) == "Patrol Y61 dash"
    assert words_for("car", a) == "Patrol Y61"
    a.pn = "12345-67890"
    assert words_for("car", a) == "12345-67890"
    assert "q=a+b%26c" in search_url("a b&c", 5)
    bad = card({"title": "<script>x</script>", "itemWebUrl": "javascript:alert(1)"})
    assert "<script>" not in bad and "javascript:" not in bad
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser(description="Search eBay in 12 countries for a car part.")
    ap.add_argument("--en", help="English words, e.g. 'Nissan Patrol Y61 Dashboard'")
    ap.add_argument("--de", help="German words, for Germany, Austria and Switzerland")
    ap.add_argument("--car", help="Car name only, for France, Italy, Spain and the Netherlands")
    ap.add_argument("--pn", help="Part number, used in every country")
    ap.add_argument("--limit", type=int, default=20, help="Results per country, 1-200 (default 20)")
    ap.add_argument("--out", default="ebay-results.html", help="Where to save the results page")
    ap.add_argument("--selftest", action="store_true", help="Check the script without contacting eBay")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.en or a.pn):
        ap.error("give English words with --en, or a part number with --pn")
    cid, secret = os.environ.get("EBAY_CLIENT_ID"), os.environ.get("EBAY_CLIENT_SECRET")
    if not (cid and secret):
        sys.exit(SETUP)
    try:
        token = get_token(cid, secret)
    except urllib.error.HTTPError as err:
        sys.exit(f"eBay refused the keys (error {err.code}). Check they are your Production App ID and Cert ID.")
    except urllib.error.URLError as err:
        sys.exit(f"Could not reach eBay: {err.reason}")
    limit = max(1, min(a.limit, 200))
    sections, total = [], 0
    for market, label, drive, kind in MARKETS:
        q, err, items = words_for(kind, a), "", []
        try:
            items = search(token, market, q, limit)
        except urllib.error.HTTPError as x:
            err = f"eBay error {x.code} for this country."
        except urllib.error.URLError as x:
            err = f"Network error: {x.reason}"
        total += len(items)
        print(f"{label:15} {drive}  {len(items):3} results  {err}")
        sections.append(section(label, drive, q, items, err))
    out = Path(a.out).resolve()
    out.write_text(page(a.pn or a.en, sections, total), encoding="utf-8")
    print(f"\n{total} listings saved to {out}")
    webbrowser.open(out.as_uri())


if __name__ == "__main__":
    main()
