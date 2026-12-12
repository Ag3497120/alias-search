# data：JaGovFaqs-22k に書いた別名 / data: aliases written for JaGovFaqs-22k

## 日本語

### `jagovfaqs22k_aliases.jsonl`

報告の 4B 節（官公庁の FAQ）の数字を出すのに使った別名です。22,794 行、1 行に 1 つの JSON です。

```
{"id": 240, "aliases": ["見学って何時から入れる？", "江田島の見学 受付時間", "遅れたら見学できる？"]}
```

- `id`：Hugging Face の `matsuxr/JaGovFaqs-22k`、版 `a9fd35ae0f7d984cef7c054cfa6ae68bc7b5d354` の `data.jsonl` の行の番号（0 から）。
- `aliases`：その行の回答に付けた別名 3 つ（文字列）。
- 項目は `id` と `aliases` だけです。データの問い（Question）・回答（Answer）・機関の名前・URL は入っていません。
- 行の順は書いた順で、`id` の順ではありません。`id` は 0〜22,793 が 1 回ずつ出ます。
- SHA-256：`5243e46945449742cf7119eb78b8471dace67d0f36ef818cdd460225efcb5b47`

### 作り方

- 書き手は Claude Sonnet 5.5 です（`write_aliases.py` の既定のコマンド）。
- 指示の文は `alias_prompt_faq.txt` です。
- AI に見せたのは、各行の回答の文（前後の空白を除いたもの）の**先頭 400 字だけ**です。問いは一度も見せていません。機関の名前と URL も見せていません。
- 1 回に 80 件ずつ送りました。手順は `reproduce/jagovfaqs/` の `prepare` と `aliases` と同じです。
- 別名は回答の文から AI が書いた短い言い方です。回答の言い換えになっているものがあります。ごく短い回答（例：「回答」だけの行）では、回答の語がそのまま別名に入っていることがあります。

### 別名と、データの問い・回答が重なる行

別名を書く AI には問いを見せていませんが、別名がデータの問いと同じになった行と、回答の文がまるごと別名に入った行があります。データはそのままにしています。

- 別名がデータの問い（Question）と同じ行：前後の空白と文末の「？」「。」を除いて同じものが 3 行（id 1075、11699、18772）。回答の書き出しをそのまま繰り返したもの（1075、18772）か、よくある言い方（11699）です。かぎかっこ（「」）と全角・半角の違いも除くと、さらに 5 行（id 3023、17614、17621、17622、21342）が同じになります。
- 回答の文がまるごと別名に入っている行：3 行（id 4421、8568、15411）。どれも回答が 1 語だけの行です（「振興基準」「回答」「回答文」）。
- 試験の問い（3,420 問）に入っているのは id 17622 と id 15411 の 2 行です。17622 を除いた 3,419 問での BM25（別名あり）の MRR は 0.654、15411 も除いた 3,418 問でも 0.654 で、全問の値（0.654）と変わりません。

この別名で測るときは、`reproduce/jagovfaqs/README.md` の「報告の別名で測る」を見てください。

### 出典の表示とライセンス

- 元のデータ：JaGovFaqs-22k（https://huggingface.co/datasets/matsuxr/JaGovFaqs-22k）、CC BY 4.0。
- 元の文は、日本の官公庁の Web サイトの FAQ のページから取られたものです。行ごとの機関は、データの `copyright` 列に書かれています。元の文は、政府標準利用規約（第 2.0 版）に基づいて公開されたものです（データの説明による）。
- 変更したこと：回答の文から、AI で別名を書きました。元の問いと回答の文は、このファイルには入れていません。
- このファイル（別名のデータ）は、CC BY 4.0（https://creativecommons.org/licenses/by/4.0/ ）で配ります。使うときは、上の出典とあわせて表示してください（`LICENSE-docs.md`）。

## English

### `jagovfaqs22k_aliases.jsonl`

The aliases used to produce the numbers in section 4B of the report (government FAQs). 22,794 lines: 1 line = 1 JSON object.

```
{"id": 240, "aliases": ["見学って何時から入れる？", "江田島の見学 受付時間", "遅れたら見学できる？"]}
```

- `id`: the row number (from 0) in `data.jsonl` of `matsuxr/JaGovFaqs-22k` on Hugging Face, revision `a9fd35ae0f7d984cef7c054cfa6ae68bc7b5d354`.
- `aliases`: the 3 aliases (strings) written for that row's answer.
- The only fields are `id` and `aliases`. The dataset's question (Question), answer (Answer), agency name and URL are not included.
- Lines are in the order they were written, not in `id` order. Each `id` from 0 to 22,793 appears 1 time.
- SHA-256: `5243e46945449742cf7119eb78b8471dace67d0f36ef818cdd460225efcb5b47`

### How it was made

- The writer is Claude Sonnet 5.5 (the default command of `write_aliases.py`).
- The prompt is `alias_prompt_faq.txt`.
- The AI was shown **only the first 400 characters** of each row's answer text (surrounding whitespace stripped). It was never shown the questions, nor the agency names or URLs.
- Rows were sent 80 in 1 call. The steps are the same as `prepare` and `aliases` in `reproduce/jagovfaqs/`.
- The aliases are short phrasings written by the AI from the answer text. Some are paraphrases of the answer. For very short answers (for example a row whose answer is only 「回答」), the answer's word may appear in an alias as it is.

### Rows where an alias overlaps the dataset's question or answer

The AI that wrote the aliases was never shown the questions, but there are rows where an alias is the same as the dataset's question, and rows where the full answer text is inside an alias. The data is kept as it is.

- Rows with an alias the same as the dataset's question (Question): 3 rows are the same apart from surrounding whitespace and a final "？" or "。" (id 1075, 11699, 18772). They repeat the opening words of the answer (1075, 18772) or are a common phrasing (11699). If quote brackets (「」) and full-width/half-width differences are also ignored, 5 more rows (id 3023, 17614, 17621, 17622, 21342) are the same.
- Rows with the full answer text inside an alias: 3 rows (id 4421, 8568, 15411). In all of them the answer is only 1 word (「振興基準」「回答」「回答文」).
- Of these, 2 rows are among the test questions (3,420 questions): id 17622 and id 15411. With 17622 removed, the MRR of BM25 (with aliases) over 3,419 questions is 0.654; with 15411 also removed, over 3,418 questions, it is also 0.654, the same as the value over all questions (0.654).

To measure with these aliases, see "Measuring with the report's aliases" in `reproduce/jagovfaqs/README.md`.

### Attribution and license

- Source data: JaGovFaqs-22k (https://huggingface.co/datasets/matsuxr/JaGovFaqs-22k), CC BY 4.0.
- The source texts were taken from FAQ pages on the websites of Japanese government agencies. The agency of each row is given in the dataset's `copyright` column. The source texts were published under the Government of Japan Standard Terms of Use (version 2.0) (according to the dataset's description).
- Changes made: aliases were written with an AI from the answer texts. The original questions and answer texts are not included in this file.
- This file (the alias data) is distributed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/ ). When you use it, show the attribution above as well (`LICENSE-docs.md`).
