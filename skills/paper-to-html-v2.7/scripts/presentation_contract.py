"""Validate the structure of an explicitly marked presentation reader."""
from teaching_contract import ReaderTree


REPORT_ORDER = (
    "author-team", "intro", "study-workflow", "results",
    "report-summary", "discussion", "report-comment",
)
LAYOUTS = {"stacked", "wide-image", "compact-image"}
PREVIEW_HINTS = ("点击放大原图", "点此放大原图", "点击图片放大")


def classes(node):
    return node.attrs.get("class", "").split()


def folded(node, boundary):
    while node is not boundary and node is not None:
        if "hidden" in node.attrs or (node.tag == "details" and "open" not in node.attrs):
            return True
        node = node.parent
    return False


def validate_figure(figure):
    label = figure.attrs.get("id") or figure.parent.attrs.get("id") or "Results figure"
    if "reader-figure" not in classes(figure) or "data-reader-fixed-panels" not in figure.attrs:
        raise ValueError(f"{label}: use the reader-figure class and data-reader-fixed-panels")
    panels = [node for node in figure.children if "data-reader-panel" in node.attrs]
    tabs = [node for node in figure.descendants() if "data-reader-tab" in node.attrs]
    if not panels or panels[0].attrs["data-reader-panel"] != "overview":
        raise ValueError(f"{label}: put the overview first, followed by its panels")
    expected = [(node.attrs["data-reader-panel"], node.attrs.get("id")) for node in panels]
    actual = [(node.attrs["data-reader-tab"], node.attrs.get("aria-controls")) for node in tabs]
    if expected != actual or any(not panel_id for _, panel_id in expected) or len(set(expected)) != len(expected):
        raise ValueError(f"{label}: figure tabs must match the ordered panel IDs")
    for panel in panels:
        pid = panel.attrs["id"]
        if "reader-panel" not in classes(panel):
            raise ValueError(f"{pid}: use the reader-panel class")
        layout = panel.attrs.get("data-reader-panel-layout")
        if "data-reader-panel-layout" in panel.attrs and layout not in LAYOUTS:
            raise ValueError(f"{pid}: unknown panel layout {layout!r}")
        images = [node for node in panel.children if "reader-image" in classes(node)]
        if len(images) != 1:
            raise ValueError(f"{pid}: use one reader-image container")
        box = images[0]
        zooms = [node for node in box.descendants() if node.tag == "img" and "data-reader-zoom" in node.attrs]
        if not zooms or any(not (image.attrs.get("alt") or "").strip() for image in zooms):
            raise ValueError(f"{pid}: provide a zoomable original figure with meaningful alt text")
        preview_text = "".join(box.ordered_text().split())
        if any(hint in preview_text for hint in PREVIEW_HINTS):
            raise ValueError(f"{pid}: remove the visible zoom hint; use the image directly")


def presentation_title(content):
    """Return the paper tab title, or None for existing unmarked readers."""
    if "data-reader-presentation" not in content:
        return None
    tree = ReaderTree()
    tree.feed(content)
    reports = [node for node in tree.root.descendants() if "data-reader-presentation" in node.attrs]
    if not reports:
        return None
    if len(reports) != 1 or reports[0].tag != "article":
        raise ValueError("Use one article[data-reader-presentation] for the report")
    report = reports[0]
    headers = [node for node in report.children if node.tag == "header" and "reader-paper-header" in classes(node)]
    if len(headers) != 1:
        raise ValueError("Use one direct header.reader-paper-header for the paper")
    header = headers[0]
    children = header.children
    if not children or children[0].tag != "h1" or not children[0].ordered_text().strip():
        raise ValueError("Put the actual paper title first in the header")
    next_index = 2 if len(children) > 1 and "chinese-title" in classes(children[1]) else 1
    byline = children[next_index] if len(children) > next_index else None
    if (byline is None or byline.tag != "p" or "reader-paper-authors" not in classes(byline)
            or not byline.ordered_text().strip() or folded(byline, header)):
        raise ValueError("Put the complete author byline in a plain paragraph directly under the title")

    sections = {node.attrs.get("id"): node for node in report.children if node.tag == "section"}
    if tuple(key for key in sections if key in REPORT_ORDER) != REPORT_ORDER:
        raise ValueError("Presentation section order: " + ", ".join(REPORT_ORDER))
    section_order = list(sections)
    if any(key in sections and section_order.index(key) < section_order.index("report-comment")
           for key in ("methods", "knowledge")):
        raise ValueError("Supplemental methods and knowledge cards follow Comment")

    results = sections["results"]
    if folded(results, report):
        raise ValueError("Results are displayed directly")
    for node in results.descendants():
        is_figure = "data-reader-figure" in node.attrs
        is_source = "original" in classes(node) or "translation" in classes(node)
        if (is_figure or is_source) and folded(node, results):
            raise ValueError("Results figures and source passages must be visible without opening a disclosure")
        if is_figure:
            validate_figure(node)
    return " ".join((header.attrs.get("data-reader-title") or children[0].ordered_text()).split())
