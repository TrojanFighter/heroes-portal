from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
from build_release import build


def bundle(entries):
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        for name, text in entries.items():
            z.writestr(name, text)
    return buf.getvalue()


class ReleaseTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "dist"

    def test_clean_site(self):
        data = bundle({"pages/start.md": "# 开始\n\n[下一页](end.md)\n\n<script>alert(1)</script>",
                       "pages/end.md": "# 结束"})
        build(data, sha256(data).hexdigest(), self.out, "/heroes-portal")
        page = (self.out / "pages/start.html").read_text(encoding="utf-8")
        self.assertIn('href="/heroes-portal/pages/end.html"', page)
        self.assertNotIn("<script>", page)
        self.assertEqual({p.name for p in self.out.rglob("*") if p.is_file()},
                         {"index.html", "hero.webp", "start.html", "end.html", ".nojekyll", "reader.css", "catalog.js"})
        with self.assertRaises(FileExistsError):
            build(data, sha256(data).hexdigest(), self.out, "")

    def test_block(self):
        for items in ({}, {"../draft.md": "# X"}, {"book/draft.md": "# X"},
                      {"pages/a.md": "# A\n\n[x](missing.md)"}, {"pages/a.md": "# A\n\n<!-- hidden -->"}):
            data = bundle(items)
            with self.assertRaises(ValueError):
                build(data, sha256(data).hexdigest(), self.out, "")
            self.assertFalse(self.out.exists())
        with self.assertRaises(ValueError):
            build(bundle({"pages/a.md": "# A"}), "invalid", self.out, "")

    def test_metadata(self):
        data = bundle({"pages/start.md": '# 标题\n@portal {"kind":"案例","topics":["甲"],"summary":"<tag>"}\n\n内容'})
        build(data, sha256(data).hexdigest(), self.out, "")
        home = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-section="案例"', home)
        self.assertIn('&lt;tag&gt;', home)
        self.assertIn('href="./pages/start.html"', home)
        page = (self.out / "pages/start.html").read_text(encoding="utf-8")
        self.assertNotIn('@portal', page)
        self.assertIn('href="../index.html"', page)
