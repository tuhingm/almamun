#!/usr/bin/env python3
"""Nightly copy of US macro series for the OES Data Cleaning Lab.

Fetches each series in oes/data/us-macro-series.json straight from the agency that
publishes it (BLS, the Federal Reserve Bank of New York, the US Treasury), not from
FRED, and writes one JSON file that the Lab loads from the same website.

Standard library only. Usage:
    python tools/us-macro/build_us_macro.py --out oes/data/us-macro.json         # nightly (updates recent years)
    python tools/us-macro/build_us_macro.py --full --check --out /tmp/x.json      # pull-request check: fetch everything, fail on gaps
"""
import argparse, csv, datetime as dt, io, json, os, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CATALOG = os.path.join(ROOT, "oes", "data", "us-macro-series.json")
START_YEAR = 1990
UA = "OES-us-macro-builder/1.0 (+https://github.com/tuhingm/almamun)"

BLS_URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
NYFED_URL = "https://markets.newyorkfed.org/api/rates/all/search.json?startDate={start}&endDate={end}&type=rate"
TSY_URL = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{year}/all"
           "?type=daily_treasury_yield_curve&field_tdr_date_value={year}&page&_format=csv")
SOURCES = {
    "bls": {"name": "US Bureau of Labor Statistics", "site": "https://www.bls.gov/data/",
            "citation": "U.S. Bureau of Labor Statistics, series {code}, retrieved through the BLS Public Data API"},
    "nyfed": {"name": "Federal Reserve Bank of New York", "site": "https://www.newyorkfed.org/markets/reference-rates",
              "citation": "Federal Reserve Bank of New York, {code} reference rate, monthly average computed by OES"},
    "treasury": {"name": "US Department of the Treasury", "site": "https://home.treasury.gov/resource-center/data-chart-center/interest-rates",
                 "citation": "U.S. Department of the Treasury, daily par yield curve rates ({code}), monthly average computed by OES"},
}


def http(url, data=None, tries=4):
    """GET (or POST JSON) with retries; returns text."""
    body = json.dumps(data).encode() if data is not None else None
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=body, headers={"User-Agent": UA, "Accept": "*/*", **({"Content-Type": "application/json"} if body else {})})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8-sig")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError("request failed after %d tries: %s (%s)" % (tries, url.split("?")[0], last))


def num(v):
    try:
        x = float(str(v).replace(",", "").strip())
        return x if x == x else None
    except (TypeError, ValueError):
        return None


def monthly_mean(daily):
    """{'YYYY-MM-DD': value} -> {'YYYY-MM': mean} rounded to 4 decimals."""
    acc = {}
    for d, v in daily.items():
        if v is None:
            continue
        acc.setdefault(d[:7], []).append(v)
    return {m: round(sum(xs) / len(xs), 4) for m, xs in acc.items()}


# ---------- BLS ----------
def bls_period(year, period):
    if period.startswith("M") and period != "M13":
        return "%s-%s" % (year, period[1:])
    if period.startswith("Q") and period[1:].isdigit() and 1 <= int(period[1:]) <= 4:
        return "%sQ%d" % (year, int(period[1:]))
    return None  # annual averages (M13, A01) and semi-annual (S01, S02) are left out


def fetch_bls(codes, first, last, log):
    out = {c: {} for c in codes}
    for b in range(0, len(codes), 25):
        batch = codes[b:b + 25]
        for y0 in range(first, last + 1, 10):
            y1 = min(y0 + 9, last)
            j = json.loads(http(BLS_URL, {"seriesid": batch, "startyear": str(y0), "endyear": str(y1)}))
            if j.get("status") != "REQUEST_SUCCEEDED":
                raise RuntimeError("BLS: %s %s" % (j.get("status"), "; ".join(j.get("message") or [])))
            for m in j.get("message") or []:
                log("  BLS note (%d-%d): %s" % (y0, y1, m))
            for s in (j.get("Results") or {}).get("series") or []:
                for d in s.get("data") or []:
                    p = bls_period(d.get("year"), d.get("period", ""))
                    if p:
                        out.setdefault(s.get("seriesID"), {})[p] = num(d.get("value"))
            time.sleep(1)
    return out


# ---------- New York Fed reference rates ----------
def find_rows(j):
    if isinstance(j, dict):
        if isinstance(j.get("refRates"), list):
            return j["refRates"]
        for v in j.values():
            r = find_rows(v)
            if r:
                return r
    if isinstance(j, list) and j and isinstance(j[0], dict) and "effectiveDate" in j[0]:
        return j
    return []


def fetch_nyfed(codes, first, last, log):
    daily = {c: {} for c in codes}
    for y in range(max(first, 2016), last + 1):  # the markets API starts in 2016 (EFFR history before that is not served there)
        end = min(dt.date(y, 12, 31), dt.date.today())
        rows = find_rows(json.loads(http(NYFED_URL.format(start="%d-01-01" % y, end=end.isoformat()))))
        for r in rows:
            t = str(r.get("type", "")).upper()
            if t in daily and r.get("effectiveDate"):
                daily[t][str(r["effectiveDate"])[:10]] = num(r.get("percentRate"))
        time.sleep(0.5)
    return {c: monthly_mean(v) for c, v in daily.items()}


# ---------- Treasury par yields ----------
def fetch_treasury(cols, first, last, log):
    daily = {c: {} for c in cols}
    for y in range(first, last + 1):
        text = http(TSY_URL.format(year=y))
        rd = csv.DictReader(io.StringIO(text))
        heads = {h.strip().strip('"').lower(): h for h in (rd.fieldnames or [])}
        if "date" not in heads:
            log("  Treasury %d: no Date column, skipped" % y)
            continue
        for row in rd:
            dstr = (row.get(heads["date"]) or "").strip()
            if dstr.count("/") != 2:
                continue
            mm, dd, yy = dstr.split("/")
            day = "%s-%s-%s" % (yy, mm.zfill(2), dd.zfill(2))
            for c in cols:
                h = heads.get(c.lower())
                if h is not None:
                    daily[c][day] = num(row.get(h))
        time.sleep(0.5)
    return {c: monthly_mean(v) for c, v in daily.items()}


FETCHERS = {"bls": fetch_bls, "nyfed": fetch_nyfed, "treasury": fetch_treasury}


def period_key(p):
    # YYYY-MM sorts as text; YYYYQn sorts as text too
    return p


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--full", action="store_true", help="fetch from %d instead of only the last two years" % START_YEAR)
    ap.add_argument("--check", action="store_true", help="fail if any series comes back empty or a source fails")
    a = ap.parse_args(argv)
    log = lambda m: print(m, flush=True)
    cat = json.load(open(CATALOG, encoding="utf-8"))["series"]
    old = {}
    if os.path.exists(a.out) and not a.full:
        try:
            old = {s["id"]: s for s in json.load(open(a.out, encoding="utf-8")).get("series", [])}
        except (ValueError, KeyError):
            old = {}
    this_year = dt.date.today().year
    failed_sources, empty = [], []
    fetched = {}
    for src, fn in FETCHERS.items():
        items = [s for s in cat if s["source"] == src]
        if not items:
            continue
        # a series not yet in the file is fetched from START_YEAR; otherwise the last two years are refreshed
        first = START_YEAR if a.full or any(s["id"] not in old for s in items) else this_year - 1
        log("%s: %d series, %d-%d" % (src, len(items), first, this_year))
        try:
            got = fn([s["code"] for s in items], first, this_year, log)
            for s in items:
                fetched[s["id"]] = got.get(s["code"], {})
        except Exception as e:  # keep yesterday's data for this source rather than wiping it
            log("  FAILED: %s" % e)
            failed_sources.append(src)
    series = []
    for s in cat:
        obs = {p: v for p, v in (old.get(s["id"], {}).get("obs") or [])}
        new = fetched.get(s["id"])
        if new:
            obs.update(new)
        clean = sorted(((p, v) for p, v in obs.items() if v is not None), key=lambda x: period_key(x[0]))
        if not clean:
            empty.append(s["id"] + " (" + s["code"] + ")")
        src = SOURCES[s["source"]]
        series.append({"id": s["id"], "title": s["title"], "unit": s["unit"], "group": s.get("group", ""),
                       "frequency": "quarterly" if clean and "Q" in clean[0][0] else "monthly",
                       "source": src["name"], "source_code": s["code"], "source_site": src["site"],
                       "citation": src["citation"].format(code=s["code"]),
                       "first": clean[0][0] if clean else None, "last": clean[-1][0] if clean else None,
                       "obs": [[p, v] for p, v in clean]})
        log("  %-22s %-24s %5d obs  %s to %s" % (s["id"], s["code"], len(clean), clean[0][0] if clean else "-", clean[-1][0] if clean else "-"))
    doc = {"generated": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
           "about": "Copied from the publishing agencies (BLS, Federal Reserve Bank of New York, US Treasury), not from FRED. Daily rates and yields are monthly averages.",
           "failed_sources": failed_sources, "series": series}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    tmp = a.out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(doc, f, separators=(",", ":"), ensure_ascii=False)
    os.replace(tmp, a.out)
    log("wrote %s (%d series, %d bytes)" % (a.out, len(series), os.path.getsize(a.out)))
    if failed_sources:
        log("WARNING: kept earlier data for: " + ", ".join(failed_sources))
    if empty:
        log("WARNING: no observations for: " + ", ".join(empty))
    if a.check and (failed_sources or empty):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
