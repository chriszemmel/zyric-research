"""The shorthand model (shared by solver and baselines; the verifier re-implements it on its own).

A shortcut maps a CODE of 2-3 letters to a WORD. Typing the code and then a space/punctuation
expands it to the word.
Rules for a (word, code) pair:
  * the code is shorter than the word
  * the code starts with the first letter of the word and its letters appear in the word in order
gain(word, code) = F[word] * (len(word) - len(code))  -  KAPPA * F[code]
  F = occurrences per 100 million words; the second term charges KAPPA keystrokes for every time
  the code itself would have been typed as a real token (an unwanted expansion).
Only pairs with gain > 0 are considered. Each word gets at most one code, each code at most one word.
Tie-break (never overrides gain): prefer memorable codes, score 2 if the code is a prefix of the
word, 1 if it ends with the word's last letter, else 0.  weight = gain * K + score."""
import itertools
KAPPA = 10
K = 10_000
VOCAB = 10_000
def load(lang):
    F = {}
    for line in open(f"freq_{lang}.tsv", encoding="utf-8"):
        w, f = line.rstrip("\n").split("\t"); F[w] = int(f)
    return F
def codes_for(word, lengths):
    out = set()
    rest = word[1:]
    for L in lengths:
        if L >= len(word): continue
        if L == 1: out.add(word[0]); continue
        for idx in itertools.combinations(range(len(rest)), L - 1):
            out.add(word[0] + "".join(rest[i] for i in idx))
    return out
def score(word, code):
    if word.startswith(code): return 2
    if code[-1] == word[-1]: return 1
    return 0
def edges(F, lengths, vocab=VOCAB, minlen=None):
    minlen = minlen or (min(lengths) + 1)
    words = [w for w in sorted(F, key=lambda w: (-F[w], w)) if len(w) >= minlen][:vocab]
    E = {}
    for w in words:
        for c in codes_for(w, lengths):
            g = F[w] * (len(w) - len(c)) - KAPPA * F.get(c, 0)
            if g > 0: E[w, c] = g * K + score(w, c)
    return words, E
