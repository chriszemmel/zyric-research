# Optimal typing shortcuts for German and English

**Result in one sentence:** a table of 100 two- and three-letter shortcuts saves 10.0 % of keystrokes in German (9.1 % in English) under a word-frequency model, comes with an integer certificate that no other table built by the same rules has a higher net benefit, and saves 7.6 % (8.0 %) of *all* keystrokes on real running text.

Category: **new question with first results** (optimum proven for the stated model; no earlier published value to beat). Date: 2026-11-27.

Web page (English and German): <https://zyric.de/research/optimal-typing-shortcuts>, with a live expander and the tables to download.

## Model

* Words: the 10,000 most frequent alphabetic tokens of length ≥ 3 from `wordfreq` 3.1.1 ('large' lists). `F` = occurrences per 10^8 words (`freq_<lang>.tsv`).
* A code has 2–3 letters, starts with the first letter of its word, and is a subsequence of the word (letters in order). It must be shorter than the word.
* `gain(word, code) = F[word]·(len(word) − len(code)) − 10·F[code]`. The second term charges 10 keystrokes for every time the code occurs as a token of its own (an unwanted expansion). Only pairs with positive gain are allowed.
* Each word at most one code, each code at most one word, at most N shortcuts.
* Tie-break that never overrides gain: weight = gain·10^4 + s, with s = 2 if the code is a prefix of the word, 1 if it ends with the word's last letter, else 0.
* Variant `short` additionally allows one-letter codes (and two-letter words).

This is maximum-weight bipartite matching with a cardinality limit. `search/solve.py` solves it with successive shortest augmenting paths in integers; one run gives the optimum for every N ≤ 2000 and the dual solution.

## Results (variant `safe`, codes of 2–3 letters)

| shortcuts | DE optimal | DE greedy | DE real text | DE misfires / 10k words | EN optimal | EN greedy | EN real text | EN misfires / 10k words |
|---|---|---|---|---|---|---|---|---|
| 25 | **5.35 %** | 4.93 % | 4.23 % | 2.6 | **5.05 %** | 4.71 % | 4.53 % | 0.4 |
| 50 | **7.52 %** | 7.21 % | 5.73 % | 3.3 | **6.82 %** | 6.39 % | 6.13 % | 7.2 |
| 100 | **9.99 %** | 9.45 % | 7.55 % | 5.1 | **9.06 %** | 8.46 % | 8.03 % | 8.8 |
| 200 | **12.80 %** | 12.19 % | 9.74 % | 12.2 | **12.00 %** | 11.15 % | 10.60 % | 11.9 |
| 300 | **14.57 %** | 13.87 % | 11.33 % | 13.7 | **13.82 %** | 12.85 % | 12.18 % | 13.7 |
| 500 | **16.91 %** | 16.00 % | 13.60 % | 17.3 | **16.36 %** | 15.20 % | 14.78 % | 15.2 |
| 1000 | **20.33 %** | 19.32 % | 16.81 % | 19.1 | **20.25 %** | 19.08 % | 18.52 % | 16.8 |
| 2000 | **24.10 %** | 23.15 % | 20.94 % | 20.3 | **24.59 %** | 23.51 % | 22.77 % | 18.2 |

"Optimal"/"greedy": keystrokes saved as a share of letters and spaces under the frequency model. "Greedy" is the word-by-word method (most frequent word first, best free code), re-implemented under identical rules. "Real text": optimal table applied to the corpora below, as a share of **all** characters (digits, punctuation, spaces included; Shift not counted).

## Measured on real text

Simulation: a typist uses every shortcut of the table. Word boundaries are all non-letters (including apostrophes, hyphens and digits), the strictest reading. A **misfire** is a token of the text that equals a code and would be expanded unintentionally.

### German

| corpus | words | 100: saved | 100: greedy | 100: misfires / 10k | 100: net (misfire = 10 keys) | 500: saved | 500: greedy | 500: misfires / 10k | worst misfires at 100 (code → expansion, count) |
|---|---|---|---|---|---|---|---|---|---|
| News (10kGNAD, Austrian newspaper articles) | 3,702,055 | 7.44 % | 6.94 % | 5.6 | 7.37 % | 13.28 % | 12.15 % | 18.5 | `em` → einem (344); `it` → ist (298); `sr` → sehr (164); `en` → ein (89) |
| Parliament (Europarl sample) | 487,579 | 7.92 % | 7.49 % | 0.9 | 7.91 % | 15.45 % | 12.90 % | 4.6 | `en` → ein (12); `ad` → anderen (8); `gd` → gerade (6); `it` → ist (4) |
| Tweets (GermEval 2018) | 90,424 | 9.62 % | 8.51 % | 7.7 | 9.50 % | 16.07 % | 15.16 % | 39.6 | `dr` → der (18); `en` → ein (8); `nu` → nur (6); `dt` → damit (5) |
| Fiction (Kafka, Die Verwandlung, 1915) | 19,242 | 9.79 % | 8.98 % | 0.0 | 9.79 % | 15.68 % | 15.92 % | 0.0 | none |
| Legal (Universal Declaration of Human Rights) | 1,610 | 7.98 % | 7.41 % | 0.0 | 7.98 % | 16.74 % | 14.44 % | 0.0 | none |

### English

| corpus | words | 100: saved | 100: greedy | 100: misfires / 10k | 100: net (misfire = 10 keys) | 500: saved | 500: greedy | 500: misfires / 10k | worst misfires at 100 (code → expansion, count) |
|---|---|---|---|---|---|---|---|---|---|
| Mixed prose (Brown corpus, 500 texts) | 1,023,444 | 7.74 % | 7.28 % | 12.3 | 7.54 % | 13.99 % | 12.82 % | 17.2 | `af` → after (1005); `th` → there (176); `ad` → and (13); `lt` → little (8) |
| Parliament (Europarl sample) | 499,978 | 8.65 % | 7.74 % | 0.6 | 8.65 % | 17.46 % | 14.05 % | 3.8 | `th` → there (15); `ad` → and (7); `dg` → during (4); `sn` → someone (1) |
| Web and chat (NLTK webtext) | 306,843 | 7.10 % | 7.03 % | 14.7 | 6.84 % | 11.90 % | 12.38 % | 34.6 | `ha` → has (244); `th` → there (108); `hs` → his (16); `ad` → and (10) |
| Fiction (Austen, Emma, 1815) | 161,975 | 9.65 % | 9.96 % | 0.5 | 9.64 % | 16.52 % | 16.18 % | 1.8 | `th` → there (6); `ha` → has (2) |
| Legal (Universal Declaration of Human Rights) | 1,723 | 7.93 % | 6.39 % | 0.0 | 7.93 % | 17.46 % | 15.52 % | 0.0 | none |

Findings:

* Real saving is lower than the model figure because running text contains digits, punctuation and names.
* The optimal table beats the greedy table in 17 of 20 corpus comparisons (5 corpora × 2 languages × sizes 100 and 500), not in all. It is optimal for the average frequencies it was built from, not for every single text.
* Misfires are rare for the `safe` tables and frequent for the `short` tables (one-letter codes: 24 per 10,000 words in German, 62 in English, mostly the "t" of "don't" when the apostrophe is a boundary). The complete misfire lists per corpus and table size are in `evaluation.json`.
* Artefacts: `af` in the Brown corpus is a placeholder for omitted formulas; `th` comes from ordinals such as "10th".

## Verify

```
python3 verify.py     # about 15 seconds, pure Python 3, no packages
```

For each of the 32 published tables it re-derives the model from `freq_<lang>.tsv` with its own code and checks (1) validity of every pair, (2) the saved-keystroke numbers, (3) optimality: the published integers (u, v, λ ≥ 0) satisfy `u[word] + v[code] + λ ≥ weight` on every allowed pair (185,325 German, 145,178 English) and `Σu + Σv + N·λ` equals the table's weight, which by LP duality proves that no table with at most N shortcuts is better, (4) agreement with exhaustive search on a 7-word instance.

Real-text numbers: `sh search/fetch_corpora.sh && python3 search/evaluate.py corpora` (run inside `search/` with the result and frequency files copied next to it).

## Use

`exports/<lang>_<N>.csv`, `.espanso.yml`, `.ahk` for N = 25, 100, 500.

## Limits

* Keystrokes are not time; recall effort was not measured (no user study).
* Optimal for this model only (penalty 10, word list, code length).
* Some optimal codes are not intuitive (`ee` = eine).
* Inflected forms need their own shortcuts; capitalisation is left to the expander.
* Whether apostrophes and digits are word boundaries depends on the expander; the misfire counts assume they are.

## Licence

Code: MIT. Frequency data and derived tables: CC BY-SA 4.0 (see `DATA_LICENSE.md`).

## Sources

* dlip/abbrgen: https://github.com/dlip/abbrgen
* S. Cai et al., "Context-Aware Abbreviation Expansion Using Large Language Models", 2022: https://arxiv.org/abs/2205.03767
* R. Speer, wordfreq: https://github.com/rspeer/wordfreq
* Corpora: 10kGNAD (https://github.com/tblock/10kGNAD), GermEval 2018 (https://github.com/uds-lsv/GermEval-2018-Data), GITenberg, NLTK data (Europarl sample, Brown, webtext, Gutenberg, UDHR)
