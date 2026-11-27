"""Load the held-out text corpora as plain strings. Paths are relative to a corpus directory
(see fetch_corpora.sh). None of these texts was used to build the shortcut tables."""
import os, glob, re, csv, sys

def _read(fn, enc="utf-8"):
    with open(fn, encoding=enc, errors="replace") as fh: return fh.read()

def load(corp):
    j = lambda *a: os.path.join(corp, *a)
    out = {"de": {}, "en": {}}
    # German
    out["de"]["News (10kGNAD, Austrian newspaper articles)"] = "\n".join(
        line.split(";", 1)[1] for line in _read(j("10kgnad.csv")).splitlines() if ";" in line)
    out["de"]["Parliament (Europarl sample)"] = "\n".join(_read(f) for f in sorted(glob.glob(j("europarl_raw/german/*"))))
    tweets = [l.split("\t")[0] for l in _read(j("germeval.txt")).splitlines()]
    out["de"]["Tweets (GermEval 2018)"] = "\n".join(re.sub(r"@\w+|https?://\S+|\|LBR\|", " ", t) for t in tweets)
    k = _read(j("kafka_22367-8.txt"), "latin-1")
    a = k.find("*** START"); b = k.find("*** END")
    out["de"]["Fiction (Kafka, Die Verwandlung, 1915)"] = k[k.find("\n", a) + 1:b] if a >= 0 and b > a else k
    out["de"]["Legal (Universal Declaration of Human Rights)"] = _read(j("udhr2/deu.txt"))
    # English
    brown = []
    for f in sorted(glob.glob(j("brown/c[a-r][0-9][0-9]"))):
        for tok in _read(f).split():
            brown.append(tok.rsplit("/", 1)[0])
    out["en"]["Mixed prose (Brown corpus, 500 texts)"] = " ".join(brown)
    out["en"]["Parliament (Europarl sample)"] = "\n".join(_read(f) for f in sorted(glob.glob(j("europarl_raw/english/*"))))
    out["en"]["Web and chat (NLTK webtext)"] = "\n".join(_read(f, "latin-1") for f in sorted(glob.glob(j("webtext/*.txt"))))
    out["en"]["Fiction (Austen, Emma, 1815)"] = _read(j("gutenberg/austen-emma.txt"))
    out["en"]["Legal (Universal Declaration of Human Rights)"] = _read(j("udhr2/eng.txt"))
    for l in out:
        for k2 in out[l]: out[l][k2] = re.sub(r"\s+", " ", out[l][k2]).strip()
    return out
