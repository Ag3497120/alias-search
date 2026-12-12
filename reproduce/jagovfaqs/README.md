# JaGovFaqs-22k での測定を作り直す / Rebuilding the JaGovFaqs-22k measurement

## 日本語

報告の 4B 節（官公庁の FAQ）の数字を、公開のデータとこの部品だけで作り直す手順です。
報告の数字は、この手順で出したものです。

### 使うデータ

- Hugging Face の `matsuxr/JaGovFaqs-22k`、版 `a9fd35ae0f7d984cef7c054cfa6ae68bc7b5d354` の `data.jsonl`（22,794 行）
- `data.jsonl` の SHA-256 は `6c0b62f05ebac1c6130612f61d5d7d461ea75a276ecd04bb276b775043b2a4ca` です。違うときは `run.py` が注意を出します。
- ライセンスは CC BY 4.0 です（下の「出典の表示」）。

### 必要なもの

- この部品の `requirements.txt` にあるもの
- ダウンロードに `huggingface_hub`（`pip install huggingface_hub`）。同じ版の `data.jsonl` が手元にあれば `--data-dir` で渡せて、要りません。
- 別名を書くときだけ、AI を呼ぶコマンド（既定は `claude`）

### 手順

すべて、このフォルダーの `run.py` で行います。作ったファイルは `work/` に入ります（`--work` で替えられます）。

1. データを取り、文書と問いを書き出す

```
python3 run.py prepare
```

- 文書 ＝ 回答（Answer）の文。前後の空白を除くだけです。番号は `data.jsonl` の行の順（0 から）。`work/docs.jsonl` に `{"id", "text"}` で書きます。
- 別名を書く AI に見せる文 ＝ 同じ文の先頭 400 字だけ。`work/docs_for_alias.jsonl` に書きます。問い・機関の名前・URL は見せません。
- 試験の問い ＝ `numpy.random.default_rng(3301).permutation(22794)[:3420]` で選んだ 3,420 行の Question（前後の空白を除く）。行は `data.jsonl` の順に並べ直します。正解は同じ行の回答です。`work/queries.jsonl` に書きます。
- この分け方は JMTEB の検索用の分け方とは違います。ほかの報告の数字とは直接は並べられません。

2. 別名を書く

```
python3 run.py aliases
```

- `write_aliases.py --prompt alias_prompt_faq.txt` を呼びます。1 回 80 件、8 つ並行、全部で 285 回の呼び出しです。報告では約 24 分かかりました。
- 書き手は報告では Claude Sonnet 5.5 でした（既定のコマンド）。
- `--dry-run` を付けると、最初の 1 回分の指示の大きさを出して終わります。何も呼びません。
- 途中で止まっても、同じコマンドで続きから書きます。

3. 測る

```
python3 run.py evaluate
```

`evaluate.py` で、BM25 の別名なしと別名ありの、上位 1 件・上位 5 件・MRR を出します。

### 報告の別名で測る（別名を書かずに）

報告の数字に使った別名は、このリポジトリの `data/jagovfaqs22k_aliases.jsonl` に入っています（説明は `data/README.md`）。
手順 2 を飛ばして、手順 1 のあとにこう測れます。AI は呼びません。

```
python3 run.py evaluate --aliases ../../data/jagovfaqs22k_aliases.jsonl
```

同じ版のデータと同じ辞書なら、報告と同じ値（別名なし 48.6% / 71.2% / 0.588、別名あり 54.9% / 78.4% / 0.654）になるはずです。
リポジトリの `README.md` に書いた環境で、この値になることを確かめました（2026-12-12）。

### 数字が少し違うこと

手順 2 で別名を書き直したときの話です。別名を書く AI は、同じ指示でも毎回同じ答えを返しません。書き直すと別名が変わるので、別名ありの数字は報告と少し違います。
別名なしの数字は、同じ版のデータと同じ辞書なら同じになるはずです（報告では上位 1 件 48.6%、上位 5 件 71.2%、MRR 0.588）。
辞書が違うと単語の切り方が変わり、数字も変わります。

報告の値（別名あり）は、上位 1 件 54.9%、上位 5 件 78.4%、MRR 0.654 です。

### ほかに測ったもの（任意）

報告では、次も測りました。この手順の `run.py` には入っていません。

- **付け替えた対照**：別名の組を、全文書の間ででたらめに付け替えて BM25 で測る。20 回の平均（種は 33000 ＋回の番号、`numpy.random.default_rng(33000 + i).permutation(22794)`）。報告の値は MRR 0.539。
- **ruri-v3-130m**：`sentence-transformers` で `cl-nagoya/ruri-v3-130m` を使う。前置きは問いに `検索クエリ: `、文書に `検索文書: `。512 トークンまで。別名は文書の文の後ろに改行でつなげる。正規化したベクトルの内積（コサイン）で順位を付ける。
- **混ぜた形**：BM25 と ruri の点を、問いごとに最小 0・最大 1 にそろえて、半分ずつ足す。
- **nDCG@10**：正解は 1 件なので、順位 r が 10 以内なら 1/log2(1+r)、それ以外は 0 の平均。

順位はどれも「正解より点が真に高い文書の数 ＋ 1」です。

### 出典の表示

- データ：JaGovFaqs-22k（Hugging Face `matsuxr/JaGovFaqs-22k`）、CC BY 4.0。
- 元の著作権者：データの `copyright` 列に書かれた日本の官公庁。元の文は政府標準利用規約（第 2.0 版）に基づいて公開されたものです（データの説明による）。

この手順で作ったファイル（`work/` の中）は、データから作ったものです。人に渡すときは、上の出典を付けてください。

報告で使った別名（22,794 行、`data/jagovfaqs22k_aliases.jsonl`）も JaGovFaqs-22k から作ったものです。出典の表示は `data/README.md` に書きました。

## English

The steps to rebuild the numbers of section 4B of the report (government FAQs) from public data and this component only.
The report's numbers were produced with these steps.

### Data used

- `data.jsonl` (22,794 rows) of `matsuxr/JaGovFaqs-22k` on Hugging Face, revision `a9fd35ae0f7d984cef7c054cfa6ae68bc7b5d354`
- The SHA-256 of `data.jsonl` is `6c0b62f05ebac1c6130612f61d5d7d461ea75a276ecd04bb276b775043b2a4ca`. If it differs, `run.py` prints a warning.
- The license is CC BY 4.0 (see "Attribution" below).

### Requirements

- What is in this component's `requirements.txt`
- `huggingface_hub` for the download (`pip install huggingface_hub`). If you already have `data.jsonl` of the same revision, pass it with `--data-dir` and this is not needed.
- Only for writing aliases: a command that calls the AI (default `claude`)

### Steps

Everything is done with `run.py` in this folder. The files it makes go into `work/` (change with `--work`).

1. Get the data and write out the documents and questions

```
python3 run.py prepare
```

- Documents = the answer (Answer) texts, with surrounding whitespace stripped and nothing else. The numbers follow the row order of `data.jsonl` (from 0). Written to `work/docs.jsonl` as `{"id", "text"}`.
- Text shown to the AI that writes aliases = only the first 400 characters of the same text. Written to `work/docs_for_alias.jsonl`. Questions, agency names and URLs are not shown.
- Test questions = the Question (surrounding whitespace stripped) of the 3,420 rows chosen by `numpy.random.default_rng(3301).permutation(22794)[:3420]`. The rows are put back into `data.jsonl` order. The correct answer is the answer of the same row. Written to `work/queries.jsonl`.
- This split differs from the JMTEB retrieval split. The numbers cannot be put directly next to those of other reports.

2. Write the aliases

```
python3 run.py aliases
```

- Calls `write_aliases.py --prompt alias_prompt_faq.txt`. 80 rows in 1 call, 8 in parallel, 285 calls in all. In the report it took about 24 minutes.
- In the report the writer was Claude Sonnet 5.5 (the default command).
- With `--dry-run`, it prints the size of the prompt for 1 call (the first) and stops. It calls nothing.
- If it stops midway, the same command continues writing from where it stopped.

3. Measure

```
python3 run.py evaluate
```

`evaluate.py` prints top-1, top-5 and MRR of BM25 without and with aliases.

### Measuring with the report's aliases (without writing aliases)

The aliases used for the report's numbers are in `data/jagovfaqs22k_aliases.jsonl` in this repository (described in `data/README.md`).
Skip step 2 and, after step 1, measure like this. No AI is called.

```
python3 run.py evaluate --aliases ../../data/jagovfaqs22k_aliases.jsonl
```

With the same revision of the data and the same dictionary, you should get the same values as the report (without aliases 48.6% / 71.2% / 0.588, with aliases 54.9% / 78.4% / 0.654).
We checked that these values come out in the environment given in the repository's `README.md` (2026-12-12).

### Why the numbers can differ slightly

This is about rewriting the aliases in step 2. The AI that writes aliases does not return the same answer every time, even with the same prompt. Rewriting changes the aliases, so the numbers with aliases differ slightly from the report.
The numbers without aliases should be the same with the same revision of the data and the same dictionary (in the report: top-1 48.6%, top-5 71.2%, MRR 0.588).
A different dictionary cuts words differently, and the numbers change.

The report's values (with aliases) are top-1 54.9%, top-5 78.4%, MRR 0.654.

### Other measurements (optional)

The report also measured the following. They are not in this recipe's `run.py`.

- **Shuffled-alias control**: randomly reassign the sets of aliases among all documents and measure with BM25. Mean of 20 runs (seed 33000 + the run number, `numpy.random.default_rng(33000 + i).permutation(22794)`). The report's value is MRR 0.539.
- **ruri-v3-130m**: use `cl-nagoya/ruri-v3-130m` with `sentence-transformers`. Prefixes: `検索クエリ: ` for questions and `検索文書: ` for documents. Up to 512 tokens. Aliases are joined after the document text with line breaks. Rank by the inner product (cosine) of normalised vectors.
- **Hybrid**: scale the BM25 and ruri scores of each question to minimum 0 and maximum 1, and add them half each.
- **nDCG@10**: there is only 1 correct answer, so it is the mean of 1/log2(1+r) when the rank r is within 10, and 0 otherwise.

In every case, rank = "the number of documents whose score is strictly higher than the correct one + 1".

### Attribution

- Data: JaGovFaqs-22k (Hugging Face `matsuxr/JaGovFaqs-22k`), CC BY 4.0.
- Original copyright holders: the Japanese government agencies given in the dataset's `copyright` column. The source texts were published under the Government of Japan Standard Terms of Use (version 2.0) (according to the dataset's description).

The files made by these steps (in `work/`) are derived from the data. When you pass them to others, include the attribution above.

The aliases used in the report (22,794 lines, `data/jagovfaqs22k_aliases.jsonl`) are also derived from JaGovFaqs-22k. The attribution is in `data/README.md`.
