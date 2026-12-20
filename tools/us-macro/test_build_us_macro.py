"""Offline tests for build_us_macro.py: every network call is replaced by recorded answers."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_us_macro as B

CAT = {"series": [
    {"id": "UNRATE", "source": "bls", "code": "LNS14000000", "title": "Unemployment rate", "unit": "Percent"},
    {"id": "PRODUCTIVITY_GROWTH", "source": "bls", "code": "PRS85006092", "title": "Productivity", "unit": "Percent"},
    {"id": "EFFR", "source": "nyfed", "code": "EFFR", "title": "EFFR", "unit": "Percent"},
    {"id": "TSY_10Y", "source": "treasury", "code": "10 Yr", "title": "10y", "unit": "Percent"},
]}


def fake_http(calls):
    def h(url, data=None, tries=4):
        calls.append((url, data))
        if "bls.gov" in url:
            return json.dumps({"status": "REQUEST_SUCCEEDED", "message": [], "Results": {"series": [
                {"seriesID": "LNS14000000", "data": [{"year": data["startyear"], "period": "M02", "value": "3.9"}, {"year": data["startyear"], "period": "M01", "value": "4.0"}, {"year": data["startyear"], "period": "M13", "value": "3.95"}]},
                {"seriesID": "PRS85006092", "data": [{"year": data["startyear"], "period": "Q01", "value": "1.5"}, {"year": data["startyear"], "period": "Q02", "value": "-"}]}]}})
        if "newyorkfed" in url:
            y = url.split("startDate=")[1][:4]
            return json.dumps({"refRates": [{"effectiveDate": y + "-01-02", "type": "EFFR", "percentRate": 5.33}, {"effectiveDate": y + "-01-03", "type": "EFFR", "percentRate": 5.31},
                                            {"effectiveDate": y + "-01-02", "type": "SOFR", "percentRate": 5.40}]})
        if "treasury.gov" in url:
            y = url.split("/all?")[0].rsplit("/", 1)[1]
            return 'Date,"1 Mo","10 Yr","30 Yr"\n02/03/%s,5.5,4.10,4.3\n02/02/%s,5.5,4.20,4.3\n01/31/%s,5.5,,4.3\n' % (y, y, y)
        raise AssertionError(url)
    return h


def run(args, cat=CAT):
    d = tempfile.mkdtemp(); cp = os.path.join(d, "cat.json"); json.dump(cat, open(cp, "w"))
    B.CATALOG, calls = cp, []
    B.http = fake_http(calls); B.time.sleep = lambda s: None
    out = os.path.join(d, "out.json")
    rc = B.main(args + ["--out", out])
    return rc, json.load(open(out)), calls, out


def test_full_build():
    rc, doc, calls, _ = run(["--full", "--check"])
    assert rc == 0
    s = {x["id"]: x for x in doc["series"]}
    assert s["UNRATE"]["obs"][:2] == [["1990-01", 4.0], ["1990-02", 3.9]]          # sorted, annual average M13 left out
    assert all(len(p) == 7 for p, v in s["UNRATE"]["obs"])
    assert s["PRODUCTIVITY_GROWTH"]["frequency"] == "quarterly" and ["1990Q2", None] not in s["PRODUCTIVITY_GROWTH"]["obs"]
    assert s["EFFR"]["obs"][0] == ["2016-01", 5.32]                                # monthly mean of 5.33 and 5.31, from 2016
    assert ["1990-02", 4.15] in s["TSY_10Y"]["obs"] and not any(p == "1990-01" for p, v in s["TSY_10Y"]["obs"])  # blank cell skipped
    bls = [c for c in calls if "bls.gov" in c[0]]
    assert all(int(c[1]["endyear"]) - int(c[1]["startyear"]) <= 9 for c in bls) and len(bls[0][1]["seriesid"]) == 2
    assert "FRED" not in json.dumps(doc["series"]) and doc["failed_sources"] == []


def test_incremental_keeps_history_and_refreshes_recent():
    rc, doc, calls, out = run(["--full"])
    B.CATALOG = B.CATALOG  # same catalog
    calls2 = []; B.http = fake_http(calls2)
    assert B.main(["--out", out]) == 0
    doc2 = json.load(open(out))
    u = {x["id"]: x for x in doc2["series"]}["UNRATE"]["obs"]
    assert u[0][0] == "1990-01"                                                    # old history kept
    assert all(int(c[1]["startyear"]) >= B.dt.date.today().year - 1 for c in calls2 if "bls.gov" in c[0])  # only recent years asked


def test_failed_source_keeps_old_data_and_check_fails():
    rc, doc, calls, out = run(["--full"])
    good = fake_http([])
    def bad(url, data=None, tries=4):
        if "treasury.gov" in url:
            raise RuntimeError("down")
        return good(url, data)
    B.http = bad
    assert B.main(["--out", out]) == 0                                             # nightly run keeps going
    doc2 = json.load(open(out))
    assert doc2["failed_sources"] == ["treasury"]
    assert {x["id"]: x for x in doc2["series"]}["TSY_10Y"]["obs"]                  # yesterday's yields kept
    assert B.main(["--out", out, "--check"]) == 1


def test_real_catalog_is_valid():
    cat = json.load(open(os.path.join(B.ROOT, "oes", "data", "us-macro-series.json")))["series"]
    ids = [s["id"] for s in cat]
    assert len(ids) == len(set(ids)) and all(s["source"] in B.SOURCES for s in cat)
    assert all(s["title"] and s["unit"] and s["code"] for s in cat)
