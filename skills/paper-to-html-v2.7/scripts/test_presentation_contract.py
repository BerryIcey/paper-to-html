import unittest

from presentation_contract import REPORT_ORDER, presentation_title


RESULTS = """<div class="original">Source passage</div>
<div class="translation">译文</div>
<div id="figure" class="reader-figure" data-reader-figure data-reader-fixed-panels>
  <div role="tablist">
    <button data-reader-tab="overview" aria-controls="overview">整图</button>
    <button data-reader-tab="a" aria-controls="panel-a">a</button>
  </div>
  <div class="reader-panel" id="overview" data-reader-panel="overview">
    <div class="reader-image"><img data-reader-zoom alt="Original complete figure"></div>
    <div class="reader-text">Figure explanation</div>
  </div>
  <div class="reader-panel" id="panel-a" data-reader-panel="a" data-reader-panel-layout="stacked" hidden>
    <div class="reader-image"><img data-reader-zoom alt="Original time line"></div>
    <div class="reader-text">Panel explanation</div>
  </div>
</div>"""


def report(order=REPORT_ORDER):
    sections = "".join(
        f'<section id="{section}">{RESULTS if section == "results" else section}</section>'
        for section in order
    )
    return (
        '<article data-reader-presentation>'
        '<header class="reader-paper-header"><h1>Actual paper title</h1>'
        '<p class="chinese-title">论文译题</p><p class="reader-paper-authors">A. Writer, B. Author</p>'
        '</header>' + sections + '<section id="knowledge">Reference material</section></article>'
    )


class PresentationContractTest(unittest.TestCase):
    def test_title_byline_and_overview(self):
        self.assertEqual(presentation_title(report()), "Actual paper title")
        no_translation = report().replace('<p class="chinese-title">论文译题</p>', '')
        self.assertEqual(presentation_title(no_translation), "Actual paper title")
        self.assertEqual(presentation_title(report().replace("<header ", '<header data-reader-title="短题" ')),
                         "短题")

    def test_unmarked_reader_is_backward_compatible(self):
        self.assertIsNone(presentation_title('<main><details><summary>Previous reader</summary></details></main>'))

    def test_folded_byline_and_heading_rejected(self):
        author = '<p class="reader-paper-authors">A. Writer, B. Author</p>'
        for variant in ('<details open><summary>完整作者名单</summary>' + author + '</details>',
                        '<h2>完整作者名单</h2>' + author):
            with self.subTest(variant=variant), self.assertRaisesRegex(ValueError, "plain paragraph"):
                presentation_title(report().replace(author, variant))

    def test_order_and_appendix(self):
        wrong = ("author-team", "intro", "results", "study-workflow", *REPORT_ORDER[4:])
        with self.assertRaisesRegex(ValueError, "section order"):
            presentation_title(report(wrong))
        with self.assertRaisesRegex(ValueError, "follow Comment"):
            presentation_title(report(REPORT_ORDER[:-1] + ("methods", "report-comment")))

    def test_results_source_disclosure_rejected_but_intro_allowed(self):
        original = '<div class="original">Source passage</div>'
        with self.assertRaisesRegex(ValueError, "visible without"):
            presentation_title(report().replace(original, f"<details>{original}</details>"))
        intro = '<section id="intro">intro</section>'
        self.assertEqual(presentation_title(report().replace(intro, f'<section id="intro"><details>{original}</details></section>')),
                         "Actual paper title")

    def test_fixed_frame_zoom_hint_and_unknown_layout(self):
        for old,new,expected in (
            (" data-reader-fixed-panels", "", "data-reader-fixed-panels"),
            ('alt="Original time line">', 'alt="Original time line"><p>点击放大原图</p>', "visible zoom hint"),
            ('data-reader-panel-layout="stacked"', 'data-reader-panel-layout="unknown"', "unknown panel layout"),
            ('aria-controls="panel-a"', 'aria-controls="missing"', "ordered panel IDs"),
        ):
            with self.subTest(expected=expected), self.assertRaisesRegex(ValueError, expected):
                presentation_title(report().replace(old,new,1))


if __name__ == "__main__":
    unittest.main()
