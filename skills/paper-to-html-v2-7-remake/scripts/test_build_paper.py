import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parent
PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aAtkAAAAASUVORK5CYII="


class BuildPaperTest(unittest.TestCase):
    def test_structured_manuscript_builds_and_preserves_text(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "plot.png").write_bytes(base64.b64decode(PNG))
            panel = {
                "key": "overview", "image": "plot.png", "alt": "Fixture figure",
                "caption_original": "The original caption", "caption_zh": "图注",
                "overview": "比较两组", "finding": "A组多 2 个单位",
                "guide": [{"text": "A 组与 B 组在同一尺度比较"}],
                "data": {"source_locator": "Figure 1 caption",
                         "layers": [{"data": "图中两组", "processing": "汇总比较"}]},
            }
            doc = {
                "title": "Fish & chips", "authors": ["A. First", "B. Last"], "journal": "Example",
                "publication_date": "2026-12", "article_url": "https://example.com/paper",
                "lead": {"name": "B. Last", "contribution": "指导研究"},
                "background": ["背景"], "question": "研究问题",
                "workflow": [{"title": "统计", "detail": "比较两组", "target": "fig1-a"}],
                "results": [{"id": "result-1", "title": "First result", "original": ["A paragraph."],
                             "translation": ["一段翻译。"], "figure": "fig1"},
                            {"id": "fig1", "title": "图 1", "panels": [
                                panel, {**panel, "key": "A", "layout": "stacked", "mode": "shared",
                                        "reason": "共同的比较尺度见整图", "shared_target": "fig1-overview"},
                            ]}],
                "summary": ["小结"], "discussion": ["作者解释"], "comment": ["汇报评议"],
            }
            source = root / "paper.json"
            source.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf8")
            workspace = root / "work"
            subprocess.run([sys.executable, "-X", "utf8", str(SCRIPTS / "build_paper.py"),
                            "--paper", str(source), "--paper-id", "example", "--work", str(workspace)], check=True)
            draft = (workspace / "paper-reading-working.html").read_text("utf8")
            for snippet in ("<title>Fish &amp; chips</title>", "A. First, B. Last</p>",
                            'aria-controls="fig1-a">A</button>', 'data-reader-panel-layout="stacked"',
                            'data-reader-fixed-panels', 'href="#fig1-a"', 'A组多 2 个单位', 'fig1-a-data-source',
                            '<a href="#fig1-overview" data-reader-return>查阅合讲</a>'):
                self.assertIn(snippet, draft)
            self.assertEqual(len(json.loads((workspace / "teaching-baseline.json").read_text("utf8"))["units"]), 2)


if __name__ == "__main__":
    unittest.main()
