import tempfile
import unittest
from pathlib import Path

import assemble


class AssembleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.docs = self.tmp / "docs"
        (self.docs / "api").mkdir(parents=True)
        for name in ("index.html", "404.html", "api/index.html", "api/app.js.map"):
            (self.docs / name).write_text("x")

    def assembled(self):
        return assemble.main(["--docs", str(self.docs), "--out", str(self.tmp / "out")])

    def test_puts_the_home_page_at_the_root_and_the_docs_below_it(self):
        self.assertEqual(self.assembled(), 0)
        for name in ("index.html", "404.html", "assets/site.css", "dottui/index.html", "dottui/api/index.html"):
            self.assertTrue((self.tmp / "out" / name).is_file(), name)

    def test_leaves_source_maps_out(self):
        self.assembled()
        self.assertTrue((self.tmp / "out/dottui/api/index.html").is_file())
        self.assertEqual(list((self.tmp / "out").rglob("*.map")), [])

    def test_refuses_an_unbuilt_documentation_folder(self):
        (self.docs / "api/index.html").unlink()
        self.assertEqual(self.assembled(), 1)
        self.assertFalse((self.tmp / "out").exists())

    def test_reports_a_missing_target(self):
        home = self.tmp / "home"
        home.mkdir()
        (home / "index.html").write_text('<a href="gone.html">x</a> <a href="https://a.b/">y</a>')
        self.assertEqual(assemble.broken_links(home, home, docs=True), (1, ["index.html: gone.html"]))

    def test_the_root_404_uses_absolute_links_only(self):
        # GitHub serves this page at every missing path, however deep.
        links = assemble.LINK.findall((assemble.HOME / "404.html").read_text(encoding="utf-8"))
        self.assertTrue(links)
        for url in links:
            self.assertRegex(url, r"^(/|#|https:|mailto:)")


if __name__ == "__main__":
    unittest.main()
