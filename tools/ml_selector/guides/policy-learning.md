title: Policy Learning Workflow (Doubly Robust Scores and Shallow Treatment Rules)
short: Policy learning
when: A programme works on average and you must decide whom to offer it to, using a few characteristics known before assignment, and you need to know whether a targeted rule really beats treating everyone
data: 445 men in the National Supported Work demonstration (the Dehejia-Wahba subsample of LaLonde 1986): random assignment to job training, earnings in 1978 and pre-programme earnings, age, education and demographics (data nsw_mixtape of the R package causaldata)
tools: Python · OES engine · numpy · statsmodels
oes: policy
lead: Use this workflow to turn estimated treatment effects into a treatment rule. It builds cross-fitted doubly robust scores for each person, checks balance and whether effects vary with the policy variables at all, searches decision trees of depth one and two for the rule with the largest average score, and judges every rule by its cross-validated value, because the in-sample value of a learned rule is optimistic. It tests the learned rule against treating everyone, checks its stability across folds, scores, outcome caps and costs, and describes the rule's groups.
---

For a treatment rule \(\pi(x) \in \{0, 1\}\), the gain over treating no one is \(V(\pi) = E[\pi(X)\,(Y(1) - Y(0))]\). With the doubly robust score \(\Gamma_i = \hat\mu_1(X_i) - \hat\mu_0(X_i) + \frac{T_i(Y_i - \hat\mu_1(X_i))}{\hat e(X_i)} - \frac{(1-T_i)(Y_i - \hat\mu_0(X_i))}{1 - \hat e(X_i)}\), estimated with cross-fitting, \(\hat V(\pi) = \frac{1}{n}\sum_i \pi(X_i)\Gamma_i\), and the policy learner maximises it over a class of rules such as shallow trees (Athey and Wager 2021). Kitagawa and Tetenov (2018) show that the regret of such empirical welfare maximisation shrinks at the rate \(1/\sqrt{n}\) for classes of limited complexity, which is why the class is kept small. A cost per treated person is subtracted from the scores.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Outcome, treatment, covariates, policy variables; known propensity; cost</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; randomised, 445 people</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Balance Wald test; propensity range; heterogeneity of the scores</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; slight imbalance, no significant heterogeneity</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Depth of the tree by cross-validated value; does it beat treating everyone?</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; depth 1, but treating everyone is better</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Value of every rule, in sample and cross-validated</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Paired test against treat-all; stability of the root split; extreme scores</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">New folds, estimated propensity, IPW scores, capped outcome, higher cost</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">The learned rule&#x27;s groups and their average effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `treat` | Assigned to the job-training programme |
| `re78` | Earnings in 1978 (dollars) |
| `re74`, `re75` | Earnings in 1974 and 1975 (dollars) |
| `age`, `educ` | Age and years of schooling |
| `black`, `hisp`, `marr`, `nodegree` | African American, Hispanic, married, no high-school degree |

Download the example data, [nsw_experiment.csv](examples/nsw_experiment.csv), and the replication script, [policy_replication.py](examples/policy_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("nsw_experiment.csv").read()
spec = dict(y="re78", treatment="treat", x=["age", "educ", "black", "hisp", "marr", "nodegree", "re74", "re75"],
            policy_x=["age", "educ", "re74", "re75"], propensity=0.415730, cost=0, folds=5)
r = oes.run("policy", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

A rule may use age, education and earnings in 1974 and 1975, all known before assignment. The propensity score is the share of treated men, 185 of 445 (0.416), because assignment was random. With fewer than 500 people the workflow warns that learned rules are noisy.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The covariates predict assignment slightly (Wald p = 0.021), a known feature of this subsample; Stage 6 re-estimates the scores with an estimated propensity score. The scores do not vary significantly with the four policy variables (Wald p = 0.564), so a targeted rule is unlikely to beat treating everyone.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The depth-one tree has the higher cross-validated gain (1109.1 against 636.0 for depth two), but treating everyone gains more, 1523.5 dollars per person. The tree therefore chooses to treat everyone and keeps the learned tree only as a description of where effects look larger.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

In sample the depth-two tree seems to gain 2202.93 dollars per person, but cross-validated it gains only 635.95: the in-sample value of a learned rule is badly optimistic. Treating everyone gains 1523.45 (s.e. 688.21), which is the covariate-adjusted estimate of the average effect. No targeted rule, tree or linear, beats it out of sample.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Against treating everyone, the cross-validated depth-one rule loses 414 dollars per person on average (paired t = -1.35, p = 0.18). Four of the five folds split first on earnings in 1974, so the rule is stable in form even if it does not pay. Scores are noisy: 43.4% of them are negative although the average effect is positive.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Across five new fold assignments the learned rule's gain over treating everyone averages -152.0 dollars, between -396.8 and 147.3: never reliably positive. With an estimated propensity score, with IPW scores, with earnings capped at the 99th percentile, and with a cost of 762 dollars per trainee, treating everyone still does at least as well as the learned rule.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Cross-validated gain over treating no one", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The full-sample tree treats the 80.0% of men who earned at most 2195.69 dollars in 1974, whose average effect is 2340.6 (s.e. 742.2), and not the 20.0% who earned more, whose estimated effect is -1745.2 with a standard error of 1705.0. The split is suggestive, but Stage 5 shows that it does not survive out of sample.
</div>

## Paper kit

```python
oes.show(r, "Stage 8, paper kit: Exhibits")
for part, text in oes.tables(r, "Stage 8, paper kit: Text")[0]["rows"]:
    print(part + ":", text, "\n")
oes.show(r, "Stage 8, paper kit: Questions")
```

<div class="write" markdown="1">
**How to write it: results**

In the National Supported Work experiment, training raised 1978 earnings by 1523 dollars on average (s.e. 688). A depth-one tree that offers training only to men who earned less than about 2,200 dollars in 1974 looks better in sample, but out of sample it gains 1109 dollars against 1523 for treating everyone (paired t = -1.35). The data give no reason to target the programme on age, education or past earnings.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

Fold assignments use seed 2021, and Stage 6 repeats the analysis with five other seeds. The propensity score is set to the experimental share 0.415730.
</div>

## Common mistakes

- Reporting the in-sample value of a rule that was chosen on the same data.
- Targeting without first testing whether effects vary with the policy variables.
- Using variables in the rule that are not known when treatment is assigned.
- Ignoring the cost of treatment, which changes who should be treated.
- Treating noisy unit-level scores as individual effects.
- Choosing a deep tree that no administrator could apply.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the gain real or overfitting? | Stages 4 and 5. |
| Do effects vary at all? | Stage 2. |
| Is the rule stable? | Stages 5 and 6. |
| What if treatment is costly? | Stage 6. |
| Who would be treated? | Stage 7. |

**References.** Athey, S. and Wager, S. (2021), "Policy Learning With Observational Data," *Econometrica* 89(1), 133-161. Kitagawa, T. and Tetenov, A. (2018), "Who Should Be Treated? Empirical Welfare Maximization Methods for Treatment Choice," *Econometrica* 86(2), 591-616. Zhou, Z., Athey, S. and Wager, S. (2023), "Offline Multi-Action Policy Learning: Generalization and Optimization," *Operations Research* 71(1), 148-183. Robins, J. M., Rotnitzky, A. and Zhao, L. P. (1994), "Estimation of Regression Coefficients When Some Regressors Are Not Always Observed," *Journal of the American Statistical Association* 89(427), 846-866. Chernozhukov, V., Chetverikov, D., Demirer, M., Duflo, E., Hansen, C., Newey, W. and Robins, J. (2018), "Double/Debiased Machine Learning for Treatment and Structural Parameters," *Econometrics Journal* 21(1), C1-C68. Dehejia, R. H. and Wahba, S. (1999), "Causal Effects in Nonexperimental Studies: Reevaluating the Evaluation of Training Programs," *Journal of the American Statistical Association* 94(448), 1053-1062. LaLonde, R. J. (1986), "Evaluating the Econometric Evaluations of Training Programs with Experimental Data," *American Economic Review* 76(4), 604-620. Huntington-Klein, N. and Barrett, M., causaldata: Example Data Sets for Causal Inference Textbooks, R package (data set nsw_mixtape, source of the data).
