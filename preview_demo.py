"""Fictional fixtures for local testing only."""
import argparse
import json
import os
from pathlib import Path
from hashlib import sha256
from build_release import build
from test_release import bundle


def demo():
    entries = [
        ("lin", "人物", "林遥 · 两个晚上的原型", ["业余开发", "找人试玩"],
         "每周能用两个晚上，她把一个晚上留给了别人。", "第一个晚上，她把渡口画在纸上，找了三枚硬币当小船。第二个晚上，她把硬币交给同事，一句话也没说。\n\n[去看《纸渡》的第一次试玩](ferry.md)"),
        ("ferry", "案例", "《纸渡》里的最后一班船", ["找人试玩"],
         "渡船空着回来了。试玩的人为什么没有把第三枚硬币推过去？", "林遥把时刻表写在纸的背面。第一位试玩者直到结束也没翻过纸。他以为天一黑，船就停了。\n\n[回到林遥的故事](lin.md)"),
        ("wu", "人物", "吴池 · 把周末还给家里", ["业余开发", "缩小范围"],
         "原定的十二座车站只画了两座，他决定先让这段路通车。", "每多一站，吴池都得重画一次整张线路图。他先用两站做完一趟往返，才发现返程也得有张票。\n\n[读《往返票》](ticket.md)"),
        ("ticket", "案例", "《往返票》少了一张图", ["缩小范围"],
         "回程要再画一次沿途的街景吗？", "吴池把镜头留在车厢里。去程和回程，窗边那个人坐在同一个位置，手里的花却已经送出去了。\n\n[认识吴池](wu.md)"),
        ("sample", "书籍", "试读样页 · 谁看见了时刻表", ["找人试玩"],
         "演示书籍专区如何连接一篇试读和它的案例。", "桌上放着一张纸。你知道背面有一张时刻表，因为那几个数字是你刚刚写上去的。坐在对面的人怎么知道？\n\n[回到案例](ferry.md)"),
    ]
    pages = {}
    for slug, kind, title, topics, summary, body in entries:
        meta = json.dumps(dict(kind=kind, topics=topics, summary=summary), ensure_ascii=False)
        pages[f"pages/{slug}.md"] = f"# {title}\n@portal {meta}\n\n{body}"
    return bundle(pages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("public/preview"), help="must not exist yet")
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"{args.out} already exists; pass --out with a new directory")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    data = demo()
    build(data, sha256(data).hexdigest(), args.out, os.getenv("SITE_BASE", ""), preview=True)
