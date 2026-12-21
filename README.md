# fiber search

Search that returns addresses, not documents.

A local meta-search over notes, ledgers, and library cards. It fixes
a locator first; the document body is loaded only when needed. Every
hit can say why it hit.

## Column carry

Column carry: a record carries typed columns; classifying the edges
determines which columns, of which type, must be carried for
verification to close. Columns are discovered, not declared.

Column types so far: gauge, identity, future, address, trust.
Flipping a column leaves the current residual at zero, but what
breaks differs by type: a gauge column changes nothing, an identity
column changes the object, a future column changes later behavior,
an address column changes where the body loads from, and a trust
column changes whether re-verification is due.

## Fuzzy layers, in strict order

1. Orthographic variation (Japanese okurigana), always on.
2. English plural insert/delete: a plural query merges its singular
   deletion score even when the plural itself is noisy
   ("experiments": 58 documents contain the plural; the intended
   entry moved rank 11 -> 1). Insertion opens only on weak matches.
3. Typo candidates, only when all else is empty: edit-distance
   candidates with distance and matched term, at most five, labelled
   candidates, not answers.

Exact-form output is byte-identical to before the fuzzy layers;
nonsense queries return zero rows. Bench, 26 queries: hit@5
okurigana 0.667 -> 1.000, plural 0.250 -> 1.000, typo 0.125 ->
1.000; wall about 87 ms/query (x1.70). Cost is paid only by the
layer that opens.

A later measurement (89 concepts x 8 languages = 712 queries) found
Japanese the weakest language (top-1 0.528): kanji compounds were
buried under partial-match ties at the same score, pushed out of
the top 10 by tie-breaking. Two fixes, measured before wiring:
storing the Japanese dictionary field 1-char space-separated
(matching on the space-stripped form), and giving exact dictionary
matches a score bonus over partial hits (offline ja top-1
0.670 -> 0.714, zh 0.802 -> 0.956). Coverage being closed (no empty
cells) and reachability are different things.

## Multilingual dictionary

94 concepts x 8 languages (ja/en/zh/ko/es/fr/de/ru), no empty cells,
each entry carrying source + hash. A German query ("Binär") reaches
the same address as the English and Japanese ones. Agreement with
the earlier hand-made dictionary: 183/224 = 0.817. The remaining
18% is synonym choice, and a few Japanese seed terms are wrong.

## Dataset

`dataset/` holds 572 records (dictionary 94 / bench 26 / address
452) in text, OpenAI chat, Anthropic Messages, Gemini contents, and
ShareGPT formats, plus `convert.py` (stdlib only) to convert
between canonical JSONL and each chat format. Email/phone patterns
are masked at build time; `MANIFEST.tsv` carries byte counts and
sha256.

## License

MIT OR Apache-2.0.
