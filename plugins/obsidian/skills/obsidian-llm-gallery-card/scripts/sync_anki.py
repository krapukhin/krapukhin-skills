#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["beautifulsoup4>=4.12,<5", "markdown-it-py==4.2.0", "PyYAML>=6,<7"]
# ///
"""Read-only gallery/Anki plan by default; --apply TITLE adds only approved notes."""

import argparse
import base64
import hashlib
from html import escape
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
import yaml

sys.dont_write_bytecode = True
from fetch_gallery import GALLERY, download, emit, full_image
from fetch_model import normalized

DECK = "llm-models"
MODEL = "KaTeX and Markdown Basic"
ENDPOINT = "http://127.0.0.1:8765"
WIKILINK = re.compile(r"(!?)\[\[([^\[\]\n]+)\]\]")
FRONTMATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)


def api(action, **params):
    body = json.dumps({"action": action, "version": 6, "params": params}).encode()
    request = Request(ENDPOINT, body, {"Content-Type": "application/json"})
    with urlopen(request, timeout=15) as response:
        data = json.load(response)
    if data["error"] is not None:
        raise ValueError(f"AnkiConnect {action}: {data['error']}")
    return data["result"]


def existing_anki(deck=DECK):
    if deck not in api("deckNames"):
        raise ValueError(f"Anki deck not found: {deck}")
    if api("modelFieldNames", modelName=MODEL) != ["Front", "Back"]:
        raise ValueError(f"Unexpected fields for {MODEL}")
    # Encode the quoted Anki search term without letting a deck name change the query.
    ids = api("findNotes", query="deck:" + json.dumps(deck, ensure_ascii=False))
    result = {}
    for i in range(0, len(ids), 100):
        for note in api("notesInfo", notes=ids[i:i + 100]):
            front = note["fields"].get("Front", {}).get("value", "")
            soup = BeautifulSoup(front, "html.parser")
            heading = soup.find("h1")
            if heading is not None:
                title = heading.get_text(" ", strip=True)
            else:
                match = re.search(r"(?m)^#\s+(.+)$", soup.get_text("\n"))
                if not match:
                    continue
                title = match[1]
            result.setdefault(normalized(title), []).append(note["noteId"])
    return result


def vault_cards(directory):
    result = {}
    for path in sorted(directory.glob("*.md")):
        content = path.read_text(encoding="utf-8-sig")
        front = FRONTMATTER.match(content)
        if not front:
            continue
        meta = yaml.safe_load(front[1])
        if not isinstance(meta, dict) or meta.get("type") != "model-card":
            continue
        title = meta.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"Model card has no valid title: {path.name}")
        key = normalized(title)
        if key in result:
            raise ValueError(f"Duplicate Obsidian model title: {title}")
        result[key] = (title, path, content[front.end():])
    return result


def render_for_anki(title, path, markdown, deck=DECK):
    media = {}
    parser = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])

    def image_html(source, alt):
        parts = urlsplit(source)
        if parts.scheme or parts.netloc:
            data = download(full_image(source))
            suffix = Path(parts.path).suffix.lower()
        else:
            dest = (path.parent / unquote(parts.path)).resolve()
            if not dest.is_relative_to((path.parent / "attachments").resolve()):
                raise ValueError(f"Image must be in attachments/: {source}")
            data = dest.read_bytes()
            suffix = dest.suffix.lower()
        valid = ((suffix == ".webp" and data.startswith(b"RIFF") and data[8:12] == b"WEBP"
                  and len(data) == int.from_bytes(data[4:8], "little") + 8)
                 or (suffix == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n")
                     and data.endswith(b"IEND\xaeB`\x82"))
                 or (suffix in (".jpg", ".jpeg") and data.startswith(b"\xff\xd8\xff")
                     and data.endswith(b"\xff\xd9")))
        if not valid:
            raise ValueError(f"Invalid or unsupported image: {source}")
        # AnkiConnect lowercases media filenames on upload; use the same name in <img>.
        stem = re.sub(r"[^a-z0-9_.]+", "_", title.casefold()).strip("_.")[:100]
        filename = f"llm_gallery_{stem}_{hashlib.sha256(data).hexdigest()[:16]}{suffix}"
        media[filename] = data
        return f'<img src="{escape(filename)}" alt="{escape(alt)}">'

    def wiki_rule(state, silent):
        match = WIKILINK.match(state.src, state.pos, state.posMax)
        if not match:
            return False
        if not silent:
            token = state.push("wiki_embed" if match[1] else "wiki_link", "", 0)
            token.content = match[2]
        state.pos = match.end()
        return True

    def wiki_html(tokens, idx, *_):
        token = tokens[idx]
        target, separator, label = token.content.partition("|")
        if token.type == "wiki_embed":
            return image_html(quote(target, safe="/"), label if separator else title)
        return f'<a href="{escape(quote(target, safe="/#"))}">{escape(label or target)}</a>'

    def md_image(tokens, idx, *_):
        token = tokens[idx]
        return image_html(token.attrGet("src"), token.content)

    parser.inline.ruler.before("image", "obsidian_wikilink", wiki_rule)
    parser.renderer.rules.update({"wiki_embed": wiki_html, "wiki_link": wiki_html, "image": md_image})
    # Match the existing Anki notes: HTML heading, paragraphs as divs, local media.
    parser.renderer.rules["paragraph_open"] = lambda tokens, idx, *_: "" if tokens[idx].hidden else "<div>"
    parser.renderer.rules["paragraph_close"] = lambda tokens, idx, *_: "" if tokens[idx].hidden else "</div>\n"
    front = parser.render(markdown).strip()
    page = BeautifulSoup(front, "html.parser")
    heading = page.find("h1")
    if heading is None or normalized(heading.get_text(" ", strip=True)) != normalized(title):
        raise ValueError(f"H1 must match the model title: {path.name}")
    if not any(anchor.get("href") == GALLERY for anchor in page.find_all("a")) or not media:
        raise ValueError(f"Missing gallery credit or architecture diagram: {path.name}")
    return {"deckName": deck, "modelName": MODEL, "fields": {"Front": front, "Back": ""},
            "options": {"allowDuplicate": False, "duplicateScope": "deck"}, "tags": []}, media


def add_approved(titles, cards, present, deck=DECK):
    prepared = []
    skipped = []
    for title in dict.fromkeys(map(normalized, titles)):
        if title not in cards:
            raise ValueError(f"Approved title not found in Obsidian: {title}")
        card = cards[title]
        if title in present:
            skipped.append(card[0])
        else:
            prepared.append((card[0], *render_for_anki(*card, deck=deck)))
    if not prepared:
        return {"added": [], "already_present": skipped}
    checks = api("canAddNotesWithErrorDetail", notes=[note for _, note, _ in prepared])
    if len(checks) != len(prepared) or not all(check.get("canAdd") for check in checks):
        raise ValueError(f"Anki preflight rejected the import: {checks}")
    added = []
    for title, note, media in prepared:
        for filename, data in media.items():
            encoded = base64.b64encode(data).decode()
            existing = api("retrieveMediaFile", filename=filename)
            if existing is False:
                stored = api("storeMediaFile", filename=filename, data=encoded, deleteExisting=False)
                if stored != filename:
                    raise ValueError(f"Unexpected name from Anki media upload: {stored}")
            elif existing != encoded:
                raise ValueError(f"Refusing to overwrite different Anki media: {filename}")
        note_id = api("addNote", note=note)
        if not note_id:
            raise ValueError(f"Anki did not return a note ID for {title}")
        saved = api("notesInfo", notes=[note_id])[0]
        front = saved["fields"]["Front"]["value"]
        if (saved["modelName"] != MODEL or BeautifulSoup(front, "html.parser").get_text()
                != BeautifulSoup(note["fields"]["Front"], "html.parser").get_text()
                or saved["fields"]["Back"]["value"] or not all(name in front for name in media)):
            raise ValueError(f"Anki added note {note_id}, but verification failed: {title}")
        added.append({"title": title, "note_id": note_id})
        print(f"Added to Anki: {title} ({note_id})", file=sys.stderr)
    return {"added": added, "already_present": skipped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", type=Path, default=Path.cwd(), help="Vault root (default: current directory)")
    parser.add_argument("--deck", default=DECK, help=f"Existing Anki deck (default: {DECK})")
    parser.add_argument("--catalog", type=Path, help="Include gallery-to-vault comparison in the read-only plan")
    parser.add_argument("--apply", action="append", metavar="TITLE", help="Add this approved title; repeat per model")
    args = parser.parse_args()
    if args.catalog and args.apply:
        parser.error("--catalog is for preview; --apply accepts only approved titles")
    try:
        directory = args.vault / "10-Knowledge/82-llm-gallery"
        if not directory.is_dir():
            raise ValueError(f"Gallery directory not found: {directory}")
        cards = vault_cards(directory)
        present = existing_anki(args.deck)
        if args.apply:
            emit(add_approved(args.apply, cards, present, args.deck))
            return
        result = {"vault_count": len(cards),
                  "anki_missing_existing": [card[0] for key, card in cards.items() if key not in present]}
        if args.catalog:
            catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
            models = catalog["models"]
            titles = {normalized(model["title"]) for model in models}
            if len(titles) != len(models) or catalog["count"] != len(models):
                raise ValueError("Invalid catalog: inconsistent count or duplicate titles")
            missing = [model for model in models if normalized(model["title"]) not in cards]
            result.update(gallery_count=len(models), obsidian_missing=missing,
                          anki_missing_after_obsidian=[m["title"] for m in missing
                                                      if normalized(m["title"]) not in present],
                          vault_only=[card[0] for key, card in cards.items() if key not in titles])
        emit(result)
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Sync failed: {exc}")


if __name__ == "__main__":
    main()
