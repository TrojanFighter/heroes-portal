"""Reader navigation built exclusively from approved page headers."""
from html import escape
import json
from pathlib import Path

KINDS = ("人物", "案例", "书籍")
HERE = Path(__file__).parent


def describe(src):
    title, _, rest = src.partition("\n")
    line, _, body = rest.partition("\n")
    info = {"kind": "书籍", "topics": [], "summary": ""}
    if line.startswith("@portal "):
        info = json.loads(line[8:])
        if (not isinstance(info, dict) or set(info) != {"kind", "topics", "summary"}
                or info["kind"] not in KINDS or not isinstance(info["summary"], str)
                or not isinstance(info["topics"], list)
                or not all(isinstance(t, str) and t.strip() and len(t) <= 24 for t in info["topics"])):
            raise ValueError("Invalid portal header")
        src = title + "\n\n" + body
    return info, src


def layout(title, body, base, preview=False, home=False):
    badge = '<aside>本地演示 · 人物与案例均为虚构</aside>' if preview else ''
    script = f'<script src="{base}/catalog.js" defer></script>' if home else ''
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; style-src 'self'; script-src 'self'; base-uri 'none'">
<title>{escape(title)} · 独立游戏英雄传说</title>
<link rel="stylesheet" href="{base}/reader.css">{script}</head><body>{badge}
<header><a href="{base}/index.html">独立游戏英雄传说</a><span>洪荒行者　/　书阁</span></header>
<main>{body}</main><footer><span>洪荒行者</span><a href="{base}/index.html">回到书阁</a></footer></body></html>"""


def directory(items, base):
    kinds = "".join(f'<button data-kind="{k}" aria-pressed="false">{label}</button>'
                    for k, label in zip(KINDS, ("人物图谱", "案例库", "书籍专区")))
    topics = sorted({t for item in items.values() for t in item["topics"]})
    choices = "".join(f'<label><input type="checkbox" value="{escape(t)}">{escape(t)}</label>'
                      for t in topics)
    filters = f'<fieldset><legend>按处境匹配 · 可多选，须全部符合</legend>{choices}</fieldset>' if choices else ""
    cards = []
    for n, (path, item) in enumerate(items.items(), 1):
        tags = "".join(f'<small>{escape(t)}</small>' for t in item["topics"])
        cards.append(f"""<li data-section="{item['kind']}"><b>{n:02}　{item['kind']}</b>
<div><a href="{base}/{path}">{escape(item['title'])}</a><p>{escape(item['summary'])}</p>{tags}</div></li>""")
    return f"""<section><div><em>独立游戏英雄传说</em><h1>从你眼下的<br>难处读起</h1>
<p>选一段处境，看看做游戏的人怎样作决定，又付出了什么代价。</p></div>
<img src="{base}/hero.webp" alt=""></section>
<div id="controls" hidden><nav aria-label="选读分类"><button data-kind="" aria-pressed="true">全部</button>{kinds}</nav>
<input type="search" aria-label="检索书阁" placeholder="搜索人名、作品或关键词">{filters}
<div class="status"><output aria-live="polite"></output><button id="reset">清空筛选</button></div></div>
<ol>{''.join(cards)}</ol>"""
