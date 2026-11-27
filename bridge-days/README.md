# Bridge days: provably optimal vacation plans for every German state

**Category: new record, proven.** Many German sites publish bridge-day tips for 2027; the figures usually quoted are 54 days off from 28 vacation days and "up to 60" from 30 in the best state. None of the articles found shows a complete plan or says what exactly is being maximised. Here the goal is written down, solved exactly for every state and every budget from 1 to 35 days, and re-proven by a second program. The optimal plans exceed the published figures in every state, even under a stricter counting rule and even if no regional holiday applies (see "Comparison with the published figures").

In one sentence: with 28 vacation days in 2027 you can get 57 to 60 days off in breaks of at least nine days, depending on the state; the figure usually quoted is 54.

Web page (English and German): <https://zyric.de/research/bridge-days>, with a planner for 2027 to 2035 that runs in the browser.

## Definition

A plan is a set of at most N vacation days placed on working days (Mon-Fri, no public holiday)
of one calendar year. A BLOCK is a maximal run of consecutive days off (weekend, public holiday
or vacation). The score of a plan is the total number of days in blocks that contain at least
one vacation day and are at least M days long.

Two goals are solved: M = 4 ("every long weekend counts") and M = 9 ("only real holidays count": a full week plus both weekends). Days before 1 January and after 31 December are included for 14 days on each side, so breaks across the turn of the year are counted in full, but only vacation days of the year in question are spent. 24 and 31 December count as normal working days (the web tool has a switch for employers who give them off).

## Results

### 2027, breaks of at least 9 days

| vacation days | fewest days off (state-dependent) | most days off | states with the most |
|---|---|---|---|
| 10 | 22 | 22 | 16 states |
| 15 | 32 | 33 | Baden-Württemberg, Bayern, Sachsen-Anhalt |
| 20 | 41 | 47 | Baden-Württemberg, Bayern |
| 25 | 50 | 56 | Baden-Württemberg, Bayern |
| 28 | 57 | 60 | Baden-Württemberg, Bayern |
| 30 | 59 | 65 | Baden-Württemberg, Bayern |
| 35 | 68 | 74 | Baden-Württemberg, Bayern |

### 2027, breaks of at least 4 days

| vacation days | fewest days off (state-dependent) | most days off | states with the most |
|---|---|---|---|
| 10 | 29 | 34 | Baden-Württemberg, Bayern |
| 15 | 38 | 43 | Baden-Württemberg, Bayern |
| 20 | 49 | 54 | Baden-Württemberg, Bayern |
| 25 | 58 | 63 | Baden-Württemberg, Bayern |
| 28 | 65 | 70 | Baden-Württemberg, Bayern |
| 30 | 69 | 74 | Baden-Württemberg, Bayern |
| 35 | 78 | 83 | Baden-Württemberg, Bayern |

### 2028, breaks of at least 9 days

| vacation days | fewest days off (state-dependent) | most days off | states with the most |
|---|---|---|---|
| 10 | 23 | 23 | 16 states |
| 15 | 38 | 38 | 16 states |
| 20 | 48 | 48 | 16 states |
| 25 | 59 | 59 | 16 states |
| 28 | 65 | 66 | 15 states |
| 30 | 68 | 69 | 9 states |
| 35 | 77 | 83 | Bayern |

`results.json` holds, for 2027 and 2028, all 16 states, both goals and every budget from 1 to 35: the score and the exact blocks; under `nationwide_holidays_only` the same for a calendar with only the nine nationwide holidays (`from`, `to`, `days_off`, `vacation_days`, `take` = the dates to request).

Longest single break 2027 (nationwide holidays only): 5 vacation days → 11 days off (2027-01-01 to 2027-01-11), 10 vacation days → 18 days off (2027-01-01 to 2027-01-18), 13 vacation days → 23 days off (2027-03-13 to 2027-04-04), 17 vacation days → 30 days off (2027-05-01 to 2027-05-30), 20 vacation days → 33 days off (2027-04-28 to 2027-05-30). The figures 13 → 23 and 17 → 30 match what the press reports; the difference lies in combining several breaks.

## What was known

* Sonntagsblatt, "Brückentage 2027 nutzen und 54 freie Tage sichern": 28 vacation days → 54 days off. https://www.sonntagsblatt.de/artikel/urlaub-brueckentage-2027-nutzen-und-54-freie-tage-sichern
* Deutsche Handwerks Zeitung (figures by Travelcircus): 30 vacation days → "up to 60" days off. https://www.deutsche-handwerks-zeitung.de/brueckentage-2027-urlaub-planen-204907/
* ADAC overview of holidays and bridge days 2027. https://www.adac.de/news/reise-feiertage-brueckentage-2027/

## Comparison with the published figures

The articles give totals, not plans, so the comparison is made in their favour:

| 28 vacation days, 2027 | days off |
|---|---|
| published figure | 54 |
| this work, only the nine nationwide holidays, only breaks of 9+ days counted | 57 |
| this work, only the nine nationwide holidays, breaks of 4+ days counted | 65 |
| this work, per state, breaks of 9+ days | 57 to 60 |
| this work, per state, breaks of 4+ days | 65 to 70 |

Every state has the nine nationwide holidays, so no state can score below the nationwide-only rows (the verifier checks this). Counting only long breaks is stricter than the articles, whose examples include long weekends. For 30 vacation days the best states reach 65 (breaks of 9+ days) against the published "up to 60 in one state".

Remaining caveat: the comparison is with published numbers, not with a published plan. If an article applied a restriction it does not mention, the comparison would not be like for like.

## Method

`search/search.py`: every possible break is an interval of the calendar; its cost is the number of working days inside, its value its length. Choosing non-touching intervals within the budget is a knapsack over intervals, solved exactly by dynamic programming. Holidays come from the Python package `holidays` (plus Mariä Himmelfahrt for Bavaria, which the package lists only as optional).

## Verify

```
python3 verify.py      # about 10 seconds, pure Python 3, no packages
```

It shares no code with the search and checks: (A) the holiday dates, recomputed from the Easter formula and the state rules; (B) every one of the 2,450 published plans by walking through the calendar and recounting; (C) optimality with a different algorithm (day-by-day dynamic programme); (D) brute force over all plans with 1 and 2 vacation days; (E) the single-break figures quoted above; (F) the nationwide-holidays-only case, and that no state scores below it.

## Limits

* The goal is "as many days off in long breaks as possible". Someone who wants one very long trip, or must avoid school holidays, has a different goal.
* Regional holidays below state level are not modelled, with one exception: Mariä Himmelfahrt is counted for all of Bavaria although it applies only in mostly Catholic municipalities. Fronleichnam in parts of Saxony and Thuringia and the Augsburg peace festival are left out.
* Many plans tie; `results.json` gives one optimal plan per case, not all.
* Whether an employer approves the days is outside the model.

## Licence

MIT (see `LICENSE`).
