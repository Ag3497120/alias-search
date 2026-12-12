"""BM25 search over a small catalog, with optional alias lines added to each document.

Self-contained: numpy, scipy and fugashi (with a UniDic dictionary such as unidic-lite) are the only dependencies.

    from search import Index
    index = Index([(1, "text of document 1"), (2, "text of document 2")], aliases={1: ["how a person would say it"]})
    index.search("my problem in my own words", k=10)   # -> [(id, score), ...]

    python3 search.py --docs docs.jsonl [--aliases aliases.jsonl] --query "..."
"""
import argparse
import json
import re

import fugashi
import numpy as np
from scipy import sparse

K1, B = 1.4, 0.75

# Runs of ASCII letters/digits, or runs of kana / kanji / half-width kana. Everything else separates tokens.
TOK = re.compile(r"[a-z0-9]+|[぀-ヿ㐀-鿿ｦ-ﾟ]+")
CJK = re.compile(r"[぀-ヿ㐀-鿿ｦ-ﾟ]")
# Parts of speech kept as content words ("英" marks an ASCII token).
CONTENT = {"名詞", "動詞", "形容詞", "形状詞", "副詞", "英", "接頭辞", "接尾辞"}
# Very common lemmas that carry no meaning for search.
STOP_LEMMA = {"為る", "居る", "有る", "成る", "出来る", "得る", "無い", "其の", "此の", "事", "物", "為", "様", "所", "中", "時",
              "等", "又", "及び"}

_tagger = None


def cut(text):
    """Cut text into (surface, lemma, part of speech). Japanese runs go through fugashi; ASCII runs are kept as they are."""
    global _tagger
    if _tagger is None:
        _tagger = fugashi.Tagger()
    out = []
    for m in TOK.finditer(text.lower()):
        t = m.group(0)
        if CJK.match(t):
            for w in _tagger(t):
                f = w.feature
                out.append((w.surface, (f.lemma or w.surface).split("-")[0], f.pos1 or ""))
        else:
            out.append((t, t, "英"))
    return out


def terms(text):
    """The search terms of a text: lemmas of content words, ASCII tokens of length >= 2."""
    return [lemma for _, lemma, pos in cut(text)
            if pos in CONTENT and lemma not in STOP_LEMMA and not (pos == "英" and len(lemma) < 2)]


class Index:
    """BM25 index. docs: list of (id, text). aliases: dict id -> list of strings, added to the document as extra lines."""

    def __init__(self, docs, aliases=None):
        aliases = aliases or {}
        self.ids = [d[0] for d in docs]
        self.pos = {doc_id: i for i, doc_id in enumerate(self.ids)}
        self.term_id = {}
        rows, cols = [], []
        for i, (doc_id, text) in enumerate(docs):
            extra = aliases.get(doc_id, [])
            full = text if not extra else text + "\n" + "\n".join(extra)
            for t in terms(full):
                rows.append(self.term_id.setdefault(t, len(self.term_id)))
                cols.append(i)
        n, nt = len(docs), len(self.term_id)
        # Term frequency over the whole document text (duplicates are summed).
        tf = sparse.csr_matrix((np.ones(len(rows), np.float32), (np.array(rows, np.int64), np.array(cols, np.int64))), shape=(nt, n))
        tf.sum_duplicates()
        df = np.asarray((tf > 0).sum(1)).ravel()
        self.idf = np.log(1 + (n - df + 0.5) / (df + 0.5)).astype(np.float32)
        length = np.asarray(tf.sum(0)).ravel()
        mean = float(length.mean()) if n and length.sum() > 0 else 1.0
        c = tf.tocoo()
        w = c.data * (K1 + 1) / (c.data + K1 * (1 - B + B * length[c.col] / mean)) * self.idf[c.row]
        self.weights = sparse.csr_matrix((w, (c.row, c.col)), shape=(nt, n))  # term x document

    def scores(self, query):
        """BM25 score of every document, in the order the documents were given. Query terms are de-duplicated."""
        q = sorted({self.term_id[t] for t in terms(query) if t in self.term_id})
        if not q:
            return np.zeros(len(self.ids), np.float32)
        return np.asarray(self.weights[q].sum(0)).ravel()

    def search(self, query, k=10):
        """The k best documents as [(id, score), ...], best first."""
        s = self.scores(query)
        order = np.argsort(-s, kind="stable")[:k]
        return [(self.ids[i], float(s[i])) for i in order]

    def megabytes(self):
        m = self.weights
        return (m.data.nbytes + m.indices.nbytes + m.indptr.nbytes) / 1e6


def doc_text(d):
    """One catalog entry as text: a line per field, keywords one per line. A plain "text" field is also accepted."""
    lines = [str(d[k]) for k in ("title", "title_en", "summary", "returns", "text") if d.get(k)]
    lines += [str(x) for x in d.get("keywords") or []]
    return "\n".join(lines)


def load_docs(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                out.append((d["id"], doc_text(d)))
    return out


def load_aliases(path):
    """Read the JSONL written by write_aliases.py: {"id": ..., "aliases": [...]} per line."""
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                out[d["id"]] = [str(x) for x in d["aliases"]]
    return out


def main():
    ap = argparse.ArgumentParser(description="BM25 search, with optional aliases.")
    ap.add_argument("--docs", required=True, help="documents JSONL")
    ap.add_argument("--aliases", help="aliases JSONL written by write_aliases.py")
    ap.add_argument("--query", required=True)
    ap.add_argument("-k", type=int, default=10)
    a = ap.parse_args()
    index = Index(load_docs(a.docs), load_aliases(a.aliases) if a.aliases else None)
    for doc_id, score in index.search(a.query, a.k):
        print(f"{score:.3f}\t{doc_id}")


if __name__ == "__main__":
    main()
