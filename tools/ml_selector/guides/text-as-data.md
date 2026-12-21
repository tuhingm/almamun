title: Text as Data Workflow (Latent Dirichlet Allocation and Dictionary Sentiment)
short: Text as data
when: Your data are documents (speeches, central-bank statements, reports, news) and you want to measure their themes and tone, track them over time and relate them to other variables
data: The 60 inaugural addresses of US presidents from Washington in 1789 to Trump in 2025, with the president's party (corpus data_corpus_inaugural of the R package quanteda; the speeches are in the public domain), and the opinion lexicon of Hu and Liu (2004) as distributed in the R package tidytext
tools: Python · OES engine · numpy · scipy
oes: textdata
lead: Use this workflow to turn a set of documents into numbers a paper can use. It cleans the texts into a document-term matrix, checks word frequencies, lexicon coverage and document lengths, chooses the number of topics of a latent Dirichlet allocation model by held-out perplexity, estimates topics and their shares by variational Bayes, measures tone with a dictionary, checks topic coherence, stability across random starts and the words that drive the tone, varies the number of topics and the tone measure, and tests trends in tone and topic shares.
---

Latent Dirichlet allocation treats each document as a mixture of \(K\) topics, \(\theta_d \sim \text{Dirichlet}(\alpha)\), and each topic as a distribution over words, \(\beta_k \sim \text{Dirichlet}(\eta)\); every word is drawn by first drawing a topic from \(\theta_d\) and then a word from that topic (Blei, Ng and Jordan 2003). Variational Bayes approximates the posterior of \(\theta\) and \(\beta\) by iterating closed-form updates. Held-out perplexity, \(\exp(-\sum \log p(w)/N)\) on words left out of each document, guides the choice of \(K\). A dictionary measure is simpler: tone \(= (P - N)/(P + N)\) counts positive and negative words of a fixed lexicon. Topics discover themes; a dictionary measures a concept fixed in advance (Grimmer and Stewart 2013; Gentzkow, Kelly and Taddy 2019).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Documents, cleaning rules, vocabulary</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; 60 speeches, 3,632 words kept</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Zipf slope; lexicon coverage; document length over time</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; normal word frequencies, no length trend</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Number of topics by held-out perplexity; priors; tone measure</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; three topics</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Topics and top words; shares and tone by period</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Coherence; stability across starts; words driving the tone</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Two and four topics; tone without frequent words; per 1,000 words</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Trends in tone and topic shares; tone by party</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `year` | Year of the inauguration |
| `president` | Surname of the president |
| `party` | Party of the president (none, Federalist, Democratic-Republican, Whig, Democratic, Republican) |
| `text` | Full text of the address |

Download the example data, [inaugural_speeches.csv](examples/inaugural_speeches.csv), and the replication script, [textdata_replication.py](examples/textdata_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("inaugural_speeches.csv").read()
spec = dict(text="text", time="year", group="party", label="president", k_min=3, k_max=8, min_docs=3)
r = oes.run("textdata", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The 60 addresses contain 141,048 words. After removing 171 stop words, short words, words used in fewer than three addresses and words used in more than 90% of them, 3,632 distinct words and 51,659 tokens remain. With fewer than 100 documents the workflow warns that topics will be broad.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Word frequencies follow Zipf's law (slope -0.87). 19% of the kept tokens are in the opinion lexicon, enough for a stable tone measure. Address length has no trend over time (Spearman p = 0.93), so tone per opinion word and tone per document tell the same story; the shortest address has 135 words and the longest 8,469.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Held-out perplexity is lowest with three topics (1891) and rises with more (2197 at seven): with 60 documents, extra topics fit noise. The priors are symmetric Dirichlet with alpha = eta = 1/K.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Topic 1 (government, states, constitution, union, power) holds 42.0% of the text and peaks in Harrison's 1841 address; topic 2 (america, new, freedom, today, americans) holds 39.7% and peaks in 2025; topic 3 (peace, nations, justice, national, life) holds 18.3% and peaks in Hoover's 1929 address. The constitutional language of the first two periods (71.8% and 83.2%) gives way to the language of the modern presidency, which takes 99.9% of the text after 1969. Average tone is similar in all four periods, between 0.303 and 0.379.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The topics are stable: across four new random starts the matched topics have an average cosine similarity of 0.91. Topic 3 is the most coherent (-7.20) and topic 2 the least (-14.59), consistent with a broad modern vocabulary. The words that drive positive tone are great, peace, freedom and free; the negative ones are fear, danger and limits, with a few formal words such as object and solemn that are not negative in an inaugural address.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Every baseline topic has a close match when the model has two or four topics (average best cosine 0.94 and 0.91). Tone without the five most frequent positive and negative words has a rank correlation of 0.97 with the baseline, and tone per 1,000 words 0.92, so the measure does not hinge on a few words or on the scaling.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Topic shares over time", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Tone has no trend over two centuries (change -0.011 per century, t = -0.41). The share of topic 2 rises by 0.56 per century (t = 16.67) and that of topic 1 falls by 0.46 (t = -6.67). Republican addresses are slightly more positive on average than Democratic ones (0.362 against 0.307).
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

A three-topic model of the 60 US inaugural addresses separates the constitutional vocabulary of the nineteenth century (government, states, constitution, union) from the vocabulary of the modern presidency (america, freedom, today), whose share rises by 56 percentage points per century and takes almost all of the text after 1969. The tone of the addresses, measured with the Hu-Liu lexicon, is positive (0.35 on a scale from -1 to 1) and shows no trend over time.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The topic model starts from random topic-word weights drawn with seed 2003; Stage 5 refits from four other seeds, and the matched topics have an average cosine similarity of 0.91. The 20% of words held out for perplexity are drawn with the same seed.
</div>

## Common mistakes

- Naming topics from their top words without reading the documents where they are largest.
- Choosing the number of topics because the topics look interpretable, without a held-out criterion.
- Using a general sentiment lexicon without checking which words drive the score in this corpus.
- Comparing tone across documents of very different length with raw counts.
- Building an argument on topics that change with the random start.
- Ignoring negation and context: a bag of words cannot read 'not good'.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why this number of topics? | Stages 3 and 6. |
| Are the topics stable? | Stage 5. |
| Does the lexicon fit the corpus? | Stages 5 and 6. |
| Is tone driven by document length? | Stages 2 and 6. |
| Are the trends significant? | Stage 7. |

**References.** Blei, D. M., Ng, A. Y. and Jordan, M. I. (2003), "Latent Dirichlet Allocation," *Journal of Machine Learning Research* 3, 993-1022. Hoffman, M., Blei, D. M. and Bach, F. (2010), "Online Learning for Latent Dirichlet Allocation," *Advances in Neural Information Processing Systems* 23. Hu, M. and Liu, B. (2004), "Mining and Summarizing Customer Reviews," *Proceedings of the ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, 168-177. Mimno, D., Wallach, H. M., Talley, E., Leenders, M. and McCallum, A. (2011), "Optimizing Semantic Coherence in Topic Models," *Proceedings of the Conference on Empirical Methods in Natural Language Processing*, 262-272. Grimmer, J. and Stewart, B. M. (2013), "Text as Data: The Promise and Pitfalls of Automatic Content Analysis Methods for Political Texts," *Political Analysis* 21(3), 267-297. Gentzkow, M., Kelly, B. and Taddy, M. (2019), "Text as Data," *Journal of Economic Literature* 57(3), 535-574. Roberts, M. E., Stewart, B. M. and Tingley, D. (2016), "Navigating the Local Modes of Big Data: The Case of Topic Models," in Alvarez, R. M. (ed.), *Computational Social Science*, Cambridge University Press. Benoit, K. et al., quanteda: Quantitative Analysis of Textual Data, R package (corpus data_corpus_inaugural, source of the speeches); Silge, J. and Robinson, D., tidytext, R package (Bing lexicon).
