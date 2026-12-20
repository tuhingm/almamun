"""Replication script: Bayesian stochastic volatility with leverage workflow.
Open Econometric Systems engine 1.18.0. Put spy_realized.csv next to this file and run: python sv_leverage_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/finance-guide/stochastic-volatility.html
"""
import json, oes_engine as oes
data = open("spy_realized.csv").read()
spec = {"price": "close", "rv": "rv5", "time": "date", "draws": 3000, "burn": 1000, "seed": 2007, "phi_a": 5, "sigma_scale": 1}
r = oes.run("sv_leverage", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("sv_leverage_results.json", "w"), indent=1)
