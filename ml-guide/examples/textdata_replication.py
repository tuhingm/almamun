"""Replication script: Text as data workflow (latent Dirichlet allocation, held-out perplexity, dictionary sentiment).
Open Econometric Systems engine 1.22.0. Put inaugural_speeches.csv next to this file and run: python textdata_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/ml-guide/text-as-data.html
"""
import json, oes_engine as oes
data = open("inaugural_speeches.csv").read()
spec = {"text": "text", "time": "year", "group": "party", "label": "president", "k_min": 3, "k_max": 8, "min_docs": 3}
r = oes.run("textdata", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("textdata_results.json", "w"), indent=1)
