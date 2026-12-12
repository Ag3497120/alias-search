The Japanese version (docs/report.ja.md) is the original. Where the two differ, the Japanese version prevails.

# Reaching parts with the words of a problem: putting "phrasings" on the catalog side (technical report, draft)

Draft: 2026-12-12. All numbers were copied from the experiment records. The main result files are in `results/` in this repository.

## Terminology

The English files of this repository use these fixed translations.

| Japanese | English |
|---|---|
| 別名 | aliases |
| 言い方 | phrasings (the aliases written for the catalog; the same thing as aliases) |
| 封をした 400 件 | sealed 400 queries |
| 混ぜた形（BM25 と ruri を半分ずつ） | hybrid (BM25 + ruri, half each) |
| 設定入りの検索 | tuned BM25 (this study's settings) |
| 付け替えた対照 | shuffled-alias control |
| 依頼 | query (for the catalog: "query (request)") |
| 族 / 部品 | catalog entry |
| 言えないこと | Limitations |
| 上位 1 件 / 上位 5 件 | top-1 / top-5 |
| 調整用 | tuning half |
| 最終用 | final half |
| 困りごとの言葉 | the words of a problem (everyday words for the trouble) |
| 溝 | gap |
| 検索器 | retriever |
| 層 | layer |
| 役割 | role |
| 定義書 | definition document (written before measuring) |
| 判定 | criterion |

In the body, "part" (部品) means a catalog entry of the software-parts catalog.

## Summary

When a catalog of software parts (25,544 entries) is searched with the words of a problem, the correct part often does not come near the top. The words of the query (request) differ from the words of the part's name and description.

In this report, for every 1 catalog entry, an AI wrote 3 lines of "phrasings that a person who does not know this part might use to describe their problem", and these were added. The AI was shown only the part's text, never the queries.

On the sealed 400 queries, opened only 1 time, the MRR of term-matching search (BM25) rose from 0.412 to 0.676. With an embedding model for Japanese it also rose, from 0.540 to 0.713. It rose with all 4 retrievers, and no combination went down. Writing the phrasings for all entries took 320 AI calls, about 40 minutes, and about 18 dollars at list price.

The same method was measured only 1 time on public data with questions written by people as well (government FAQs, 22,794 entries). It rose there too, but the gain was smaller (BM25: from 0.588 to 0.654). How much aliases help depends on the kind of gap. It is large for gaps against technical names and English terms, and small between ordinary sentences.

All catalog queries were written by AI; for the catalog, this has not yet been checked with queries written by people.

Adding phrasings written by an LLM to descriptions of parts or tools has already been shown by Re-Invoke and Tool-DE (section 8). This report checks it under these conditions: Japanese, no LLM call at search time, 3 lines for 1 entry, 2 kinds of data, and 1 sealed measurement.

## 1. The problem: the gap between the words of a problem and the names of parts

A person looking for a part does not know its name. They write "from 2 lists of time slots, I want only the periods that overlap". The catalog, on the other hand, says "intersection of interval sequences". Almost no words overlap.

To measure this gap, another AI translated the queries literally into English, and the translations were added. Just turning them into everyday English did not help (MRR 0.704 → 0.691, the 150 queries of the tuning half). The gap is not a difference of language but a difference of phrasing (the words of a problem vs. the names of mechanisms).

Another approach is to call an AI at every search and add technical words to the query. On the 150 queries of the tuning half, MRR rose from 0.704 to 0.818. Looking at the added words separately, what helped were words that appear in the part's text (such as the English names of mechanisms), and more than half of the added words did not appear in the part's text. Adding only the words that do not appear made it worse (0.624).

## 2. Method: 3 lines of phrasings for 1 entry, written without seeing the queries

- For every 1 catalog entry, have the AI write 3 Japanese phrasings, each at most 25 characters.
- The AI is shown only the text of that 1 entry (Japanese title, English title, summary, what it returns, aliases and keywords). Not 1 query is shown.
- The instruction: "Japanese phrasings that a person who does not know this part's name might type into a search box as a problem. Do not copy words specific to the title."
- The 3 written lines are added as lines of that 1 entry, and the search index is rebuilt. The search mechanism is not changed.
- The writer is Claude Sonnet 5.5. 76,632 phrasings for all 25,544 entries.

The idea of this method is not new. Adding phrasings written by an LLM to descriptions of parts or tools has been shown in Re-Invoke and Tool-DE (section 8.2). What this report checks is how well it works under these conditions: Japanese, no LLM call at search time, 3 lines for 1 entry, on 2 kinds of data, with 1 sealed measurement.

Examples:

| Part title | Written phrasings |
|---|---|
| ベクトル時計の因果比較 (causal comparison of vector clocks) | 複数サーバーの更新の先後を判定したい／同時に書き込まれた競合かどうか見分ける／分散環境でどちらの変更が新しいか比べる |
| 区間列同士の共通部分 (intersection of interval sequences) | 二つの範囲リストの重なる部分だけ欲しい／期間の一覧同士でかぶっている所を抜き出す／AとBの両方に入る時間帯を求めたい |
| 期限までの残り時間 (time left until a deadline) | 締切まであと何日かを出したい／期日までの残りを秒や日で表示／期限切れのとき無効にしたい |

## 3. Procedure: write the conditions before measuring

To avoid changing the conditions after seeing the results, the work followed these rules.

- **Write before measuring**: what to measure, what to compare against, and the numbers of the criteria were written into a definition document before measuring. The time of writing was checked on a clock and recorded.
- **Separate the tuning half from the confirmation set**: the queries used to decide the method and the queries measured 1 time at the end are kept apart. The confirmation set was not read before the confirmation.
- **Measure sealed data only 1 time**: the 400 queries were encrypted on the spot as they were written, and only the owner held the key. After the method and the models were all fixed, they were opened and measured 1 time. No retries.
- **Random control**: a form in which the phrasings were randomly reassigned to other parts was used as the control, to remove the effect of merely adding text.
- **Fix the phrasings first**: the phrasings file was hashed and sealed, so that it could not be edited after seeing the queries.
- **Report everything that did not work**: the number of forms to try was decided in advance, and no ideas were added after seeing the results.

The AI that wrote the queries and the AI that wrote the phrasings were kept apart (queries: Gemini, Claude Opus 5.5, partly Claude Sonnet 5.5; phrasings: Claude Sonnet 5.5). However, Opus and Sonnet are from the same family (section 6).

## 4. Results

The results are shown in 2 parts. A is the catalog of software parts (queries written by AI); B is the government FAQs (questions written by people).

**How to read them, first. How much aliases help depends on the kind of gap.**

| | A catalog | B government FAQs |
|---|---|---|
| Words of the question vs. the document | words of a problem vs. technical names and English terms | ordinary sentences vs. ordinary sentences |
| BM25 without aliases (MRR) | 0.412 | 0.588 |
| Gain from aliases: BM25 | +0.264 | +0.066 |
| Gain from aliases: ruri-v3-130m | +0.172 | +0.032 |
| BM25 with aliases vs. ruri without aliases | 0.676 vs. 0.540 (BM25 higher) | 0.654 vs. 0.735 (ruri higher) |

Where the gap is large (A), aliases help a lot, and light term-matching search draws level with an embedding model. Where the gap is small (B), they help but only a little, and the embedding model is higher.

## 4A. Catalog (25,544 software parts)

### 4A.1 The unused 150 queries (tuned BM25)

Of the 300 old queries (written by Gemini), the 150 that were not used for tuning the method were measured only 1 time.

| Form | Top-1 | Top-5 | MRR |
|---|---|---|---|
| Query only | 67.3% | 81.3% | 0.740 |
| Phrasings on all entries | 74.0% | 88.7% | 0.820 |
| Control: phrasings randomly reassigned (mean of 20 runs) | | | 0.730 |
| Reference: an AI adds technical words at every search | 74.7% | 91.3% | 0.826 |

Placing phrasings was about as good as calling an AI at every search (0.820 vs. 0.826). No AI is called at search time.

### 4A.2 The sealed 400 queries (4 retrievers)

Queries written by Claude Opus 5.5 and Claude Sonnet 5.5, 200 each. Sealed, and opened only 1 time. Top-1 / top-5 / MRR.

| Retriever | No phrasings | Phrasings on all entries | Gain (MRR) |
|---|---|---|---|
| BM25 | 31.8% / 50.7% / 0.412 | 56.2% / 80.2% / 0.676 | +0.264 |
| Tuned BM25 (this study's settings; BM25 with 2 settings added) | 35.0% / 57.2% / 0.451 | 58.2% / 84.5% / 0.698 | +0.247 |
| multilingual-e5-small | 33.2% / 56.5% / 0.439 | 48.5% / 74.2% / 0.604 | +0.165 |
| ruri-v3-130m | 42.5% / 68.5% / 0.540 | 59.0% / 87.0% / 0.713 | +0.172 |
| Hybrid (BM25 + e5, half each) | 41.0% / 63.0% / 0.513 | 63.0% / 86.0% / 0.736 | +0.223 |
| Hybrid (BM25 + ruri, half each) | 39.5% / 68.5% / 0.523 | 68.0% / 90.2% / 0.781 | +0.259 |

There were 2 criteria written in advance, and both were met.

1. "BM25 + phrasings" is at least +0.03 above "ruri-v3 without phrasings" in MRR (result: +0.136).
2. With all 4 retrievers, the gain from phrasings is at least +0.05 (result: +0.165 to +0.264).

In every layer (5) and for every query writer (2), no combination went down. Queries by the same writer as the phrasings (Sonnet) did not gain especially more (BM25 gain: +0.268 on Opus's queries, +0.260 on Sonnet's queries).

### 4A.3 Speed and size

| Retriever | Time for 1 query | Index | Model |
|---|---|---|---|
| BM25 + phrasings | about 1.5 ms (CPU) | 21 MB | none |
| multilingual-e5-small | about 13 ms (CPU) | 39 MB | 471 MB |
| ruri-v3-130m | about 42 ms (CPU) | 52 MB | 529 MB |

With an embedding model, memory use was about 1.0 to 1.2 GB.

## 4B. Government FAQs (JaGovFaqs-22k, 22,794 entries)

Public data of questions and answers written by people, in pairs (CC BY 4.0). Documents are the answer texts; queries are 3,420 questions chosen with a seed (15% of the whole). The AI was shown only the answer texts and wrote 3 aliases for 1 entry (68,382 aliases). It was not shown the questions. The criteria were written before measuring, and it was measured only 1 time.

Top-1 / top-5 / MRR / nDCG@10.

| Retriever | No aliases | Aliases on all entries | Gain (MRR) |
|---|---|---|---|
| BM25 | 48.6% / 71.2% / 0.588 / 0.630 | 54.9% / 78.4% / 0.654 / 0.695 | +0.066 |
| ruri-v3-130m | 64.2% / 85.5% / 0.735 / 0.771 | 67.1% / 88.5% / 0.767 / 0.804 | +0.032 |
| Hybrid (BM25 + ruri, half each) | 57.6% / 80.0% / 0.676 / 0.717 | 63.6% / 85.7% / 0.735 / 0.772 | +0.058 |

There were 2 criteria written in advance, and both were met.

1. With BM25, the gain from aliases is at least +0.05, and at least +0.03 above the shuffled-alias control (mean of 20 runs, 0.539) (result: +0.066; difference from the control +0.115).
2. With both ruri and the hybrid, the gain is at least +0.02 (results: +0.032 and +0.058).

Randomly reassigned aliases were lower than no aliases (0.539 vs. 0.588). Aliases that do not fit do harm.

**Counting the size of the gap.** Of the content words of the questions, 56.2% appear in the text of the correct answer, and 31.5% appear in the correct answer's aliases. Words that appear only in the aliases (not in the answer text) are 4.5%. Questions and answers already share more than half of their words.

**The shorter the answer, the more it helps.** The BM25 gain was +0.102 for short answers (104 characters or fewer), +0.066 for medium ones, and +0.030 for long answers (216 characters or more). The fewer clues a document has, the more the aliases add.

In this FAQ, the hybrid (0.735) is lower than ruri alone (0.767). Adding half of the weaker BM25 drags it down. In the catalog it was the other way round.

**A note on the alias data.** The AI that wrote the aliases was never shown the questions, but some lines have an alias that is the same as the dataset's question. 3 lines are the same apart from surrounding whitespace and a final "？" or "。" (id 1075, 11699, 18772; they repeat the opening words of the answer or are common phrasings). If quote brackets (「」) and full-width/half-width differences are also ignored, 5 more lines (id 3023, 17614, 17621, 17622, 21342) are the same. Also, 3 lines have the full answer text inside an alias (id 4421, 8568, 15411; lines whose answer is only 1 word: 「振興基準」「回答」「回答文」). The data is kept as it is. Of these, 2 lines are among the test questions (3,420 questions): id 17622 and id 15411. With 17622 removed, the MRR of BM25 (with aliases) over 3,419 questions is 0.654; with 15411 also removed, over 3,418 questions, it is also 0.654, the same as the value over all questions (0.654).

## 5. Cost of building

What it took to write the phrasings for all 25,544 entries.

| Item | Value |
|---|---|
| AI calls | 320 (80 entries in 1 call) |
| Time taken | about 40 minutes (6 to 8 in parallel) |
| Input | about 6.87 million characters (about 3.33 million tokens) |
| Output | about 2.08 million characters (about 1.13 million tokens) |
| Estimated cost | about 18 dollars (list price; about 0.0007 dollars for 1 entry) |

Tokens are an estimate counted with another model's tokenizer. The preamble added to every call and what the model used for thinking are not included. In practice it ran within a subscription's allowance and used up the 5-hour window 1 time.

Adding 1 part costs 1 call that writes 3 phrasings.

## 6. What did not work

Before and after placing phrasings, several forms that use structure (units above the parts, grouping them by role or layer) were tried. None reached the set criteria, or when they did, the effect was small.

- **Fixing the query side with symbols**: picking nearby words of the catalog from the key words of the query and adding them. It was worse than the query alone (0.704 → 0.655). The helpful words are among the nearby words, but 3 words cannot be picked out of 1,000.
- **Guessing a role and passing score to the parts of that role**: learning roles from example queries. With all roles as candidates, the gain was around +0.02 and did not reach the criterion. Most of the gain seen until then was a bias towards roles that had example queries.
- **Passing phrasings through roles to parts that have none**: phrasings were removed from half of the parts, to see whether the phrasings of parts with the same role carry over. It met the criterion on paper, but it recovered less than 1 tenth, and it did not reproduce on the other half or with another writer.
- **Placing phrasings on the roles themselves**: on 341 unused queries, it was distinguishable from the random control (0.363 → 0.388). But it was equal to or slightly below simply copying those phrasings onto the parts' lines (0.395). What helped was the data, not the mechanism of going through roles.
- **The cross form**: multiplying the role score by the layer score, raising only the parts that match both. It reached neither the copied form nor the role-only form (0.389 vs. 0.394, 0.391). The layer can hardly be read from the words of the query (the correct layer is at rank 1 for 24 of 170 queries).

1 more finding: when phrasings are placed on only some parts, the parts without phrasings lose rank (−0.06 compared with not placing even 1 phrasing anywhere). Phrasings must be placed on all entries.

The extra gain specific to this search's settings (the weight of word rarity and a reverse weight from the summary) is also small. After placing phrasings, the difference from plain BM25 is +0.01 to 0.03.

## 7. Limitations

- **Not checked with queries written by people.** All queries were written by AI (Gemini, Claude Opus 5.5, Claude Sonnet 5.5). Queries written by people can be vaguer and shorter.
- **The writers of the queries and of the phrasings are from the same family.** The 400 queries were written by Claude Opus 5.5 and Claude Sonnet 5.5, and the phrasings by Claude Sonnet 5.5. Part of the result may come from their phrasing being similar.
- **The FAQ questions were written as pairs with the answers.** They were written by people, but by the same agency, together with the answer. That is different from a stranger searching in their own words.
- **The FAQ test questions use our own split.** It differs from the JMTEB retrieval split, so the numbers cannot be put directly next to those of other reports.
- **We cannot rule out that ruri-v3 saw this FAQ in training.** According to the distributor's description, JaGovFaqs is not in the fine-tuning data. But the pre-training data could not be checked, and the authors' dataset collection contains JaGovFaqs. If it was seen, ruri's values are inflated.
- **Only 2 small embedding models were compared** (multilingual-e5-small and ruri-v3-130m). No comparison with large models or re-ranking models.
- **Only 2 document collections were tried**: a catalog of software parts (whose text was generated by AI) and government FAQs. The gains differed greatly between the 2. How other kinds of documents behave is unknown.
- **Only 1 correct answer was counted.** Only the part from which the query was written counts as correct. When a similar, different part ranks higher, it is a miss.
- **The sealed 400 queries were chosen only from parts that have a role.** The breakdown by layer is skewed (the base layer has 9).
- **We cannot say that the structure helped.** What was confirmed is that the placed word data helps.

## 8. Related work

The sources were checked on the web on 2026-12-12. The numbers are the values given in each paper's abstract or public page; the contents of their tables were not checked.

The method of this report is not a new idea. Adding in advance, on the document side, "how people who look for this document would say it" has been studied since 2019. There is also work applying it to the retrieval of parts and tools. Here we separate what is the same as earlier work from what differs.

### 8.1 Expanding the document side: doc2query, docT5query, Doc2Query--

- **doc2query** (Nogueira, Yang, Lin, Cho, 2019, arXiv:1904.08375): trains a generator that predicts, from a document, "questions that this document would answer", and adds the predicted questions to the document before indexing. Training the generator needs question-document pairs (MS MARCO).
- **docTTTTTquery (docT5query)** (Nogueira, Lin, 2019, technical report): replaced the generator with T5 and improved greatly. It generates and adds dozens of questions for 1 document. Adding them to BM25 became a standard strong baseline.
- **Doc2Query--** (Gospodinov, MacAvaney, Macdonald, ECIR 2023, arXiv:2301.03266): generated questions include ones unrelated to the document (hallucinations), which hurt retrieval and enlarge the index. It reports that discarding weakly related questions raises effectiveness by up to 16% and makes the index 33% smaller.

**Relation to this report**: this report is in the same framework: phrasings are added on the document side, and at search time a term-matching search such as BM25 is used. The differences are:

- No generator was trained. Not 1 question-document pair was used; the AI just wrote them from an instruction.
- 3 lines for 1 entry (each at most 25 characters), which is few.
- No filtering that discards generated text was done. However, in the FAQ the control with phrasings reassigned to other entries went below no phrasings (0.539 vs. 0.588). This points the same way as Doc2Query--: phrasings that do not fit make retrieval worse.

### 8.2 Document expansion with LLMs, and retrieval of tools and parts

- **Re-Invoke** (Chen et al., Findings of EMNLP 2024, arXiv:2408.01875): for retrieving AI tools, when building the index, an LLM generates diverse queries for each tool description and they are added. At search time, an LLM extracts the intent from the user's query and ranks from several viewpoints. Without training, it reports relative gains in nDCG@5 of 20% for single tools and 39% for multiple tools on ToolE.
- **Tool-DE** (Lu et al., 2025, arXiv:2510.22670, ICLR 2026 poster): takes up the problem that tool descriptions are short and insufficient, and has an LLM (Qwen3-32B) write fields such as description, use cases, limitations and tags, which are added. It reports that retrieval improves with both BM25 and embedding models.
- **Doc2Query++** (Kuo, Chiu, Ma, Cheng, 2025, arXiv:2510.09557): has an LLM generate questions with attention to topic coverage, to expand documents. It also treats combination with embedding models.

**Relation to this report**: the closest are Re-Invoke and Tool-DE. That "adding phrasings written by an LLM to short descriptions of parts or tools improves retrieval" has already been shown. This report claims no novelty on that point.

What this report can add is limited to the following.

- **It measured, in Japanese, the gap between the words of a problem and the names of parts.** The literal-translation experiment (section 1) separated out that the gap is a difference of phrasing, not of language.
- **No LLM is called at search time.** Re-Invoke also interprets the query with an LLM at search time, but this report runs only term-matching search at search time (1.5 to 2 ms for 1 query, an index of around 20 MB).
- **With as few as 3 lines for 1 entry**, it beat a small embedding model for Japanese (without aliases) (catalog, 0.676 vs. 0.540).
- **It showed on 2 kinds of data that the effect changes with the kind of gap** (the catalog and the government FAQs; section 4).
- **The conditions were written before measuring, and sealed data was measured only 1 time** (section 3).

### 8.3 Difference from expanding the query side

- **HyDE** (Gao, Ma, Lin, Callan, ACL 2023, arXiv:2212.10496): for every query received, an LLM writes a hypothetical answer document, and that document is used for search.
- **query2doc** (Wang, Yang, Wei, EMNLP 2023, arXiv:2303.07678): for every query received, an LLM writes a hypothetical document, which is added to the query for search with BM25 or an embedding model.
- A 2025 survey (arXiv:2509.07794) summarises this line of work.

Methods that expand the query side **call an LLM at every search**. The method of this report **calls an LLM only 1 time, when building**, and not at search time. This report also compared a form in which an AI adds technical words at every search (section 1, 0.704 → 0.818 on the 150 queries of the tuning half). On the 150 queries of the final half, it was about as high as the form with phrasings placed (0.820) (4A.1). In cost and speed, calling only 1 time when building is the better side.

### 8.4 Japanese embedding models and evaluation data

- **Ruri** (Tsukagoshi, Sasano, 2024, arXiv:2409.07737, published in the Journal of Natural Language Processing): a general-purpose Japanese embedding model. ruri-v3-130m, used in this report, is 1 of the v3 models built on ModernBERT-Ja; according to the distributor's description, its JMTEB average is 76.55. No paper on v3 alone was found.
- **JMTEB** (Li, Ohagi, Ri, 2024, sbintuitions/JMTEB on Hugging Face): a collection of evaluations for Japanese embedding models. JaGovFaqs-22k consists of FAQs taken by hand from the websites of government agencies, and is included as a retrieval task pairing questions with answers (22,794 documents, test 3,420).

**Relation to this report**: the FAQ test questions of this report (3,420 questions) are the same size as the JMTEB test, but they were chosen with our own seed, so the split is not the same. They cannot be compared directly with the numbers reported on JMTEB. Nor can we rule out that ruri's training data included JaGovFaqs (section 7).

### 8.5 Summary: what can and cannot be claimed as new

| | Can it be claimed? |
|---|---|
| Adding phrasings with an LLM on the document side improves retrieval | **No** (the doc2query line, Re-Invoke, Tool-DE) |
| It helps the retrieval of parts and tools | **No** (Re-Invoke, Tool-DE) |
| On the gap between Japanese words of a problem and the names of parts, with 3 lines for 1 entry, no training and no LLM at search time, it beats a small embedding model | Yes (under this report's conditions) |
| The effect changes with the kind of gap (2 kinds of data) | Yes (under this report's conditions) |
| It is the result of writing the conditions before measuring and measuring sealed data only 1 time | Yes |

### References

- Nogueira, R., Yang, W., Lin, J., Cho, K. (2019). Document Expansion by Query Prediction. https://arxiv.org/abs/1904.08375
- Nogueira, R., Lin, J. (2019). From doc2query to docTTTTTquery. https://cs.uwaterloo.ca/~jimmylin/publications/Nogueira_Lin_2019_docTTTTTquery-v2.pdf
- Gospodinov, M., MacAvaney, S., Macdonald, C. (2023). Doc2Query--: When Less is More. ECIR 2023. https://arxiv.org/abs/2301.03266
- Chen, Y. et al. (2024). Re-Invoke: Tool Invocation Rewriting for Zero-Shot Tool Retrieval. Findings of EMNLP 2024. https://aclanthology.org/2024.findings-emnlp.270
- Lu, X. et al. (2025). Tools are under-documented: Simple Document Expansion Boosts Tool Retrieval. https://arxiv.org/abs/2510.22670
- Kuo, T.-L., Chiu, W.-N., Ma, W.-Y., Cheng, P.-J. (2025). Doc2Query++. https://arxiv.org/abs/2510.09557
- Gao, L., Ma, X., Lin, J., Callan, J. (2023). Precise Zero-Shot Dense Retrieval without Relevance Labels. ACL 2023. https://aclanthology.org/2023.acl-long.99
- Wang, L., Yang, N., Wei, F. (2023). Query2doc: Query Expansion with Large Language Models. EMNLP 2023. https://arxiv.org/abs/2303.07678
- Query Expansion in the Age of Pre-trained and Large Language Models: A Comprehensive Survey (2025). https://arxiv.org/abs/2509.07794
- Tsukagoshi, H., Sasano, R. (2024). Ruri: Japanese General Text Embeddings. https://arxiv.org/abs/2409.07737, model card https://huggingface.co/cl-nagoya/ruri-v3-130m
- Li, S., Ohagi, M., Ri, R. (2024). JMTEB: Japanese Massive Text Embedding Benchmark. https://huggingface.co/datasets/sbintuitions/JMTEB

## Appendix: where the records are

The experiment records (the definition documents written before measuring, the progress logs, the phrasings data, the sealed files, the measuring tools) are kept in a separate private repository.

Only the numeric result files and the aliases written for the government FAQs are in this repository.

- `results/confirm23.json` (the unused 150 queries, 4A.1)
- `results/confirm30.json` (the sealed 400 queries, 4A.2)
- `results/base29_*.json` (comparison of retrievers, queries of the tuning half)
- `results/faq33.json` (government FAQs, 4B)
- `data/jagovfaqs22k_aliases.jsonl` (aliases written for the government FAQs, 4B; description and attribution in `data/README.md`)

The government-FAQ measurement can be rebuilt from public data and this component only. The steps are in `reproduce/jagovfaqs/`.
