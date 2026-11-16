#!/usr/bin/env python3
"""Read Kindle Vocabulary Builder words and quotations from a SQLite DB."""

import argparse
import csv
import json
import sqlite3
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote


REQUIRED = {
    "WORDS": {"id", "word", "stem", "lang", "timestamp"},
    "LOOKUPS": {"id", "word_key", "book_key", "usage", "timestamp"},
    "BOOK_INFO": {"id", "title", "authors"},
}


def normalized(value):
    return " ".join(unicodedata.normalize("NFC", value or "").split())


def read_database(path):
    db_uri = "file:" + quote(str(path.resolve()), safe="/") + "?mode=ro"
    with sqlite3.connect(db_uri, uri=True) as connection:
        connection.row_factory = sqlite3.Row
        for table, expected in REQUIRED.items():
            columns = {row[1] for row in connection.execute(f'PRAGMA table_info("{table}")')}
            if not expected.issubset(columns):
                missing = ", ".join(sorted(expected - columns))
                raise ValueError(f"Unsupported Kindle schema: {table} missing {missing}")

        rows = connection.execute(
            """
            SELECT w.id AS word_id, w.word, w.stem, w.lang,
                   w.timestamp AS word_time,
                   l.id AS lookup_id, l.usage, l.timestamp AS lookup_time,
                   b.title AS book_title, b.authors AS book_authors
              FROM WORDS AS w
              LEFT JOIN LOOKUPS AS l ON l.word_key = w.id
              LEFT JOIN BOOK_INFO AS b ON b.id = l.book_key
             ORDER BY w.word COLLATE NOCASE, l.timestamp DESC
            """
        ).fetchall()

    words = {}
    seen_lookups = {}
    for row in rows:
        if not normalized(row["lang"]).lower().startswith("en"):
            continue
        word = normalized(row["word"])
        if not word:
            continue
        key = word.casefold()
        if key not in words:
            words[key] = {
                "word": word,
                "stem": normalized(row["stem"]),
                "source_ids": [],
                "lookups": [],
            }
            seen_lookups[key] = set()
        item = words[key]
        if row["word_id"] not in item["source_ids"]:
            item["source_ids"].append(row["word_id"])
        if row["lookup_id"] is None:
            continue
        usage = normalized(row["usage"])
        title = normalized(row["book_title"])
        dedupe_key = (usage.casefold(), title.casefold())
        if dedupe_key in seen_lookups[key]:
            continue
        seen_lookups[key].add(dedupe_key)
        item["lookups"].append(
            {
                "usage": usage,
                "book_title": title,
                "book_authors": normalized(row["book_authors"]),
                "timestamp_ms": row["lookup_time"],
                "source_id": row["lookup_id"],
            }
        )

    items = list(words.values())
    return {
        "summary": {
            "english_words": len(items),
            "unique_lookups": sum(len(item["lookups"]) for item in items),
            "words_without_lookups": sum(not item["lookups"] for item in items),
        },
        "words": items,
    }


def merge_kmate(result, path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        expected = {"Word", "Usage", "Definition", "Frequency", "Status", "Date"}
        if not expected.issubset(reader.fieldnames or []):
            missing = ", ".join(sorted(expected - set(reader.fieldnames or [])))
            raise ValueError(f"Unsupported Kmate CSV: missing {missing}")
        csv_rows = list(reader)

    db_keys = {normalized(item["word"]).casefold() for item in result["words"]}
    by_key = {normalized(item["word"]).casefold(): item for item in result["words"]}
    csv_keys = set()
    for row in csv_rows:
        word = normalized(row["Word"])
        if not word:
            continue
        key = word.casefold()
        csv_keys.add(key)
        if key not in by_key:
            by_key[key] = {
                "word": word,
                "stem": "",
                "source_ids": [],
                "lookups": [],
            }
        by_key[key].setdefault("kmate_rows", []).append(
            {
                "usage": normalized(row["Usage"]),
                "definition": row["Definition"].strip(),
                "frequency": row["Frequency"].strip(),
                "status": row["Status"].strip(),
                "date": row["Date"].strip(),
            }
        )

    result["words"] = [by_key[key] for key in sorted(by_key)]
    result["summary"].update(
        {
            "kmate_rows": len(csv_rows),
            "kmate_words": len(csv_keys),
            "in_both_sources": len(db_keys & csv_keys),
            "only_in_db": len(db_keys - csv_keys),
            "only_in_kmate": len(csv_keys - db_keys),
            "union_words": len(by_key),
        }
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--kmate-csv", type=Path, help="merge a Kmate historical CSV export")
    parser.add_argument("--output", type=Path, help="write extracted JSON here")
    args = parser.parse_args()
    try:
        result = read_database(args.database)
        if args.kmate_csv:
            result = merge_kmate(result, args.kmate_csv)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.error(str(error))
    if args.output:
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(result["summary"], ensure_ascii=False))
    else:
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        print()


if __name__ == "__main__":
    main()
