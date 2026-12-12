"""Measure top-1, top-5 and MRR of the BM25 search, without and with aliases.

    python3 evaluate.py --docs docs.jsonl --queries queries.jsonl [--aliases aliases.jsonl]

queries.jsonl: one {"query": "...", "gold": <document id>} per line.
Rank of a query = 1 + the number of documents that score strictly higher than the gold document.
"""
import argparse
import json

import numpy as np

from search import Index, load_aliases, load_docs


def measure(index, queries):
    """queries: list of (text, gold id). Returns {"top1", "top5", "mrr", "n"}."""
    ranks = []
    for text, gold in queries:
        s = index.scores(text)
        ranks.append(1 + int((s > s[index.pos[gold]]).sum()))
    r = np.array(ranks)
    return {"top1": float((r == 1).mean()), "top5": float((r <= 5).mean()), "mrr": float((1 / r).mean()), "n": len(r)}


def show(name, m):
    print(f"{name}: top-1 {100 * m['top1']:.1f}%  top-5 {100 * m['top5']:.1f}%  MRR {m['mrr']:.3f}  ({m['n']} queries)")


def main():
    ap = argparse.ArgumentParser(description="top-1 / top-5 / MRR with and without aliases.")
    ap.add_argument("--docs", required=True)
    ap.add_argument("--queries", required=True)
    ap.add_argument("--aliases")
    a = ap.parse_args()
    docs = load_docs(a.docs)
    queries = []
    with open(a.queries, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                queries.append((d["query"], d["gold"]))
    show("without aliases", measure(Index(docs), queries))
    if a.aliases:
        show("with aliases   ", measure(Index(docs, load_aliases(a.aliases)), queries))


if __name__ == "__main__":
    main()
