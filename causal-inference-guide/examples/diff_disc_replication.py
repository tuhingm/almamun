"""Replication script: Difference-in-discontinuities workflow (two jumps, density and covariate checks, placebo cutoffs).
Open Econometric Systems engine 1.20.0. Put rebp_austria.csv next to this file and run: python diff_disc_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/diff-in-disc.html
"""
import json, oes_engine as oes
data = open("rebp_austria.csv").read()
spec = {"y": "duration", "running": "age", "post": "after", "cutoff": 50, "x": ["female"]}
r = oes.run("diff_disc", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("diff_disc_results.json", "w"), indent=1)
