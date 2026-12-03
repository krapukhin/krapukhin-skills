#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["beautifulsoup4>=4.12,<5"]
# ///
"""Read an article and emit its HTML, metadata and image inventory as JSON."""

import argparse
import json
from pathlib import PurePosixPath
import re
import sys
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from bs4 import BeautifulSoup

IMAGE_EXTENSIONS = {".avif", ".gif", ".jpeg", ".jpg", ".png", ".svg", ".webp"}
MAX_BYTES = 16 * 1024 * 1024
LUKYANENKO_HOSTS = {"andlukyane.com", "www.andlukyane.com"}


def http_url(value, base=None):
    url = urljoin(base, value) if base and value else value
    parsed = urlsplit(url or "")
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        return None
    return url


class WebRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if http_url(newurl) is None:
            raise ValueError(f"Unsupported redirect: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, selector=None):
    if http_url(url) is None:
        raise ValueError("Pass an HTTP(S) URL without credentials")
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ObsidianArticleImport/1.0)"})
    with build_opener(WebRedirects()).open(request, timeout=30) as reply:
        effective = reply.geturl()
        if reply.headers.get_content_type() not in {"text/html", "application/xhtml+xml"}:
            raise ValueError(f"Not an HTML article: {reply.headers.get_content_type()}")
        content = reply.read(MAX_BYTES + 1)
        encoding = reply.headers.get_content_charset()
    if len(content) > MAX_BYTES:
        raise ValueError("HTML too large; provide an exported Markdown or HTML file")
    return extract(content, effective, selector, encoding)


def extract(content, effective, selector=None, encoding=None):
    page = BeautifulSoup(content, "html.parser", from_encoding=encoding)
    lukyanenko = (urlsplit(effective).hostname in LUKYANENKO_HOSTS
                  and urlsplit(effective).path.startswith("/blog/"))
    selectors = [selector] if selector else (["article.single-post"] if lukyanenko else
                                           ['[itemprop="articleBody"]', "main article", "article"])
    article = None
    for query in selectors:
        candidates = page.select(query)
        if len(candidates) == 1:
            article = candidates[0]
            break
        if len(candidates) > 1:
            raise ValueError(f"Ambiguous article body for {query!r}; use --selector")
    if article is None or not article.get_text(strip=True):
        raise ValueError("No readable article body; use --selector or supply the Markdown export")

    def meta(*selectors):
        for query in selectors:
            tag = page.select_one(query)
            if tag and tag.get("content"):
                return tag["content"].strip()
        return None

    base_tag = page.select_one("base[href]")
    base = (http_url(base_tag["href"], effective) if base_tag else None) or effective
    canonical_tag = page.select_one('link[rel="canonical"][href]')
    canonical = (http_url(canonical_tag["href"], base) if canonical_tag else None) or effective
    images = []
    for number, img in enumerate(article.select("img"), start=1):
        src = next((value for attr in ("data-src", "data-original", "src")
                    if (value := http_url(img.get(attr), base))), None)
        anchor = img.find_parent("a", href=True)
        linked = http_url(anchor["href"], base) if anchor else None
        original = (linked if linked and PurePosixPath(urlsplit(linked).path).suffix.lower()
                    in IMAGE_EXTENSIONS else None)
        picture = img.find_parent("picture")
        figure = img.find_parent("figure")
        caption = figure.find("figcaption") if figure else None
        images.append({"position": number, "src": src, "linked_original": original,
                       "srcset": img.get("srcset") or img.get("data-srcset"),
                       "picture_sources": [s.get("srcset") or s.get("data-srcset")
                                           for s in picture.select("source") if s.has_attr("srcset")
                                           or s.has_attr("data-srcset")] if picture else [],
                       "alt": img.get("alt"), "caption": caption.get_text(" ", strip=True) if caption else None})
    title_node = article.find("h1") or page.find("h1") or page.title
    timestamp = meta('meta[property="article:published_time"]', 'meta[itemprop="datePublished"]')
    if not timestamp:
        time_node = article.select_one("time[datetime]")
        timestamp = time_node["datetime"] if time_node else None
    date = re.match(r"\d{4}-\d{2}-\d{2}", timestamp or "")
    return {"url": effective, "canonical_url": canonical, "base_url": base,
            "profile": "lukyanenko" if lukyanenko else "article",
            "title": meta('meta[property="og:title"]') or (title_node.get_text(" ", strip=True) if title_node else None),
            "author": meta('meta[name="author"]', 'meta[property="article:author"]') or
                      ("Andrey Lukyanenko" if lukyanenko else None),
            "date": date[0] if date else None,
            "images": images,
            "headings": [{"level": h.name, "id": h.get("id"), "text": h.get_text(" ", strip=True)}
                         for h in article.select("h1,h2,h3,h4,h5,h6")],
            "article_html": article.decode_contents()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--selector", help="CSS selector for the article body, if automatic selection fails")
    args = parser.parse_args()
    try:
        print(json.dumps(fetch(args.url, args.selector), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        sys.exit(f"Article download failed: {exc}")


if __name__ == "__main__":
    main()
