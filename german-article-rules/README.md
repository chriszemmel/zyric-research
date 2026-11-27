# Der, die or das: the provably best ending rules

**Category: new question, first results.** Textbooks list endings that reveal a German noun's article (-ung → die, -chen → das …). Nobody seems to have asked which list of a given length is the best possible one. Here that is solved exactly for every length from 0 to 300 rules on 86,710 nouns.

In one sentence: ten ending rules get the article right for 71.9 % of 86,710 German nouns, a hundred for 84.8 %, and no list of the same length does better.

Web page (English and German): <https://zyric.de/research/german-article-rules>, with an article guesser that explains which rule fired.

## The rules of the game

* A rule is "nouns ending in X take article Y", X being the last 1 to 6 letters (lower-cased).
* If several rules match, the longest ending wins. If none matches, a default article is used (it comes out as "die").
* An ending may only be used if at least 10 nouns have it.
* A list with k rules is scored by the number of nouns whose article it gets right. Nouns listed with more than one gender in the source (1,482 of them) are kept; a guess counts as right if it matches any of their articles.

## Results

| rules | optimal list | greedy list | |
|---|---|---|---|
| 0 | 43.3 % | – | default only: always guess die |
| 1 | 52.6 % | 51.9 % |  |
| 2 | 58.8 % | 54.2 % |  |
| 3 | 63.7 % | 56.2 % |  |
| 5 | 67.6 % | 59.9 % |  |
| 10 | 71.9 % | 65.3 % |  |
| 20 | 75.5 % | 70.0 % |  |
| 30 | 77.6 % | 73.1 % |  |
| 50 | 80.6 % | 77.0 % |  |
| 100 | 84.8 % | 82.3 % |  |
| 200 | 88.5 % | – |  |
| 300 | 90.6 % | – |  |

The best ten rules: -e → die, -m → das, -ft → die, -ik → die, -in → die, -ät → die, -eit → die, -hen → das, -ion → die, -ung → die; everything else → der.

* **Textbook comparison.** A list of 32 endings found in most textbook lists (compiled for this experiment, applied with the same logic) reaches 73.1 %. The optimal list is at 71.9 % with 10 rules and at 74.0 % with 15.
* **Frequent nouns** (11,953 nouns with a Zipf frequency of at least 3): 73.4 % with 10 rules, 84.9 % with 100.
* **Do the rules generalise?** Fitted on a random half of the nouns and tested on the other half (five repetitions): 10 rules 72.0 % → 71.9 %, 100 rules 85.0 % → 84.6 %, 300 rules 90.8 % → 90.0 %.
* **Reliability of the classic endings** (share and common exceptions) is in `results.json` under `classic_endings`.

`results.json` contains the optimal list for every k in the table (and more), for both noun sets.

## What was known

* Lists of gender-indicating endings are standard teaching material; e.g. SRF, "Der, die, das: alles Zufall? Nein!": https://www.srf.ch/radio-srf-1/mundart/grammatisches-geschlecht-der-die-das-alles-zufall-nein
* Köpcke and Zubin (1983) on phonological and semantic gender regularities, cited after G. Brådvik, "Eine algorithmische Feststellung der Genuszuweisung im Deutschen", Lunder Arbeitspapiere zur Germanistik 27 (2026): https://journals.lub.lu.se/lag/article/download/28845/24853/78808
* Not found: a rule list with a proof that no list of equal length scores higher.

## Method

`search/fit.py`: all endings form a tree (each ending's parent is the ending one letter shorter). With "longest ending wins", choosing k rules is a knapsack on that tree. A dynamic programme computes, for every node, every number of rules below it and every article inherited from above, the best achievable number of hits; children are merged by max-plus convolution. Exact, about a minute. `search/prepare.py` builds `nouns.tsv` from the german-nouns CSV; `search/extras.py` adds the greedy baseline and the textbook comparison.

## Verify

```
python3 verify.py      # a few seconds, pure Python 3, no packages, needs nouns.tsv next to it
```

Shares no code with `fit.py`. (A) applies every published list and recounts the hits; (B) recomputes the optimum for every k with its own implementation; (C) brute force over all subsets of endings and all article assignments on a small sample; (D) recounts the textbook endings and the greedy figures.

## Limits

* Spelling only. Meaning-based rules (days, months, alcoholic drinks → der) and compound analysis are not used. A compound is treated like any other word.
* The noun list comes from Wiktionary: many rare words and compounds, each counted once. For learners the "frequent" set is closer to reality.
* Optimal for this rule format. Other formats (prefixes, syllable counts) might do better.
* Proper names and nouns with varying gender were excluded.
* Genitive and plural forms (n-declension) are not covered.

## Licence

Code: MIT (see `LICENSE`). Noun list and derived rule lists: CC BY-SA 4.0 (see `DATA_LICENSE.md`).
