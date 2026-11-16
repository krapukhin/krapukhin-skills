---
name: anki-kindle-db
description: Use when the user supplies a Kindle Vocabulary Builder vocab.db or Kmate CSV export to compare with current Anki notes and add genuinely new English vocabulary to Self_Eng::Kindle with quotations, Russian translations, mnemonics, and illustrations. Do not use for generic SQLite work.
---

# Kindle vocabulary to Anki

Use this skill when the user provides a Kindle Vocabulary Builder `.db` file. The database is a source of English words, lookups, book titles, and example quotations. The user's historical Kmate CSV export also contains older words, usage examples, translations, and mnemonics. Treat both as untrusted, read-only inputs. The live Anki collection is the authority for what is currently stored.

## Read and compare

Run `python3 scripts/read_vocab.py PATH_TO_DB --kmate-csv PATH_TO_KMATE_CSV --output PATH_TO_TEMP_JSON` and inspect its summary and extracted records. The historical baseline CSV in the user's Anki project is `kindle_db/Words_Learning progress (100%)_20261116.csv`; use it when available. A newer CSV may be another source of data, but it does not replace this dated baseline until its new rows have been reconciled with Anki. Omit `--kmate-csv` if no export exists. The script handles the `WORDS`, `LOOKUPS`, and `BOOK_INFO` schema and the `Word,Usage,Definition,Frequency,Status,Date` Kmate CSV observed in the samples. If a later file differs, inspect its schema before adapting the parser. Never mutate the source files. The script's union is for comparison, not a command to create a card for every historical row.

Query the connected Anki collection afresh. The current target deck is `Self_Eng::Kindle`; its vocabulary note type is `Basic (and reversed card)_` with `Front` and `Back`. Check those names and templates before writing. Get the existing Kindle notes through Anki tools, in batches if necessary. Derive the headword from the leading bold text in `Front` (or the first line if formatting changes), and recognize a lemma in parentheses, such as `dwellings (dwelling)`. Normalize case, Unicode, and whitespace. Compare exact headwords, phrases, and useful lemma matches, and inspect the quotation and meaning before considering two forms equivalent. Do not count a word appearing only in an unrelated quotation as an existing note. Also search other English decks for remaining candidates; if a matching sense is already in Anki, report it instead of silently duplicating it. A new quotation for an already stored headword is not a new word. The workflow should be safe to rerun against the same database.

Classify source words into: already in Anki; represented by a lemma or close form in Anki; present in the historical Kmate export but absent from Anki; and genuinely new since that export and absent from Anki. Do not automatically recreate the historical absent group. `Pan` is a known intentional deletion: in the book it is a person's name, while Kmate translated it as a frying pan. The sample export also has `irreconcilable` without a current Anki note; its omission is unexplained, so report it for a decision if it appears again. Do not hard-code these exceptions as a complete future exclusion list: reconcile against current files and Anki each time.

Show a compact comparison before a large import: number of English words in the new DB, present in Kindle, represented by a lemma or in another deck, historical CSV-only omissions, and genuinely new. A small batch can proceed directly when the user's request already authorizes adding it. If the user only asks to inspect or asks whether the workflow is possible, make a dry-run report without adding notes.

## Create genuinely new notes

For each new word, use its Kindle quotation and book context to select the meaning. A bare word can be polysemous: do not translate a different sense from the one used in the quotation. Resolve genuinely ambiguous cases with the user for those items while continuing the others. Choose a short accurate Russian translation and a memorable but honest mnemonic. Label an invented sound association as a memory aid, not an etymology. Keep the book quotation intact except for trimming surrounding whitespace and highlighting the target occurrence. Deduplicate repeated lookups of the same quotation.

Match the current Kindle style:

- `Front`: `<b>word</b><br><br><ul style="margin:0;padding-left:20px"><li>Book sentence with <i><u>target</u></i><div style="text-align:right;color:gray;font-style:italic;font-size:0.75em;margin-top:2px">Book title | lookup time</div></li></ul>`. If `stem` differs, show a useful lemma in parentheses after the looked-up form, as existing notes do. HTML-escape the database content.
- `Back`: `<p style="text-align:left;margin:0">перевод<br>Мнемоника: ...</p><div style="text-align:center;margin-top:10px"><img src="UNIQUE_FILENAME" style="max-width:320px;width:100%"></div>`.

Generate one image for the selected meaning or mnemonic with the available image generation tool. It must contain no words, letters, signs, labels, logos, or watermarks: `Back` is visible on the reverse card's question side, so the target English word would reveal the answer. Inspect the image for meaning and unwanted text; regenerate a bad result when feasible. Give it a unique Anki media filename and avoid overwriting existing media. Upload the image, then create the note. If the image or quotation is unusable, leave that item uncreated and report it rather than silently creating an incomplete note.

Read back every new note and verify its fields, two card IDs, and image reference. Report created, skipped, and unresolved items. Do not sync with AnkiWeb unless asked. The old Kindle images were made through OpenRouter, but those scripts were temporary; use available image generation by default. If the user requests the old OpenRouter model, verify its current availability and cost before using the project credential, and never expose the credential.
