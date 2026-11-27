#!/bin/sh
# Downloads the held-out corpora used by evaluate.py into ./corpora (about 40 MB).
set -e
mkdir -p corpora && cd corpora
for p in europarl_raw gutenberg udhr2 brown webtext; do
  curl -sL -o $p.zip https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/$p.zip && unzip -q -o $p.zip && rm $p.zip
done
curl -sL -o 10kgnad.csv https://raw.githubusercontent.com/tblock/10kGNAD/master/articles.csv
curl -sL -o germeval.txt https://raw.githubusercontent.com/uds-lsv/GermEval-2018-Data/master/germeval2018.training.txt
curl -sL -o kafka_22367-8.txt https://raw.githubusercontent.com/GITenberg/Die-Verwandlung_22367/master/22367-8.txt
echo "done; now run: python3 evaluate.py corpora"
