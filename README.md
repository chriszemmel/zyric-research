# Zyric Research

Open questions, checkable results, clearly classified. Every entry comes with its data and the code to verify it.

Each entry is explained for a general audience at <https://zyric.de/research>.

## Entries

| Date | Entry | Classification | Folder |
|---|---|---|---|
| 2026-11-27 | **Germany Rail Tour**: all 16 German states by regional train (Deutschlandticket) in 23:17 scheduled, proven fastest for 5 December 2026 under the stated rules; the best earlier plans of the same timetable year take 23:53 | New record, on paper | [`germany-rail-tour/`](germany-rail-tour/) |
| 2026-11-27 | **Bridge Days 2027**: with 28 vacation days, 57 to 60 days off in breaks of nine days or more in every German state, solved exactly and proven; the figure usually quoted is 54 | New record, proven | [`bridge-days/`](bridge-days/) |
| 2026-11-27 | **Colors for All Eyes**: chart palettes that stay distinguishable with color vision deficiency, up to 27 % better than the best known candidates under exactly the same rules | New record, narrowly defined | [`colors-for-all-eyes/`](colors-for-all-eyes/) |
| 2026-11-27 | **The Provably Best 5 × 5 Tile Map of Germany**: a 5 × 5 tile map of the 16 states with neighbour error 13.5 and no flips, proven optimal under the measure defined there (5 × 5, zero flips); the geofacet template scores 19, and stays behind under other weightings too | New record, proven | [`germany-tile-map/`](germany-tile-map/) |
| 2026-11-27 | **Der, Die, Das: The Best Ending Rules**: ten ending rules get the article right for 71.9 % of 86,710 German nouns, a hundred for 84.8 %, and no list of the same length does better | New question, first results | [`german-article-rules/`](german-article-rules/) |
| 2026-11-27 | **The Best Typing Shortcuts**: 100 two- and three-letter shortcuts save 10.0 % of keystrokes in German and 9.1 % in English under a word-frequency model, with a certificate of optimality | New question, first results | [`optimal-typing-shortcuts/`](optimal-typing-shortcuts/) |
| 2026-11-27 | **The Smallest Resistor Kit**: 9 of the 24 E24 values per decade make every other value with two resistors; 8 provably cannot | New question, first results | [`minimal-resistor-kit/`](minimal-resistor-kit/) |
| 2026-11-27 | **Why Every Number Ends at VIER**: every German number below 10^24 reaches four after at most five steps; 613 is the smallest that needs five | Confirmed, known result | [`number-word-chain/`](number-word-chain/) |
| 2026-11-27 | **Pokémon Type Coverage**: 7 attack types hit every single type super-effectively, 10 hit all 171 single and dual typings | Confirmed, known result | [`pokemon-type-coverage/`](pokemon-type-coverage/) |

## How an entry is built

Each folder stands on its own:

- `README.md`: the result, how to verify it, and its limits
- the data (for example `palettes.json` and `results/`)
- a verification script that recomputes the headline numbers from the published data alone, independent of the search code
- the search or analysis code to reproduce the result

Folder names match the pages on zyric.de: `colors-for-all-eyes/` is explained at <https://zyric.de/research/colors-for-all-eyes>.

## License

Code: MIT, see [`LICENSE`](LICENSE) and each folder's `LICENSE`. Results and data may be used freely, except where a folder's `DATA_LICENSE.md` says otherwise (word lists derived from Wiktionary and wordfreq are CC BY-SA 4.0; the rail tour results are derived from timetable data under CC BY 4.0, see `germany-rail-tour/README.md`); a link back is appreciated.
