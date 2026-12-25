#!/usr/bin/env python3
"""Galí and Monacelli (2005): are there inputs that round to the printed calibration and give every entry of Table 1?
Uses the browser solver of the site. python3 tools/replications/rounding_check.py"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "oes/dsge")); import solver
S = (R / "dsge-guide/models/replications/gali_monacelli_2005.mod").read_text()
T = dict(y=[.95, .68, .72, .86], pih=[0, .27, .27, .36], pi=[.38, .41, .27, .21], i=[.32, .41, .41, .21], s=[1.60, 1.53, 1.43, 1.17], de=[.95, .86, .53, 0])
def gaps(ra, sa, ry, sy, c):
    s = S.replace("rho_a = 0.66", f"rho_a = {ra}").replace("rho_ys = 0.86", f"rho_ys = {ry}").replace("stderr 0.71", f"stderr {sa}").replace("stderr 0.78", f"stderr {sy}").replace("eps_ys = 0.3", f"eps_ys = {c}")
    g = []
    for k in range(4):
        m = json.loads(solver.run_json(f"@#define RULE = {k}\n" + s))["moments"]; g += [abs((m["std"][m["variables"].index(v)] or 0) - T[v][k]) for v in T]
    return g
for name, p in (("printed inputs", (.66, .71, .86, .78, .3)), ("inputs inside the rounding", (.6641, .7133, .8641, .7824, .294))):
    g = gaps(*p); print(f"{name} {p}: {sum(x <= .005 for x in g)} of 24 entries equal to the table, largest gap {max(g):.4f}")
