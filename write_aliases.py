"""Write 3 short aliases ("how a person with the problem would say it") for every catalog entry.

The model sees only the entry's own text. This script has no query input at all.

    python3 write_aliases.py --docs docs.jsonl --out aliases.jsonl [--cmd "..."] [--parallel 6] [--dry-run]

docs.jsonl: one {"id", "title", "title_en", "summary", "returns", "keywords": [...]} per line; missing fields are allowed.
A plain document can be given as {"id", "text"} instead (use --prompt with instructions that fit your documents).
aliases.jsonl: one {"id": ..., "aliases": ["...", "...", "..."]} per line, appended as batches finish.
A rerun skips the ids already in the output file.

--cmd is the shell command that calls the model: the prompt goes to its stdin, the reply is read from its stdout.
"""
import argparse
import json
import os
import shlex
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CMD = 'claude -p --no-session-persistence --model sonnet --tools ""'
BATCH = 80


def doc_line(n, d):
    """One document as one prompt line. n is the number the model must echo back."""
    g = lambda k: " ".join(str(d.get(k) or "").split())  # keep each document on a single line
    if d.get("text") is not None and not any(d.get(k) for k in ("title", "title_en", "summary", "returns", "keywords")):
        return f'{n}. {g("text")}'  # a plain document: just its text
    kw = "; ".join(" ".join(str(x).split()) for x in d.get("keywords") or [])
    return f'{n}. {g("title")} / {g("title_en")} — {g("summary")} — {g("returns")} [keywords: {kw}]'


def build_prompt(head, rows):
    """rows: list of (number, document)."""
    return head + "\n".join(doc_line(n, d) for n, d in rows)


def parse_reply(out):
    """Read {"a": [{"n": number, "ja": [3 strings]}]} from the reply. Anything unreadable gives an empty result."""
    try:
        got = {}
        for x in json.loads(out[out.find("{"):out.rfind("}") + 1])["a"]:
            try:
                got[int(x["n"])] = [str(v) for v in x["ja"]][:3]
            except (KeyError, TypeError, ValueError):
                continue
        return got
    except Exception:
        return {}


def ask(cmd, head, rows, timeout):
    try:
        out = subprocess.run(cmd, input=build_prompt(head, rows), capture_output=True, text=True, timeout=timeout).stdout
    except (subprocess.TimeoutExpired, OSError):
        return {}
    want = {n for n, _ in rows}
    return {n: v for n, v in parse_reply(out).items() if n in want and v}


def main():
    ap = argparse.ArgumentParser(description="Write 3 aliases per document with an LLM command.")
    ap.add_argument("--docs", required=True, help="documents JSONL")
    ap.add_argument("--out", required=True, help="output JSONL (appended; a rerun resumes)")
    ap.add_argument("--cmd", default=DEFAULT_CMD, help="command that reads the prompt on stdin and prints the reply")
    ap.add_argument("--prompt", default=os.path.join(HERE, "alias_prompt.txt"), help="instruction text file")
    ap.add_argument("--batch", type=int, default=BATCH, help="documents per call")
    ap.add_argument("--parallel", type=int, default=6, help="calls running at the same time")
    ap.add_argument("--timeout", type=int, default=1500, help="seconds per call")
    ap.add_argument("--dry-run", action="store_true", help="print the first batch's prompt size and exit; calls nothing")
    a = ap.parse_args()

    head = open(a.prompt, encoding="utf-8").read()
    docs = []
    with open(a.docs, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                docs.append(json.loads(line))
    done = set()
    if os.path.exists(a.out):
        with open(a.out, encoding="utf-8") as f:
            for line in f:
                try:
                    done.add(json.dumps(json.loads(line)["id"]))
                except Exception:
                    continue  # a half-written last line from an interrupted run
    # Documents get their line number in the file as the number shown to the model, so any kind of id works.
    todo = [(n, d) for n, d in enumerate(docs) if json.dumps(d["id"]) not in done]
    batches = [todo[i:i + a.batch] for i in range(0, len(todo), a.batch)]
    print(f"documents {len(docs)}, already written {len(docs) - len(todo)}, to write {len(todo)}, batches {len(batches)}", flush=True)

    if a.dry_run:
        if batches:
            p = build_prompt(head, batches[0])
            print(f"first batch: {len(batches[0])} documents, prompt {len(p)} characters, {len(p.encode('utf-8'))} bytes")
        print("dry run: nothing was called")
        return

    cmd = shlex.split(a.cmd)
    lock = threading.Lock()

    def run(job):
        b, rows = job
        got = ask(cmd, head, rows, a.timeout)
        miss = [r for r in rows if r[0] not in got]
        if miss:
            got.update(ask(cmd, head, miss, a.timeout))  # one retry for the skipped ones
        with lock, open(a.out, "a", encoding="utf-8") as f:
            for n, d in rows:
                if n in got:
                    f.write(json.dumps({"id": d["id"], "aliases": got[n]}, ensure_ascii=False) + "\n")
        return b, len(got), len(rows)

    missing = 0
    with ThreadPoolExecutor(max(1, a.parallel)) as ex:
        for b, k, n in ex.map(run, enumerate(batches)):
            missing += n - k
            print(f"batch {b + 1}/{len(batches)}: written {k} of {n}", flush=True)
    if missing:
        print(f"{missing} documents got no aliases. Run the same command again to fill them.")


if __name__ == "__main__":
    main()
