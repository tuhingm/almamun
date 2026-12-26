#!/usr/bin/env python3
"""Write the pages behind "Share this model" in the DSGE Model Maker: oes/m/maker-<kind>.html, one for each kind of model.

A social network reads the title, text and picture of the page; a person goes on to the Model Maker, where the design opens.
The design travels in the address (?d=...) and not after a #, because some networks drop that part of a link. For the same reason the pages
carry no og:url and no canonical address: a network would then link to the page without the design.
"""
import html, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://tuhingm.github.io/almamun/"
KINDS = {"nk": "New Keynesian model", "medium": "New Keynesian model with capital", "rbc": "Real business cycle model", "tank": "Two-agent model",
         "credit": "Financial accelerator model", "energy": "Energy and climate model", "money": "Model with money", "small": "Small open economy model",
         "two": "Two-country model", "world": "Multi-country model", "union": "Currency union model"}
TEXT = "Open this model and run it in full online: equations, impulse responses, Bayesian estimation and a Word report. Free, nothing to install."

for k, name in KINDS.items():
    img, title = f"{BASE}assets/og/oes/models/{k}.jpg?v=4", f"{name} | DSGE Model Maker"
    assert (ROOT / f"assets/og/oes/models/{k}.jpg").exists()
    m = lambda p, v, a="property": f'<meta {a}="{p}" content="{html.escape(v)}">'
    (ROOT / f"oes/m/maker-{k}.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{m("description", TEXT, "name")}{m("robots", "noindex, follow", "name")}
{m("og:type", "website")}{m("og:site_name", "Tuhin Al Mamun, Ph.D.")}
{m("og:title", title)}{m("og:description", TEXT)}
{m("og:image", img)}{m("og:image:width", "1200")}{m("og:image:height", "630")}
{m("twitter:card", "summary_large_image", "name")}
{m("og:image:type", "image/jpeg")}{m("og:image:alt", "Preview card: " + title)}
{m("twitter:title", title, "name")}{m("twitter:description", TEXT, "name")}{m("twitter:image", img, "name")}{m("twitter:image:alt", "Preview card: " + title, "name")}
<script>var d = /[?&]d=([\\w-]+)/.exec(location.search); location.replace("../model-maker.html" + (d ? "#design=" + d[1] : ""));</script>
</head><body><p><a href="../model-maker.html">Open the DSGE Model Maker</a></p></body></html>
""")
print(len(KINDS), "pages written")
