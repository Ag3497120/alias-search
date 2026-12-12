"""Reproduce the JaGovFaqs-22k measurement (BM25, without and with aliases) with public data and this component only.

    python3 run.py prepare     download the data (or use --data-dir) and write docs / queries
    python3 run.py aliases     write 3 aliases per answer with write_aliases.py (calls an LLM; takes time and usage)
    python3 run.py evaluate    BM25 without and with aliases (evaluate.py)
    python3 run.py evaluate --aliases ../../data/jagovfaqs22k_aliases.jsonl
                               the same, with the aliases used for the report (no new aliases needed)

Files are written to --work (default: ./work next to this script).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # the repository root, where search.py etc. live

REPO_ID = "matsuxr/JaGovFaqs-22k"
REVISION = "a9fd35ae0f7d984cef7c054cfa6ae68bc7b5d354"
DATA_SHA256 = "6c0b62f05ebac1c6130612f61d5d7d461ea75a276ecd04bb276b775043b2a4ca"
N_ROWS = 22794
SEED, N_TEST = 3301, 3420
SHOWN_CHARS = 400  # the alias writer sees only the first 400 characters of each answer


def data_path(a):
    if a.data_dir:
        return os.path.join(a.data_dir, "data.jsonl")
    from huggingface_hub import snapshot_download  # pip install huggingface_hub
    d = snapshot_download(repo_id=REPO_ID, repo_type="dataset", revision=REVISION, allow_patterns=["data.jsonl", "README.md"])
    return os.path.join(d, "data.jsonl")


def prepare(a):
    path = data_path(a)
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != DATA_SHA256:
        print(f"warning: data.jsonl SHA-256 is {h}, not the one used in the report ({DATA_SHA256})")
    rows = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    assert len(rows) == N_ROWS, f"expected {N_ROWS} rows, got {len(rows)}"
    os.makedirs(a.work, exist_ok=True)
    # Documents: the answer text, surrounding whitespace stripped. The id is the row number in data.jsonl.
    with open(os.path.join(a.work, "docs.jsonl"), "w", encoding="utf-8") as f:
        for i, r in enumerate(rows):
            f.write(json.dumps({"id": i, "text": r["Answer"].strip()}, ensure_ascii=False) + "\n")
    # What the alias writer sees: the first 400 characters of the same text. No question, agency or URL.
    with open(os.path.join(a.work, "docs_for_alias.jsonl"), "w", encoding="utf-8") as f:
        for i, r in enumerate(rows):
            f.write(json.dumps({"id": i, "text": r["Answer"].strip()[:SHOWN_CHARS]}, ensure_ascii=False) + "\n")
    # Test questions: seed 3301, the first 3,420 rows of a random order, then back in the order of data.jsonl.
    test = sorted(np.random.default_rng(SEED).permutation(N_ROWS)[:N_TEST].tolist())
    with open(os.path.join(a.work, "queries.jsonl"), "w", encoding="utf-8") as f:
        for i in test:
            f.write(json.dumps({"query": rows[i]["Question"].strip(), "gold": i}, ensure_ascii=False) + "\n")
    json.dump({"seed": SEED, "test_rows": test}, open(os.path.join(a.work, "split.json"), "w"))
    print(f"documents {len(rows)}, test questions {len(test)}, written to {a.work}")


def aliases(a):
    cmd = [sys.executable, os.path.join(ROOT, "write_aliases.py"),
           "--docs", os.path.join(a.work, "docs_for_alias.jsonl"),
           "--out", os.path.join(a.work, "aliases.jsonl"),
           "--prompt", os.path.join(ROOT, "alias_prompt_faq.txt"),
           "--parallel", str(a.parallel)]
    if a.cmd:
        cmd += ["--cmd", a.cmd]
    if a.dry_run:
        cmd.append("--dry-run")
    subprocess.run(cmd, check=True)


def evaluate(a):
    cmd = [sys.executable, os.path.join(ROOT, "evaluate.py"),
           "--docs", os.path.join(a.work, "docs.jsonl"),
           "--queries", os.path.join(a.work, "queries.jsonl")]
    al = os.path.abspath(a.aliases) if a.aliases else os.path.join(a.work, "aliases.jsonl")
    if a.aliases and not os.path.exists(al):
        sys.exit(f"no such file: {al}")
    if os.path.exists(al):
        cmd += ["--aliases", al]
    else:
        print("no aliases.jsonl yet: measuring without aliases only")
    subprocess.run(cmd, check=True, cwd=ROOT)


def main():
    ap = argparse.ArgumentParser(description="Reproduce the JaGovFaqs-22k measurement.")
    ap.add_argument("step", choices=["prepare", "aliases", "evaluate"])
    ap.add_argument("--work", default=os.path.join(HERE, "work"), help="folder for the files this script writes")
    ap.add_argument("--data-dir", help="a folder that already holds data.jsonl of the same revision (skips the download)")
    ap.add_argument("--parallel", type=int, default=8, help="alias calls at the same time (the report used 8)")
    ap.add_argument("--cmd", help="command that calls the model (default: the one in write_aliases.py)")
    ap.add_argument("--aliases", help="evaluate step: an aliases file to use instead of work/aliases.jsonl "
                    "(for example ../../data/jagovfaqs22k_aliases.jsonl, the aliases used for the report)")
    ap.add_argument("--dry-run", action="store_true", help="aliases step: show the first prompt size only; calls nothing")
    a = ap.parse_args()
    {"prepare": prepare, "aliases": aliases, "evaluate": evaluate}[a.step](a)


if __name__ == "__main__":
    main()
