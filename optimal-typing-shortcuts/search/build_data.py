"""Snapshot the word frequencies used by the experiment (from the `wordfreq` package, 'large' lists).
Writes freq_<lang>.tsv:  token <TAB> occurrences per 100 million words.
Kept: every purely alphabetic token (a-z, plus äöüß for German)."""
import sys, re, wordfreq
for lang in ("de", "en"):
    d = wordfreq.get_frequency_dict(lang, wordlist="large")
    alpha = "abcdefghijklmnopqrstuvwxyz" + ("äöüß" if lang == "de" else "")
    pat = re.compile("^[" + alpha + "]+$")
    rows = [(w, round(f * 1e8)) for w, f in d.items() if pat.match(w)]
    rows = [(w, f) for w, f in rows if f > 0]
    rows.sort(key=lambda x: (-x[1], x[0]))
    with open(f"freq_{lang}.tsv", "w", encoding="utf-8") as fh:
        for w, f in rows: fh.write(f"{w}\t{f}\n")
    print(lang, len(rows), "tokens", "wordfreq", getattr(wordfreq, "__version__", "?"))
