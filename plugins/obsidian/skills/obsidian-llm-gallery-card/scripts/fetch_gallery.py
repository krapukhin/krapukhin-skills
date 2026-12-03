#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["beautifulsoup4>=4.12,<5"]
# ///
"""Download the complete Raschka gallery catalog as JSON (stdout)."""

import argparse
import json
import subprocess
import sys
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

GALLERY = "https://sebastianraschka.com/llm-architecture-gallery/"


def site_url(value):
    url = urljoin(GALLERY, value)
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != urlsplit(GALLERY).netloc:
        raise ValueError(f"Expected a URL on the gallery site: {url}")
    return url


def download(url):
    return subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--location",
        "--proto", "=https", "--http1.0", "-H", "Connection: close",
        "--user-agent", "Mozilla/5.0 (compatible; LLMGallerySync/1.0)",
        "--connect-timeout", "10", "--max-time", "60", "--retry", "2",
        "--retry-max-time", "75", "--", site_url(url),
    ])


def parse_page(data):
    if not data.rstrip().lower().endswith(b"</html>"):
        raise ValueError("Incomplete HTML document")
    return BeautifulSoup(data, "html.parser", from_encoding="utf-8")


def full_image(value):
    url = site_url(value)
    path = urlsplit(url).path
    prefix = urlsplit(GALLERY).path + "images/architectures/"
    if not path.startswith(prefix) or "/" in path[len(prefix):] or path == prefix:
        raise ValueError(f"Expected a full-size architecture image: {url}")
    return url


def fetch_gallery():
    page = parse_page(download(GALLERY))
    grid = page.select_one("#architecture-cards")
    if grid is None:
        raise ValueError("Gallery card grid not found")

    lists = []
    for script in page.select('script[type="application/ld+json"]'):
        data = json.loads(script.get_text())
        nodes = data.get("@graph", [data]) if isinstance(data, dict) else data
        lists.extend(n["itemListElement"] for n in nodes if n.get("@type") == "ItemList")
    if len(lists) != 1 or not lists[0]:
        raise ValueError("Expected one non-empty JSON-LD model index")
    items = sorted(lists[0], key=lambda item: item["position"])
    if [item["position"] for item in items] != list(range(1, len(items) + 1)):
        raise ValueError("Missing or duplicate positions in the gallery index")

    cards = grid.select('article[id^="card-"]')
    archive_url = grid.get("data-archive-url")
    if archive_url:
        archive = json.loads(download(archive_url))
        if not isinstance(archive, str):
            raise ValueError("Expected HTML inside the gallery archive JSON")
        archived_cards = BeautifulSoup(archive, "html.parser").select('article[id^="card-"]')
        if not archived_cards:
            raise ValueError("Gallery archive has no model cards")
        cards.extend(archived_cards)

    by_url = {}
    seen_slugs = set()
    for card in cards:
        sheet = card.select_one("a[data-card-fact-sheet][href]")
        image = card.select_one("[data-zoom-src]")
        slug = card["data-sort-key"]
        if sheet is None or image is None or slug in seen_slugs or card["id"] != f"card-{slug}":
            raise ValueError(f"Incomplete or duplicate model card: {slug}")
        seen_slugs.add(slug)
        url = site_url(sheet["href"])
        if url in by_url:
            raise ValueError(f"Duplicate model URL: {url}")
        by_url[url] = {
            "slug": slug,
            "title": card["data-sort-label"],
            "organization": card["data-company"],
            "release_date": card["data-sort-date"],
            "decoder_type": card["data-decoder-type"],
            "scale": card["data-sort-size"],
            "summary": card.get("data-compare-summary", ""),
            "fact_sheet_url": url,
            "gallery_card_url": f"{GALLERY}#card-{slug}",
            "image_url": full_image(image["data-zoom-src"]),
            "gallery_metadata": {k: v for k, v in card.attrs.items()
                                 if k.startswith(("data-sort-aai-", "data-compare-"))
                                 or k == "data-country"},
        }

    index_urls = [site_url(item["url"]) for item in items]
    if len(index_urls) != len(set(index_urls)) or set(index_urls) != set(by_url):
        raise ValueError(f"Gallery index and cards disagree ({len(index_urls)} index entries, "
                         f"{len(by_url)} unique cards); refusing a partial catalog")
    return {"source": GALLERY, "count": len(items), "models": [
        {"position": item["position"], **by_url[url]}
        for item, url in zip(items, index_urls)
    ]}


def emit(data):
    print(json.dumps(data, ensure_ascii=False, indent=2))


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    try:
        emit(fetch_gallery())
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Gallery download failed: {exc}")


if __name__ == "__main__":
    main()
