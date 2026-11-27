# Why every number ends at VIER

**Category: known result, independently confirmed.** Write a number as a German word, count the letters, repeat: you always end at 4, because "vier" has four letters. The phenomenon is well known (e.g. the column "Die magnetische Vier" in bild der wissenschaft). This folder contains a complete recomputation and a few exact figures that were not found elsewhere.

In one sentence: every number below 10^24 reaches 4 after at most 5 steps, and 613 is the smallest number that needs all five.

Web page (English and German): <https://zyric.de/research/number-word-chain>, with a calculator that shows the chain for any number.

## Rules

Number words are written as one word ("einundzwanzig", "einhunderteins"); letters are counted, ä/ö/ü/ß count as one letter each, spaces do not count ("eine Million" = 11). Two spelling conventions are computed: "einhundert / eintausend" and "hundert / tausend".

## Results

| | einhundert / eintausend | hundert / tausend |
|---|---|---|
| fixed points | [4] | [4] |
| other cycles | none | none |
| numbers 0 to 1,000,000 that end at 4 | all | all |
| most steps up to 1,000,000 | 5 | 5 |
| smallest number per step count | 1 step: 0, 2 steps: 6, 3 steps: 7, 4 steps: 20, 5 steps: 613 | 1 step: 0, 2 steps: 6, 3 steps: 7, 4 steps: 20, 5 steps: 121 |
| longest word up to 1,000,000 | 727,727 (65 letters) | 727,727 (65 letters) |
| bound for all numbers below 10^24 | 320 letters, hence at most 5 steps | 320 letters, hence at most 6 steps |

"elf" is the only number word with three letters; only 0 to 4 have a word at least as long as their value.

## What was known

* bild der wissenschaft, "Die magnetische Vier": https://wissenschaft.de/artikel/die-magnetische-vier

## Verify

```
python3 verify.py      # a few seconds, pure Python 3, no packages
```

Own number-word builder, written separately from `search/vier.py`; follows every number from 0 to 1,000,000 to its end, recounts all statistics and recomputes the bound.

## Limits

* Not new: the core statement was known.
* Details depend on the spelling convention; the end point 4 does not.
* Nothing is claimed above 10^24, where German number names are not uniformly regulated.
* German only.

## Licence

MIT (see `LICENSE`).
