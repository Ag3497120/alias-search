日本語: [README.ja.md](README.ja.md)

# alias-search: search that puts "how a person with the problem would say it" on the document side

For every 1 document, an AI writes 3 lines of "what a person who does not know this document's name might type into a search box, as a problem", and these lines are added to the document. Then the search is plain BM25 (term matching). The AI is shown only the document's own text, never the search queries. The AI is called only to write the aliases; searching needs no model and no AI. It was measured on a Japanese catalog of software parts and on FAQs of Japanese government agencies. Details are in the report (`docs/report.en.md`; the Japanese original is `docs/report.ja.md`).

## Contents

| File | What it is |
|---|---|
| `write_aliases.py` | Writes the aliases (calls an AI) |
| `alias_prompt.txt` | The prompt that asks for aliases (for the catalog; the one used in the experiment) |
| `alias_prompt_faq.txt` | The same, for the FAQ (the one used in the experiment) |
| `search.py` | BM25 search with aliases (k1=1.4, b=0.75) |
| `evaluate.py` | Measures top-1, top-5 and MRR without and with aliases |
| `docs/report.ja.md` | Technical report (draft; the original, in Japanese) |
| `docs/report.en.md` | English translation of the report (where the two differ, the Japanese version prevails) |
| `results/` | The result files behind the report's numbers (numbers only) |
| `data/` | 22,794 lines of aliases written for the government FAQs (JaGovFaqs-22k), the ones used in section 4B of the report |
| `reproduce/jagovfaqs/` | How to rebuild the government-FAQ measurement from public data |

The 2 prompts (`alias_prompt.txt`, `alias_prompt_faq.txt`) are kept exactly as they were used in the experiment and are not translated or edited.
`alias_prompt.txt` asks the model to write, for each software part, 3 short Japanese phrases (at most 25 characters each) that a developer who does not know the part's name might type into a search box when they have the problem the part solves.
`alias_prompt_faq.txt` asks the model to write, for each government FAQ answer, 3 short Japanese phrases (at most 25 characters each) that a member of the public might type into a search box when they have the question the answer resolves, without copying the answer's wording.

## Requirements

- Python 3
- numpy, scipy
- fugashi and the dictionary unidic-lite
- Only for writing aliases: a command that calls the AI (default `claude`). Not needed for searching.

```
pip install -r requirements.txt
```

The tested environment is Python 3.13.5, numpy 1.26.4, scipy 1.16.3, fugashi 1.5.2, unidic-lite 1.0.8 (dictionary UniDic 2.1.2).
A different dictionary cuts words differently, and the numbers change.

## Usage

Documents: 1 line = 1 JSON object. Missing fields are allowed.

```
{"id": 1, "title": "...", "title_en": "...", "summary": "...", "returns": "...", "keywords": ["...", "..."]}
```

Plain-text documents can be given as `{"id": 1, "text": "..."}`. In that case, pass a prompt that fits your documents with `--prompt` (for example `alias_prompt_faq.txt`).

1. Write the aliases

```
python3 write_aliases.py --docs docs.jsonl --out aliases.jsonl
```

Documents are sent to the AI 80 at a time. Those that do not come back are sent again 1 time only.
Results are appended to `aliases.jsonl` as they arrive. If you stop it midway, the same command continues from where it stopped.
The command that calls the AI can be changed with `--cmd`. The prompt is passed on standard input, and the reply is read from standard output.
With `--dry-run`, it prints the size of the prompt for 1 call (the first) and stops. It calls nothing.

2. Search

```
python3 search.py --docs docs.jsonl --aliases aliases.jsonl --query "入力のたびに何度も動いて重い"
```

From Python:

```python
from search import Index
index = Index([(1, "文書 1 の文章"), (2, "文書 2 の文章")], aliases={1: ["別名 A", "別名 B", "別名 C"]})
index.search("質問", k=10)  # [(id, score), ...]
```

3. Measure

```
python3 evaluate.py --docs docs.jsonl --aliases aliases.jsonl --queries queries.jsonl
```

`queries.jsonl` has 1 `{"query": "...", "gold": <id of the correct document>}` per line.
It prints top-1, top-5 and MRR without and with aliases.

## Numbers

There are 2 parts. A is a catalog of software parts (the queries were written by AI); B is government FAQs (the questions were written by people).
The numbers are copied from the report (`docs/report.ja.md`).

### A. Catalog (25,544 software parts)

The sealed 400 queries, opened only 1 time (Claude Opus 5.5 and Claude Sonnet 5.5 wrote 200 each). Top-1 / top-5 / MRR.

| Retriever | No aliases | Aliases on all entries | Gain (MRR) |
|---|---|---|---|
| BM25 | 31.8% / 50.7% / 0.412 | 56.2% / 80.2% / 0.676 | +0.264 |
| Tuned BM25 (this study's settings; BM25 with 2 settings added) | 35.0% / 57.2% / 0.451 | 58.2% / 84.5% / 0.698 | +0.247 |
| multilingual-e5-small | 33.2% / 56.5% / 0.439 | 48.5% / 74.2% / 0.604 | +0.165 |
| ruri-v3-130m | 42.5% / 68.5% / 0.540 | 59.0% / 87.0% / 0.713 | +0.172 |
| Hybrid (BM25 + e5, half each) | 41.0% / 63.0% / 0.513 | 63.0% / 86.0% / 0.736 | +0.223 |
| Hybrid (BM25 + ruri, half each) | 39.5% / 68.5% / 0.523 | 68.0% / 90.2% / 0.781 | +0.259 |

On a separate set of 150 queries (old queries that were not used for tuning the method; tuned BM25), MRR rose from 0.740 to 0.820. The shuffled-alias control (aliases randomly reassigned to other entries) was 0.730.

Writing the aliases for all entries took 320 AI calls, about 40 minutes, and about 18 dollars at list price (about 0.0007 dollars for 1 entry).
BM25 + aliases takes about 1.5 ms for 1 query on a CPU, with a 21 MB index.

### B. Government FAQs (JaGovFaqs-22k, 22,794 entries)

Documents are the answer texts; queries are 3,420 questions chosen with a seed. Top-1 / top-5 / MRR / nDCG@10.

| Retriever | No aliases | Aliases on all entries | Gain (MRR) |
|---|---|---|---|
| BM25 | 48.6% / 71.2% / 0.588 / 0.630 | 54.9% / 78.4% / 0.654 / 0.695 | +0.066 |
| ruri-v3-130m | 64.2% / 85.5% / 0.735 / 0.771 | 67.1% / 88.5% / 0.767 / 0.804 | +0.032 |
| Hybrid (BM25 + ruri, half each) | 57.6% / 80.0% / 0.676 / 0.717 | 63.6% / 85.7% / 0.735 / 0.772 | +0.058 |

The shuffled-alias control (mean of 20 runs) was 0.539 with BM25, lower than with no aliases. Aliases that do not fit do harm.

### How to read this

How much aliases help depends on the kind of gap. In the catalog (everyday words for a problem vs. technical names and English terms) they help a lot, and BM25 with aliases beat ruri without aliases (0.676 vs. 0.540). In the FAQs (ordinary sentences vs. ordinary sentences) they helped, but less, and ruri stayed higher (0.654 vs. 0.735).

This measurement can be rebuilt from public data (`reproduce/jagovfaqs/`). The aliases used in the report are in `data/jagovfaqs22k_aliases.jsonl`, so the same values can be measured without writing aliases.

## Limitations

- **Not checked with queries written by people.** All catalog queries were written by AI (Gemini, Claude Opus 5.5, Claude Sonnet 5.5). Queries written by people can be vaguer and shorter.
- **The writers of the queries and of the phrasings are from the same family.** The 400 queries were written by Claude Opus 5.5 and Claude Sonnet 5.5, and the phrasings by Claude Sonnet 5.5. Part of the result may come from their phrasing being similar.
- **The FAQ questions were written as pairs with the answers.** They were written by people, but by the same agency, together with the answer. That is different from a stranger searching in their own words.
- **The FAQ test questions use our own split.** It differs from the JMTEB retrieval split, so the numbers cannot be put directly next to those of other reports.
- **We cannot rule out that ruri-v3 saw this FAQ in training.** According to the distributor's description, JaGovFaqs is not in the fine-tuning data. But the pre-training data could not be checked, and the authors' dataset collection contains JaGovFaqs. If it was seen, ruri's values are inflated.
- **Only 2 small embedding models were compared** (multilingual-e5-small and ruri-v3-130m). No comparison with large models or re-ranking models.
- **Only 2 document collections were tried**: a catalog of software parts (whose text was generated by AI) and government FAQs. The gains differed greatly between the 2. How other kinds of documents behave is unknown.
- **Only 1 correct answer was counted.** Only the part from which the query was written counts as correct. When a similar, different part ranks higher, it is a miss.
- **The sealed 400 queries were chosen only from parts that have a role.** The breakdown by layer is skewed (the base layer has 9).
- **We cannot say that the structure helped.** What was confirmed is that the placed word data helps.
- **The cost figures are estimates.** Tokens were counted with another model's tokenizer. The preamble added to every call and what the model used for thinking are not included. In practice it ran within a subscription's allowance.

The catalog itself and the catalog queries are not in this repository.

## Related work

This method is not a new idea. doc2query and docTTTTTquery train a generator that predicts queries from a document and add the predicted queries to the document before indexing. Doc2Query-- reports that discarding the less relevant generated queries improves effectiveness and makes the index smaller. Re-Invoke, for retrieving AI tools, uses an LLM to generate queries for each tool description and adds them, and also uses an LLM to interpret the query at search time. Tool-DE reports that having an LLM write fields for tool descriptions improves retrieval with both BM25 and embedding models. That "adding phrasings written by an LLM to descriptions of parts or tools improves retrieval" has already been shown. What was checked here is how well it works under these conditions: Japanese, no LLM call at search time, 3 lines for 1 entry, 2 kinds of data, and 1 sealed measurement. The references are in section 8 of the report.

## License

- Code (`*.py`) and prompts (`alias_prompt*.txt`): MIT License (`LICENSE`).
- Report text (`docs/`), result numbers (`results/`), alias data (`data/`): CC BY 4.0 (`LICENSE-docs.md`).
- The alias data was made from JaGovFaqs-22k (CC BY 4.0). The attribution is in `data/README.md`.
