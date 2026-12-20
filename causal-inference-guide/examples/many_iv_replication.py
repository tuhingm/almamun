"""Replication script: Many-instrument IV workflow (LIML, Fuller, JIVE, split-sample, post-lasso, Bekker standard errors).
Open Econometric Systems engine 1.20.0. Put card_schooling.csv next to this file and run: python many_iv_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/many-instruments.html
"""
import json, oes_engine as oes
data = open("card_schooling.csv").read()
spec = {"y": "lwage", "endogenous": "educ", "instruments": ["nearc4", "nearc2"], "interact_with": ["region66", "momdad14"], "controls": ["exper", "expersq", "black", "smsa", "south", "smsa66"], "boot": 100}
r = oes.run("many_iv", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("many_iv_results.json", "w"), indent=1)
