"""Replication script: Early-warning system for crises workflow (signals, logit, thresholds, AUROC, out of sample).
Open Econometric Systems engine 1.19.0. Put banking_crises_panel.csv next to this file and run: python ews_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/panel-data-guide/early-warning.html
"""
import json, oes_engine as oes
data = open("banking_crises_panel.csv").read()
spec = {"unit": "country", "time": "year", "crisis": "banking_crisis_start", "x": ["gdp_growth_3y", "inv_boom", "cons_share_chg", "net_exports", "price_level_dev", "xr_depr"], "horizon": 2, "exclude_after": 2, "theta": 0.5, "oos_from": 2000}
r = oes.run("ews", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("ews_results.json", "w"), indent=1)
