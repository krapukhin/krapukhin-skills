#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["beautifulsoup4>=4.12,<5"]
# ///
"""Download one Raschka model fact sheet as JSON, optionally with its original image."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import urljoin, urlsplit

sys.dont_write_bytecode = True
from fetch_gallery import download, emit, fetch_gallery, full_image, parse_page


def normalized(value):
    return unicodedata.normalize("NFC", value).strip().casefold()


def find_model(catalog, selector):
    wanted = normalized(selector).rstrip("/")
    matches = [model for model in catalog["models"] if wanted in {
        normalized(model[key]).rstrip("/")
        for key in ("slug", "title", "fact_sheet_url", "gallery_card_url")
    }]
    if len(matches) != 1:
        raise ValueError(f"Expected one match for {selector!r}; found {len(matches)}. "
                         "Use a slug, exact title, or model URL from fetch_gallery.py.")
    return matches[0]


def link(node, base_url):
    return {
        "label": text(node) or node.get("aria-label") or node.get("title") or "",
        "url": urljoin(base_url, node["href"]),
    }


def text(node):
    return " ".join(node.get_text(" ", strip=True).split())


def fact(field, base_url):
    term = field.find("dt", recursive=False)
    definition = field.find("dd", recursive=False)
    if term is None or definition is None:
        raise ValueError(f"Incomplete model field: {field.get('data-fact-key')}")
    notes = definition.select('[class$="__fact-note"]')
    sources = definition.select('[class$="__fact-sources"] a[href]')
    ignored = ("__fact-note", "__fact-sources")
    main = " ".join(
        text(child) if child.name else str(child).strip()
        for child in definition.children
        if not (child.name and any(cls.endswith(ignored) for cls in child.get("class", [])))
    )
    return {
        "key": field["data-fact-key"],
        "label": text(term),
        "value": " ".join(main.split()),
        "notes": [text(note) for note in notes],
        "sources": [link(source, base_url) for source in sources],
        "links": [link(anchor, base_url) for anchor in field.select("a[href]")],
        "html": definition.decode_contents().strip(),
    }


def fetch_model(model):
    url = model["fact_sheet_url"]
    page = parse_page(download(url))
    canonical = page.select_one('link[rel="canonical"][href]')
    article = page.select_one("article.post-content .llm-architecture-overview")
    if canonical is None or canonical["href"] != url or article is None:
        raise ValueError(f"Unexpected fact sheet at {url}")

    diagram = article.select_one('figure a[href*="/images/architectures/"]')
    if diagram is None or full_image(urljoin(url, diagram["href"])) != model["image_url"]:
        raise ValueError("Full-size diagram URL differs from the gallery; refresh the catalog")

    groups = []
    for grid in article.select("dl.llm-architecture-overview__fact-grid"):
        heading = grid.find_previous_sibling(["h2", "h3"])
        details_slug = grid.get("data-model-facts")
        if details_slug and details_slug != model["slug"]:
            raise ValueError(f"Details belong to a different model: {details_slug}")
        fields = grid.select("[data-fact-key]")
        if not fields or len(fields) != len(grid.find_all("dt")):
            raise ValueError("Unexpected fact grid structure; refusing to omit fields")
        groups.append({
            "heading": text(heading) if heading else None,
            "show_details": details_slug is not None,
            "fields": [fact(field, url) for field in fields],
        })
    if not groups:
        raise ValueError("No specifications found in the fact sheet")

    description = page.select_one('meta[property="og:description"]')
    return {
        **model,
        "description": description.get("content") if description else model["summary"],
        "fact_groups": groups,
        "related_concepts": [link(a, url) for a in article.select('a[class$="__concept-link"][href]')],
        "links": [link(a, url) for a in article.select("a[href]")],
        "source_html": article.decode_contents().strip(),
    }


def save_image(model, directory):
    url = full_image(model["image_url"])
    suffix = Path(urlsplit(url).path).suffix.lower()
    signatures = {
        ".webp": lambda b: b.startswith(b"RIFF") and b[8:12] == b"WEBP"
                           and len(b) == int.from_bytes(b[4:8], "little") + 8,
        ".png": lambda b: b.startswith(b"\x89PNG\r\n\x1a\n") and b.endswith(b"IEND\xaeB`\x82"),
        ".jpg": lambda b: b.startswith(b"\xff\xd8\xff") and b.endswith(b"\xff\xd9"),
    }
    if suffix == ".jpeg":
        signatures[suffix] = signatures[".jpg"]
    if suffix not in signatures:
        raise ValueError(f"Unsupported diagram extension: {suffix}")
    data = download(url)
    if not signatures[suffix](data):
        raise ValueError(f"Invalid or incomplete {suffix} diagram at {url}")
    stem = re.sub(r"[^\w.]+", "_", unicodedata.normalize("NFC", model["title"])).strip("_.")
    if not stem:
        raise ValueError("Model title cannot be used as an image filename")
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (stem + suffix)
    try:
        with path.open("xb") as file:
            file.write(data)
    except FileExistsError:
        if path.read_bytes() != data:
            raise ValueError(f"Refusing to overwrite a different image: {path}") from None
    return str(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="Exact gallery title, slug, fact-sheet URL, or gallery card URL")
    parser.add_argument("--catalog", type=Path, help="Reuse JSON from fetch_gallery.py")
    parser.add_argument("--image-dir", type=Path, help="Save the full-size diagram in this directory")
    args = parser.parse_args()
    try:
        catalog = json.loads(args.catalog.read_text(encoding="utf-8")) if args.catalog else fetch_gallery()
        details = fetch_model(find_model(catalog, args.model))
        if args.image_dir is not None:
            details["local_image"] = save_image(details, args.image_dir)
        emit(details)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Model download failed: {exc}")


if __name__ == "__main__":
    main()
