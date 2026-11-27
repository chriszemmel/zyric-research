# Colors for All Eyes

Max-min CVD palettes.

Color palettes for charts that stay as distinguishable as possible for people with color vision deficiency — searched by computer under exactly the rules of Petroff's *Accessible Color Sequences for Data Visualization* (arXiv:2107.02270), whose palettes ship with Matplotlib.

Plain-language explanation with an interactive comparison: <https://zyric.de/research/colors-for-all-eyes>

## Result

The score is Petroff's ΔE_cvd: the smallest CAM02-UCS distance between any two colors, under normal vision and simulated protan, deutan and tritan vision (Machado et al. 2009) at every severity from 1 to 100. Higher is better.

| Colors | Petroff (in Matplotlib) | Petroff's best generated candidate | **This repo** | Gain vs. best candidate |
|---:|---:|---:|---:|---:|
| 6 | 20.46 | 23.6 | **29.98** | +27 % |
| 8 | 18.06 | 19.6 | **22.77** | +16 % |
| 10 | 16.05 | 16.9 | **19.80** | +17 % |

Bonus: under Petroff's rules for *8* colors, a *10*-color palette reaches 18.83 — more than his 8-color palette (18.06).

All new palettes satisfy Petroff's group-2 lightness rules (8-bit sRGB, J′ in [40, 80/82/84], ΔJ′ ≥ 5.0/4.2/3.6). Every value is the **lower** of two independent implementations (colorspacious and colour-science).

### The palettes

```text
6:  #537A77 #62D8BA #B42900 #FC9200 #BB8AFF #8406CC
8:  #6C00FF #9D3388 #CF0000 #75806E #CE5DFF #FF8000 #A3C19A #36DEEA
10: #9B0085 #5B655B #C60A0B #A836FF #C25FA2 #709D73 #FF5C00 #DE90FF #BAC0C0 #5AEC7C
10 under 8-color rules: #A80317 #7230FF #AE3C8A #668165 #F02A00 #A871FF #D480A9 #86BA76 #3BCEF4 #D7C800
```

Matplotlib:

```python
import matplotlib.pyplot as plt
plt.rcParams["axes.prop_cycle"] = plt.cycler(color=[
    "#6C00FF", "#9D3388", "#CF0000", "#75806E",
    "#CE5DFF", "#FF8000", "#A3C19A", "#36DEEA"])
```

Color should never be the only signal: add labels, markers or line styles.

## Verify it yourself

`verify.py` is independent of the search code: it only reads hex codes and recomputes everything with colour-science.

```bash
cd colors-for-all-eyes
pip install -r requirements.txt
python3 verify.py results/new8.json
```

Expected `dE_cvd` ≈ 22.78 and `constraints_ok: true`.

## Reproduce the search

```bash
cd colors-for-all-eyes/search
python3 pool.py                       # color grid in CAM02-UCS for 4 vision types
python3 search.py 8 40 82 4.2 900 31  # N, J_min, J_max, dJ_min, seconds, seed
python3 refine.py coarse_8_31.json final_8.json
```

Iterated local search (swap a color of the currently worst pair for the best feasible candidate, perturb, restart) on a coarse RGB grid with six severities, then coordinate ascent on true 8-bit values with severities in steps of 5. Results depend on seed and time budget.

## Limits — read before using

- **Distance only.** Petroff also chose his final palettes for aesthetics (via a survey). These palettes are optimized for distance alone and may look less harmonious.
- **The old maxima were not dedicated maxima.** Petroff's 23.6 / 19.6 / 16.9 are the best values among his randomly generated candidates, not results of targeted maximization.
- **Models, not people.** CVD simulation and CAM02-UCS distance are approximations. Nothing here was tested with people with color vision deficiency.
- **Lower bounds.** Better palettes may exist.
- **At the edge of the rules.** Some colors sit right at the allowed lightness limits; uncalibrated screens can shift them.

## Data

See `palettes.json` for all values, worst pairs and both implementations' numbers.

## References

- M. A. Petroff, *Accessible Color Sequences for Data Visualization*, arXiv:2107.02270 (2021, v3 2024)
- G. M. Machado, M. M. Oliveira, L. A. F. Fernandes, *A Physiologically-based Model for Simulation of Color Vision Deficiency*, IEEE TVCG 15(6), 2009
- M. Okabe, K. Ito, *Color Universal Design*, 2008
- P. Tol, color schemes (Python package `tol-colors`)

## License

MIT, see [`LICENSE`](../LICENSE) in the repository root. The palettes themselves are facts; use them freely.
