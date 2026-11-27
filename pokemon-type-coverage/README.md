# Pokémon type coverage: the fewest attack types that hit everything super-effectively

**Category: known result, independently confirmed.** This is *not* a new result. A Reddit post of 30 November 2023 ("10 types to hit everything super-effectively") already gives the minimum of 10, the same nine solutions and a lower-bound argument. This folder adds a complete, re-runnable computation for three type-chart eras, all optimal sets, hand-checkable lower-bound witnesses and "best k types" tables.

In one sentence: in the current type chart, 7 attack types are needed to hit every single type super-effectively and 10 to hit every one of the 171 single and dual typings.

Web page (English and German): <https://zyric.de/research/pokemon-type-coverage>, with a tool that shows which typings a chosen set of attack types misses.

## Results

Minimum number of attack types so that every target is hit super-effectively (factor 2 or more) by at least one of them:

| type chart | single types | all single and dual typings | typings that exist among Pokémon |
|---|---|---|---|
| Generation 1 (15 types) | 7 (2 sets) | impossible: normal/ghost and ghost/psychic have no weakness | 6 (1 set) |
| Generations 2 to 5 (17 types) | 6 (4 sets) | impossible: ghost/dark has no weakness | impossible: ghost/dark has no weakness |
| Generation 6 onwards (18 types) | 7 (10 sets) | 10 (9 sets) | 10 (9 sets) |

* All 9 optimal sets for the 171 typings contain dark, fairy, fighting, fire, grass, ground.
* With the move Freeze-Dry (an ice move that is also super-effective on water) counted as an eleventh option: 6 for single types, 8 for all typings (unique set).
* "At least neutral" instead of super-effective: 3 types suffice for all 171 typings (97 sets).
* Best four attack types by number of typings hit super-effectively: ground, rock, ice, fairy with 150 of 171.

All optimal sets, the witnesses and the tables for k = 1 to 6 are in `results.json`.

## Why the minimum cannot be lower

For each minimum, `results.json` lists a "disjoint witness": a list of targets such that no attack type is super-effective against two of them. A witness of length m shows that m attack types are needed. Example for the 171 typings: normal (only fighting); electric (only ground); normal/ghost (only dark); ground/water (only grass); bug/steel (only fire); ghost/dark (only fairy); flying/ground (only ice, water); flying/water (only electric, rock); ghost/fairy (only ghost, steel); water/grass (only bug, flying, poison). Ten targets, no attack type appears twice, so ten are needed.

## What was known

* Reddit r/pokemon, 30 Nov 2023, "10 types to hit everything super-effectively": minimum 10, nine sets, lower-bound argument. Mirror: https://lr.vern.cc/r/pokemon/comments/187ns5n/10_types_to_hit_everything_supereffectively/
* PokéBase, "What is the least amount of types that cover all types super effectively?": answer with 8 attacks including Freeze-Dry. https://pokemondb.net/pokebase/234911/what-least-amount-types-that-cover-types-super-effectively
* PokéBase question 292486 on full type coverage: https://pokemondb.net/pokebase/292486

## Method

`search/search.py <folder with PokeAPI csv files>` builds the three type charts (current chart plus the `type_efficacy_past` corrections), lists the typings that occur among Pokémon including forms, and enumerates all subsets of attack types by increasing size (at most 2^18 = 262,144). `search/witness.py` finds the witnesses.

## Verify

```
python3 verify.py      # a few seconds, pure Python 3, no packages, reads only results.json
```

It re-enumerates every subset for every question, confirms each minimum and the complete list of optimal sets, checks every witness (pairwise disjoint, complete "hit by" lists) and recounts the best-k tables. The type charts it uses are stored in `results.json`.

## Limits

* Types only. Abilities (Levitate, Wonder Guard …), Terastallisation, held items, weather and special moves other than Freeze-Dry are ignored.
* "Hits super-effectively" says nothing about whether a good move of that type exists for a given Pokémon or whether four move slots suffice.
* The lists of existing typings depend on which forms are counted (here: every form in PokeAPI at the time of download).

## Data and trademarks

Type data: PokeAPI (https://github.com/PokeAPI/pokeapi), BSD-3-Clause. Pokémon and the type names are trademarks of Nintendo, Creatures Inc. and GAME FREAK inc. This is a fan project, not affiliated with or endorsed by them. No artwork, sprites or logos are included.

## Licence

Code: MIT (see `LICENSE`).
