"""Render an approved release, never a source checkout."""
import argparse
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import re
from urllib.parse import urlsplit, unquote
from zipfile import ZipFile

from markdown_it import MarkdownIt

from catalog import HERE, describe, directory, layout


def build(bundle, digest, out, base, *, preview=False):
    root = base or "."
    parent = base or ".."
    items = {}
    if not re.fullmatch(r"(/[A-Za-z0-9_-]+)*", base):
        raise ValueError("Invalid SITE_BASE")
    if sha256(bundle).hexdigest() != digest:
        raise ValueError("Unexpected release digest")
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    pages = {}
    with ZipFile(BytesIO(bundle)) as z:
        if not 0 < len(z.infolist()) <= 1000 or sum(i.file_size for i in z.infolist()) > 32_000_000:
            raise ValueError("Empty or oversized release")
        for info in z.infolist():
            name = info.filename
            if (not re.fullmatch(r"pages/[a-z][a-z0-9-]{0,79}\.md", name)
                    or name in pages or (info.external_attr >> 28) not in (0, 8)):
                raise ValueError("Unexpected entry")
            src = z.read(info).decode("utf-8-sig")
            title = src.splitlines()[0] if src else ""
            if not title.startswith("# ") or not title[2:].strip():
                raise ValueError("Start each page with an H1")
            if re.search(r"IndieGameLegendaryHeroes|app\.devin\.ai|<!--", unquote(src), re.I):
                raise ValueError("Internal reference")
            info, src = describe(src)
            items[name[:-3] + ".html"] = dict(info, title=title[2:])
            pages[name] = (title[2:], md.parse(src))

    files = {}
    for name, (title, tokens) in pages.items():
        for block in tokens:
            for token in block.children or []:
                if token.type == "image":
                    raise ValueError("External images not supported")
                if token.type != "link_open":
                    continue
                href = token.attrGet("href")
                target = urlsplit(href)
                if "pages/" + href in pages:
                    token.attrSet("href", parent + "/pages/" + href[:-3] + ".html")
                elif target.scheme != "https" or not target.hostname or target.username:
                    raise ValueError("Unresolved or unsafe link")
        path = name[:-3] + ".html"
        article = md.renderer.render(tokens, md.options, {})
        files[path] = layout(title, f"<article>{article}</article>", parent, preview)
    files["index.html"] = layout("公开选读", directory(items, root), root, preview, home=True)
    hero = (HERE / "assets/hero.webp").read_bytes()
    out.mkdir()
    for asset in ("reader.css", "catalog.js"):
        (out / asset).write_bytes((HERE / asset).read_bytes())
    (out / "pages").mkdir()
    (out / ".nojekyll").touch()
    (out / "hero.webp").write_bytes(hero)
    for path, html in files.items():
        (out / path).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    build(args.bundle.read_bytes(), args.sha256, args.out, os.getenv("SITE_BASE", "/heroes-portal"))
