"""Design sample: a home page and three situation pages. Every person, game and number is fictional.

python -B prototypes/situations/build.py --out public/<new dir>
"""
import argparse
import shutil
from html import escape
from pathlib import Path

from content import HOME, PAGES

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent.parent / "assets"
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Noto+Serif+SC:wght@400;700;900&display=swap">')
SEARCH = ("一本讲独立游戏开发者的书的网站样张。首页列出几种现实困境，点进去是三个虚构人物的对照，"
          "其中一个没有做成。纸色底、木刻插图、朱红批注。")


def check(page):
    outcomes = [p["done"] for p in page["people"]]
    if len(outcomes) != 3 or all(outcomes):
        raise ValueError(f"{page['slug']}: a situation needs three people, at least one who did not finish")
    for label, *cells in page["table"]:
        if len(cells) != 3 or not all(cells):
            raise ValueError(f"{page['slug']}: fill {label!r} for all three people, or write 未知")


def strip(person, months):
    tiles = "".join(f'<i class="{person["marks"].get(n, "")}"></i>' for n in range(1, person["months"] + 1))
    end = "做完" if person["done"] else "停下"
    return (f'<div class="strip" role="img" aria-label="{person["name"]}，{person["months"]} 个月，{end}" '
            f'style="--n:{months}">{tiles}</div>')


def strips(page):
    months = max(p["months"] for p in page["people"])
    rows = "".join(f'<li><a href="{page["slug"]}.html#{p["id"]}">{p["name"]}</a>{strip(p, months)}'
                   f'<span>{p["months"]} 个月，{"做完" if p["done"] else "停下"}</span></li>' for p in page["people"])
    return f'<ul class="strips">{rows}</ul><p class="key">{page["key"]}</p>'


def note(item, room):
    if not item:
        return ""
    kind, text = item
    return f'<aside class="note{" room" if room else ""}"><b>{kind}</b>{text}</aside>'


def story(blocks):
    return "".join(f'<div class="block"><div>{"".join(f"<p>{t}</p>" for t in texts)}</div>'
                   f'{note(n, i + 1 < len(blocks) and not blocks[i + 1][1])}</div>'
                   for i, (texts, n) in enumerate(blocks))


def person(p):
    return f"""<section class="person" id="{p['id']}">
<header><h2>{p['name']}</h2><p>{p['game']}</p></header>
<div class="tale"><p class="why">{p['why']}</p>{story(p['story'])}</div></section>"""


def table(page):
    names = [p["name"] for p in page["people"]]
    head = "".join(f'<th scope="col">{n}</th>' for n in names)
    rows = "".join(f'<tr><th scope="row">{label}</th>' + "".join(
        f'<td data-name="{n}"{" class=unknown" if c == "未知" else ""}>{c}</td>' for n, c in zip(names, cells))
        + "</tr>" for label, *cells in page["table"])
    return f'<table><thead><tr><td></td>{head}</tr></thead><tbody>{rows}</tbody></table>'


def items(texts):
    return "<ul>" + "".join(f"<li>{t}</li>" for t in texts) + "</ul>"


def situation(page):
    check(page)
    return f"""<header class="open {page['tone']}"><div>
<div><h1>{page['title'][:page['break_after']]}<wbr>{page['title'][page['break_after']:]}</h1><p>{page['lede']}</p></div>
{picture(page['image'], page['alt'])}</div></header>
<main class="page">
<section class="you"><h2>先看是不是你</h2>{items(page['you'])}<p>{page['else']}</p></section>
{''.join(person(p) for p in page['people'])}
<section class="time"><h2>{page['strip_title']}</h2>{strips(page)}</section>
<section class="compare"><h2>哪里像你，哪里不像</h2>{table(page)}</section>
<section class="carry"><div><h2>能带走的</h2>{items(page['take'])}</div>
<div><h2>带不走的</h2>{items(page['leave'])}</div></section>
</main>
<section class="tonight"><div><h2>{page.get('tonight_title', '今晚可以先查一件事')}</h2><p>{page['tonight']}</p>
<a href="{page['next'][0]}">{page['next'][1]}</a></div></section>"""


def sample(page, p):
    return f"""<section class="person"><header><h2>{p['name']}</h2><p>{p['game']}</p></header>
<div class="tale">{story(p['story'][:2])}<p class="more"><a href="{page['slug']}.html#{p['id']}">接着读{p['name']}</a></p></div></section>"""


def home():
    ways = "".join(f'<li><a href="{p["slug"]}.html">{p["title"]}</a></li>' for p in PAGES)
    ways += "".join(f"<li><span>{t}</span></li>" for t in HOME["later"])
    samples = "".join(sample(p, p["people"][0]) for p in (PAGES[0], PAGES[2]))
    marks = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in HOME["marks"])
    return f"""<header class="open home"><div>
<div><h1>{'<br>'.join(HOME['title'])}</h1><p>{HOME['lede']}</p>
<nav aria-label="从处境进入"><h2>你现在是哪一种？</h2><ul>{ways}</ul><p>{HOME['later_note']}</p></nav></div>
{picture('hero', HOME['alt'])}</div></header>
<main class="page">
{samples}
<section class="marks"><h2>{HOME['marks_title']}</h2><p>{HOME['marks_text']}</p><dl>{marks}</dl></section>
</main>"""


def picture(name, alt):
    return f'<img src="{name}.webp" width="1536" height="1024" alt="{alt}">'


def shell(title, body, fonts, script=""):
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="claude:search" content="{SEARCH}">
{FONTS if fonts else ''}<link rel="stylesheet" href="style.css"></head><body>
<p class="fiction">样张。人物、作品和数字都是虚构的。</p>
<div class="bar"><a href="index.html">独立游戏英雄传说</a><span>洪荒行者</span></div>
{body}
<footer><a href="index.html">独立游戏英雄传说</a><span>洪荒行者</span></footer>{script}</body></html>
"""


ROUTER = """<script>{
const views=[...document.querySelectorAll('.view')];
function show(){
  const key=location.hash.slice(1);
  const to=document.getElementById(key)||views.find(v=>v.dataset.view===key)||views[0];
  const view=to.closest('.view');
  views.forEach(v=>v.hidden=v!==view);
  if(to===view)scrollTo(0,0);else to.scrollIntoView();
}
addEventListener('hashchange',show);show();
}</script>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--single", action="store_true", help="one page with web fonts, for a private online preview")
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    for name in ["hero", *(p["image"] for p in PAGES)]:
        shutil.copyfile(ASSETS / f"{name}.webp", args.out / f"{name}.webp")
    (args.out / "style.css").write_text((HERE / "style.css").read_text(encoding="utf-8"), encoding="utf-8")
    bodies = {"index": home(), **{p["slug"]: situation(p) for p in PAGES}}
    titles = {"index": "独立游戏英雄传说", **{p["slug"]: p["title"] for p in PAGES}}
    if args.single:
        html = shell("书阁样张", "".join(f'<div class="view" data-view="{k}">{b}</div>' for k, b in bodies.items()),
                     True, ROUTER)
        for slug in bodies:
            html = html.replace(f'href="{slug}.html#', 'href="#').replace(f'href="{slug}.html"', f'href="#{slug}"')
        (args.out / "index.html").write_text(html, encoding="utf-8")
        return
    for slug, body in bodies.items():
        (args.out / f"{slug}.html").write_text(shell(titles[slug], body, False), encoding="utf-8")


if __name__ == "__main__":
    main()
