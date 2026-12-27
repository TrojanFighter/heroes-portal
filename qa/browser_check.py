"""Browser regression for a locally built preview. Needs Playwright; never touches the network.

python -B qa/browser_check.py --out public/<new dir>
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build_release import build  # noqa: E402
from preview_demo import demo  # noqa: E402
from test_release import bundle  # noqa: E402

# Layout sample: overflow checks alone miss a table squeezed to one character per line.
CELL = "虚构的较长单元格内容"
SAMPLE = {"pages/layout.md": "# 版式样张\n\n| 甲 | 乙 | 丙 | 丁 | 戊 |\n|---|---|---|---|---|\n| "
          + " | ".join([CELL] * 4 + ["末列"]) + " |\n\n" + "\n".join(f"{n}. 第 {n} 项" for n in range(1, 13))}
WIDTHS = {320: 640, 375: 812, 390: 844, 768: 1024, 1280: 800, 1920: 1080}


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def visible(page):
    return page.locator("li[data-section]:visible a").all_text_contents()


def run(job):
    results = []

    def check(name, ok, detail=""):
        results.append({"check": name, "ok": bool(ok), "detail": str(detail)})

    with sync_playwright() as p:
        browser = p.chromium.launch()
        job(browser, check)
        browser.close()
    return results


def check_width(origin, base, width, height, shots, browser, check):
    tag = f"{origin} {width}"
    folder = base.replace("index.html", "")
    page = browser.new_page(viewport={"width": width, "height": height})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "favicon" not in m.location.get("url", "") else None)
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}")
            if r.status >= 400 and "favicon" not in r.url else None)
    page.goto(base)
    check(f"{tag} controls shown", page.locator("#controls").is_visible())
    check(f"{tag} hero decoded", page.evaluate("document.images[0].naturalWidth") > 0)
    if origin == "http":
        page.screenshot(path=shots / f"home-{width}.png")
        page.screenshot(path=shots / f"home-{width}-full.png", full_page=True)
    page.click("button[data-kind=人物]")
    for topic in ("业余开发", "缩小范围"):
        page.check(f"input[value={topic}]")
    check(f"{tag} kind + two topics", visible(page) == ["吴池 · 把周末还给家里"], visible(page))
    page.fill("input[type=search]", "不存在的词")
    status = page.locator("output").text_content()
    check(f"{tag} empty state", not visible(page) and "没有匹配" in status, status)
    page.click("#reset")
    check(f"{tag} reset", len(visible(page)) == 5 and not page.locator("input:checked").count())
    page.fill("input[type=search]", "硬币")
    check(f"{tag} keyword", len(visible(page)) == 1, visible(page))
    page.click("#reset")
    overflow = []
    for path in ("index", *(f"pages/{s}" for s in ("lin", "ferry", "wu", "ticket", "sample"))):
        page.goto(f"{folder}{path}.html")
        w = page.evaluate("[document.documentElement.scrollWidth, innerWidth]")
        if w[0] > w[1]:
            overflow.append((path, w))
    check(f"{tag} no horizontal overflow", not overflow, overflow)
    page.goto(folder + "pages/lin.html")
    if origin == "http":
        page.screenshot(path=shots / f"article-{width}.png")
    page.click("article a")
    there = page.url.endswith("ferry.html")
    page.click("article a")
    back = page.url.endswith("lin.html")
    page.click("header a")
    check(f"{tag} person to case and back", there and back and page.locator("#controls").is_visible())
    check(f"{tag} no script or load errors", not errors, errors)


def check_layout(base, shots, browser, check):
    for width in WIDTHS:
        page = browser.new_page(viewport={"width": width, "height": 800})
        page.goto(base)
        m = page.evaluate("""() => {
            const table = document.querySelector('table'), last = table.querySelector('td:last-child');
            const cell = table.querySelector('td').getBoundingClientRect().width;
            table.scrollLeft = 1e4;
            const list = document.querySelector('article ol');
            return {cell, right: last.getBoundingClientRect().right, page: document.documentElement.scrollWidth,
                    marker: parseFloat(getComputedStyle(list).paddingLeft)};
        }""")
        check(f"layout {width} table readable, last column reachable, list numbers inside",
              m["cell"] >= 90 and m["right"] <= width and m["page"] <= width and m["marker"] >= 28, m)
        if width == 320:
            page.screenshot(path=shots / "layout-320.png")
        page.close()


def check_no_script(base, browser, check):
    page = browser.new_context(java_script_enabled=False, viewport={"width": 375, "height": 812}).new_page()
    page.goto(base)
    check("no-JS list readable, dead controls hidden",
          page.locator("li[data-section]:visible").count() == 5 and not page.locator("#controls").is_visible())
    page.click("li[data-section] a >> nth=0")
    check("no-JS article opens", page.locator("article h1").is_visible())


def check_back(base, browser, check):
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    page.goto(base)
    page.click("button[data-kind=人物]")
    page.check("input[value=缩小范围]")
    before = visible(page)
    page.click("li[data-section]:visible a >> nth=0")
    page.go_back()
    page.wait_for_function("!document.querySelector('#controls').hidden")
    kind = page.evaluate("document.querySelector('[data-kind][aria-pressed=true]').dataset.kind")
    check("filters survive Back", visible(page) == before and kind == "人物", [kind, before, visible(page)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    out.mkdir(parents=True)
    shots = out / "shots"
    shots.mkdir()
    data = demo()
    digest = sha256(data).hexdigest()
    build(data, digest, out / "site", "", preview=True)
    (out / "www").mkdir()
    build(data, digest, out / "www/heroes-portal", "/heroes-portal", preview=True)

    sample = bundle(SAMPLE)
    build(sample, sha256(sample).hexdigest(), out / "layout", "", preview=True)

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(out / "www")))
    Thread(target=server.serve_forever, daemon=True).start()
    http = f"http://127.0.0.1:{server.server_port}/heroes-portal/"
    site = (out / "site/index.html").resolve().as_uri()
    jobs = [partial(check_width, origin, base, width, height, shots)
            for origin, base in (("http", http), ("file", site)) for width, height in WIDTHS.items()]
    jobs += [partial(check_no_script, http), partial(check_back, http),
             partial(check_layout, (out / "layout/pages/layout.html").resolve().as_uri(), shots)]
    with ThreadPoolExecutor(4) as pool:  # one browser per job, four at a time
        results = [r for rs in pool.map(run, jobs) for r in rs]
    server.shutdown()

    (out / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    failed = [r for r in results if not r["ok"]]
    print(f"{len(results) - len(failed)}/{len(results)} passed")
    for r in failed:
        print("FAIL", r["check"], r["detail"])
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
