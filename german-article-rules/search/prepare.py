"""Build the noun list for the gender-rule experiment from the german-nouns CSV (WiktionaryDE, CC BY-SA 4.0).
Usage: python prepare.py <nouns.csv>  -> nouns.tsv  (lemma, genders, zipf frequency, genitive singular forms)"""
import csv, sys, re
from wordfreq import zipf_frequency
csv.field_size_limit(10 ** 8)
BAD_POS = ("Eigenname", "Toponym", "Vorname", "Nachname", "Abkürzung", "Affix", "Suffix", "Präfix", "Gebundenes Lexem", "Buchstabe", "Wortverbindung", "Redewendung", "Zahlzeichen", "Symbol")
ok = re.compile(r"^[A-ZÄÖÜ][a-zäöüß]+$")
rows = {}
with open(sys.argv[1], encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        lemma = r["lemma"]; pos = r["pos"]
        if "Substantiv" not in pos or any(b in pos for b in BAD_POS): continue
        if not ok.match(lemma): continue
        g = {r[k] for k in ("genus", "genus 1", "genus 2", "genus 3", "genus 4") if r.get(k) in ("m", "f", "n")}
        if not g: continue
        gen = {r[k] for k in r if k.startswith("genitiv singular") and r[k]}
        if lemma in rows:
            rows[lemma][0].update(g); rows[lemma][1].update(gen)
        else: rows[lemma] = [set(g), set(gen)]
out = []
for lemma, (g, gen) in rows.items():
    out.append((lemma, "".join(sorted(g)), zipf_frequency(lemma.lower(), "de", "large"), "|".join(sorted(gen))))
out.sort(key=lambda x: (-x[2], x[0]))
with open("nouns.tsv", "w", encoding="utf-8") as fh:
    for o in out: fh.write(f"{o[0]}\t{o[1]}\t{o[2]:.2f}\t{o[3]}\n")
import collections
print(len(out), "nouns;", collections.Counter(o[1] for o in out).most_common())
print("top:", [o[0] for o in out[:40]])
print("zipf>=3:", sum(1 for o in out if o[2] >= 3), "zipf>=2:", sum(1 for o in out if o[2] >= 2), "zipf>0:", sum(1 for o in out if o[2] > 0))
