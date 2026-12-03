---
name: anki-english-words
description: Use when the user sends words or phrases one per line, including a bare list in an established Anki workflow, to add illustrated English vocabulary notes to Self_Eng_HW with translations, examples, pronunciation, and mnemonics. Do not use for ordinary translation questions or reviews.
---

# English vocabulary in Anki

When the user sends English words or phrases on separate lines in an established Anki word-adding workflow, treat the bare list as a request to create the notes and images. A line may include a Russian translation or context that fixes the intended sense. Preserve that sense. Complete the batch without a separate confirmation.

## Collection convention

Use the available Anki connection and image generation capability. If either is unavailable, explain what is missing and leave the affected notes uncreated; do not claim they were added. Check the current deck and note type before writing, because the collection may change. As of November 2026, the target deck is `Self_Eng_HW`; vocabulary notes use `Basic (and reversed card)_` with `Front` and `Back`. Its templates create two cards. `Front` appears as the English question, and `Back` appears as the Russian question in the reverse card. Put the illustration in `Back` only. Grammar notes in the deck may use a different type and do not define the vocabulary format.

Match the existing vocabulary style:

- `Front`: `word (/IPA/, русская подсказка произношения)<br>Short natural example sentence.`
- `Back`: `основной перевод<br><br>Краткая мнемоника` followed by `<div style="text-align:center;margin-top:10px"><img src="UNIQUE_FILENAME" style="max-width:320px;width:100%"></div>`.

The Russian pronunciation hint is approximate and marks the stressed syllable with a capital letter, as in `илЭкшн`. Use a reliable dictionary when the pronunciation or sense is uncertain; do not invent IPA. The example must use the exact meaning being taught. Prefer one clear meaning per note. A mnemonic can use genuine word parts, a familiar cognate, or a vivid sound association; label an invented association as a memory aid rather than an etymology. Keep it short enough to read during review.

## Batch workflow

1. Parse each nonempty line as one item. Search existing Anki notes for the same English headword or phrase, then inspect likely matches in `Self_Eng_HW` before creating anything. If the same sense already exists, skip it and report the existing note. A different sense may need its own note. Resolve a genuinely ambiguous sense with the user only for the affected item; continue independent items.
2. Prepare the translation, pronunciation, example, and mnemonic. Check that they agree with one another. Preserve an explicit translation or example supplied by the user unless it is clearly wrong; flag that discrepancy before saving the affected item.
3. Generate one mnemonic illustration per new note with the available image generation capability. Depict the selected meaning or example, incorporating the mnemonic when it makes the scene clearer. Omit all words, letters, captions, signs, logos, and watermarks; the target English word must never appear in the image because `Back` is shown on the reverse card's question side. Inspect each result for correct meaning, misleading details, and accidental text. Regenerate a failed image when feasible. If no suitable image can be produced, leave that item uncreated and report it so the user's requested card is not silently incomplete.
4. Give each image a unique, stable media filename that will not replace an existing file, upload it to Anki media, and create the note in `Self_Eng_HW` with the established note type. Escape user-supplied text for HTML, preserving only intended formatting. Check duplicate handling before retrying a failed write.
5. Read back each created note. Verify the fields, two card IDs, and image reference. Report created and skipped items and any unresolved failures. Do not run AnkiWeb sync unless the user requests it.

The earlier batch used OpenRouter's `gemini-3.1-flash-lite-image`, but those scripts were temporary. Use the available image generation tool by default. If the user specifically requests the earlier OpenRouter model, check its current availability and cost before using the existing project credential; never display or copy the credential into notes or logs.
