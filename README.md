# Zyric Research

Open questions, checkable results, clearly classified. Every entry comes with its data and the code to verify it.

Each entry is explained for a general audience at <https://zyric.de/research>.

## Entries

| Date | Entry | Classification | Folder |
|---|---|---|---|
| 2026-11-27 | **Colors for All Eyes**: chart palettes that stay distinguishable with color vision deficiency, up to 27 % better than the best known candidates under exactly the same rules | New record, narrowly defined | [`colors-for-all-eyes/`](colors-for-all-eyes/) |

## How an entry is built

Each folder stands on its own:

- `README.md`: the result, how to verify it, and its limits
- the data (for example `palettes.json` and `results/`)
- a verification script that recomputes the headline numbers from the published data alone, independent of the search code
- the search or analysis code to reproduce the result

Folder names match the pages on zyric.de: `colors-for-all-eyes/` is explained at <https://zyric.de/research/colors-for-all-eyes>.

## License

Code: MIT, see [`LICENSE`](LICENSE). Results and data may be used freely; a link back is appreciated.
