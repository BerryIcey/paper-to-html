"""Render a source-reviewed JSON manuscript with the shared journal-club reader."""

import argparse
import base64
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

from presentation_contract import presentation_title
from teaching_contract import render_teaching
from teaching_fidelity import make_manifest

IMAGES = {".png": ("png", b"\x89PNG\r\n\x1a\n"), ".jpg": ("jpeg", b"\xff\xd8\xff"),
          ".jpeg": ("jpeg", b"\xff\xd8\xff"), ".webp": ("webp", b"RIFF")}


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} requires text")
    return escape(value.strip())


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9-]*", value):
        raise ValueError(f"Invalid reader ID: {value!r}")
    return value


def url(value):
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username or parts.password:
        raise ValueError(f"Expected an article or source URL: {value!r}")
    return escape(value)


def publication_date(value):
    if not value:
        return ""
    if not re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", value):
        raise ValueError("publication_date requires YYYY, YYYY-MM or YYYY-MM-DD")
    date.fromisoformat({4: value + "-01-01", 7: value + "-01"}.get(len(value), value))
    return f'<time datetime="{value}">{value}</time> '


def paragraphs(values, prefix, required=True):
    if not isinstance(values, list) or (required and not values):
        raise ValueError(f"{prefix} requires a paragraph list")
    return "".join(f'<p id="{prefix}-{index}" data-highlight-block>{text(line, prefix)}</p>'
                   for index, line in enumerate(values, 1))


def section(key, title, body, css="report-sheet", nav=True, extras="", level=2, tier="core"):
    escaped = text(title, key)
    node_attrs = f' data-reader-nav="{escaped}"' if nav else ""
    return (f'<section id="{key}" class="{css}" data-section="{escaped}" data-reading-tier="{tier}"{node_attrs}{extras}>'
            f'<h{level}>{escaped}</h{level}>{body}</section>')


def bilingual(unit, key):
    original, translated = unit["original"], unit["translation"]
    if len(original) != len(translated):
        raise ValueError(f"{key}: original and translation must align by paragraph")
    return (f'<div class="original">{paragraphs(original, key + "-original")}</div>'
            f'<div class="translation" lang="zh-CN">{paragraphs(translated, key + "-translation")}</div>')


def disclosure(unit, key, default_title):
    return (f'<details id="{key}" class="report-source"><summary>{text(unit.get("title", default_title), key)}</summary>'
            f'{bilingual(unit, key)}</details>')


class Reader:
    def __init__(self, manuscript):
        self.root = manuscript.parent.resolve()
        self.data = json.loads(manuscript.read_text(encoding="utf-8-sig"))
        self.figure_data = {}

    def image(self, filename, alt, zoom=False):
        path = (self.root / filename).resolve()
        if not path.is_relative_to(self.root) or path.suffix.lower() not in IMAGES:
            raise ValueError(f"Use a PNG, JPEG or WebP image inside the manuscript directory: {filename}")
        mime, magic = IMAGES[path.suffix.lower()]
        payload = path.read_bytes()
        if not payload.startswith(magic) or (mime == "webp" and payload[8:12] != b"WEBP"):
            raise ValueError(f"Unexpected image format: {filename}")
        data = base64.b64encode(payload).decode("ascii")
        control = " data-reader-zoom" if zoom else ' loading="lazy"'
        return f'<img src="data:image/{mime};base64,{data}" alt="{text(alt, filename)}"{control}>'

    def header(self):
        d = self.data
        title = text(d["title"], "title")
        short = text(d.get("short_title") or d.get("title_zh") or d["title"], "short title")
        translated = f'<p class="chinese-title">{text(d["title_zh"], "title_zh")}</p>' if d.get("title_zh") else ""
        if not isinstance(d["authors"], list) or not d["authors"]:
            raise ValueError("authors requires the full ordered author list")
        byline = ", ".join(text(author, "author") for author in d["authors"])
        day = publication_date(d.get("publication_date"))
        article = url(d["article_url"])
        return (f'<header class="reader-paper-header" data-reader-title="{short}"><h1>{title}</h1>'
                f'{translated}<p class="reader-paper-authors">{byline}</p>'
                '<p class="reader-paper-publication">'
                f'<em>{text(d["journal"], "journal")}</em> {day}'
                f'<span class="reader-paper-links"><a href="source-paper.pdf">原文 PDF</a> · '
                f'<a href="{article}">期刊原文</a></span></p></header>')

    def author(self):
        d = self.data["lead"]
        figure = ""
        if d.get("portrait"):
            picture = self.image(d["portrait"], d["name"] + " 肖像")
            credit = f'<figcaption>{text(d["portrait_credit"], "portrait credit")}</figcaption>' if d.get("portrait_credit") else ""
            figure = f"<figure>{picture}{credit}</figure>"
        layout = ' class="report-author"' if figure else ""
        affiliation = f'<p>{text(d["affiliation"], "lead.affiliation")}</p>' if d.get("affiliation") else ""
        fields = [
            f'<dt>{label}</dt><dd>{text(d[key], "lead." + key)}</dd>'
            for key, label in (("focus", "研究方向"), ("contribution", "本文分工")) if d.get(key)
        ]
        roles = f'<dl class="report-author-role">{"".join(fields)}</dl>' if fields else ""
        details = (f'<div{layout}>{figure}<div class="report-author-text">'
                   f'<h3>{text(d["name"], "lead.name")}</h3>{affiliation}{roles}</div></div>')
        count = d.get("publication_count")
        if count is not None:
            if type(count) is not int or count < 1:
                raise ValueError("publication_count requires a confirmed positive integer")
            details += f"<p>发表论文 {count} 篇</p>"
        works = []
        for work in d.get("works", []):
            label = text(work["label"], "work.label")
            title = text(work["title"], "work.title")
            description = text(work["description"], "work.description")
            link = url(work["url"])
            works.append(f'<li><span>{label}</span><div><a href="{link}">{title}</a><p>{description}</p></div></li>')
        if works:
            details += '<div class="report-publications"><h3>代表作</h3><ul class="report-publication-list">' + "".join(works) + "</ul></div>"
        return section("author-team", "作者信息", details)

    def workflow(self):
        steps, previews = [], []
        for step in self.data["workflow"]:
            target = identifier(step["target"])
            steps.append(f'<li><a href="#{target}">{text(step["title"], "workflow.title")}</a>'
                         f'<p>{text(step["detail"], "workflow.detail")}</p></li>')
            if step.get("image"):
                previews.append(f'<figure class="report-evidence"><a href="#{target}">'
                                f'{self.image(step["image"], step["alt"])}</a></figure>')
        if not steps:
            raise ValueError("workflow requires study steps")
        listing = '<ol class="report-flow-rail">' + "".join(steps) + "</ol>"
        layout = f'<div class="report-workflow-layout">{listing}<div class="report-workflow-proof">{"".join(previews)}</div></div>' if previews else listing
        return section("study-workflow", "研究流程 Workflow", layout)

    def result_text(self, unit):
        key = identifier(unit["id"])
        body = (bilingual(unit, key) +
                f'{paragraphs(unit.get("explanation", []), key + "-explanation", False)}')
        owner = f' data-reader-nav-owner="{identifier(unit["figure"])}"' if unit.get("figure") else ""
        return section(key, unit["title"], body, css="reader-unit", nav=False, extras=owner, level=3)

    def panel(self, figure_id, item):
        key = identifier(item["key"].lower())
        pid = f"{figure_id}-{key}"
        active = key == "overview"
        tab = (f'<button id="{pid}-tab" data-reader-tab="{key}" role="tab" aria-selected="{str(active).lower()}" '
               f'aria-controls="{pid}">{"整图" if active else text(item["key"], pid)}</button>')
        mode = item.get("mode", "detailed")
        attrs = f' data-reader-teaching-mode="{escape(mode)}"'
        for name, attr in (("layout", "panel-layout"), ("reason", "teaching-reason"), ("shared_target", "teaching-target")):
            if item.get(name):
                attrs += f' data-reader-{attr}="{text(item[name], pid)}"'
        parts = []
        for field, role, label, lang in (
            ("caption_original", "caption-original", "原文图注", ""),
            ("caption_zh", "caption-translation", "图注翻译", "zh-CN"),
            ("overview", "summary", "本图概述", "zh-CN"),
            ("finding", "author-conclusion", "作者的结果与判断", "zh-CN"),
        ):
            val = item[field]
            language = f' lang="{lang}"' if lang else ""
            parts.append(f'<div id="{pid}-{role}" data-reader-preserve="{role}"{language}>'
                         f'<h4>{label}</h4>{paragraphs(val if isinstance(val, list) else [val], pid + "-" + role + "-p")}</div>')
        self.figure_data[pid] = item["data"]
        guide = render_teaching({"blocks": item["guide"]}, pid + "-teaching")
        if mode == "shared":
            target = identifier(item["shared_target"])
            guide += f'<p><a href="#{target}" data-reader-return>查阅合讲</a></p>'
        panel = (f'<div class="reader-panel" id="{pid}" data-reader-panel="{key}" role="tabpanel" '
                 f'aria-labelledby="{pid}-tab"{attrs}{"" if active else " hidden"}>'
                 f'<div class="reader-image">{self.image(item["image"], item["alt"], zoom=True)}</div>'
                 f'<div id="{pid}-text" class="reader-text">{"".join(parts)}{guide}</div></div>')
        return tab, panel

    def figure(self, unit):
        key = identifier(unit["id"])
        if not unit["panels"]:
            raise ValueError(f"{key}: provide the overview and any lettered panels")
        tabs, panels = zip(*(self.panel(key, item) for item in unit["panels"]))
        body = (f'<div class="reader-figure" data-reader-figure data-reader-fixed-panels>'
                f'<div class="reader-tabs" role="tablist" aria-label="{text(unit["title"], key)}">{"".join(tabs)}</div>'
                f'{"".join(panels)}</div>')
        return section(key, unit["title"], body, css="reader-result-figure", extras=' data-reader-nav-parent="results"', level=3)

    def manuscript(self):
        d = self.data
        background = paragraphs(d["background"], "background")
        question = f'<p id="background-question" class="report-question" data-highlight-block>{text(d["question"], "question")}</p>'
        if d.get("abstract"):
            background += '<details class="report-source"><summary>摘要</summary>' + paragraphs(d["abstract"], "abstract") + "</details>"
        if d.get("intro_source"):
            background += disclosure(d["intro_source"], "intro-source", "引言原文与译文")
        if not d["results"]:
            raise ValueError("results requires at least one source unit or figure")
        results = "".join(self.figure(unit) if "panels" in unit else self.result_text(unit) for unit in d["results"])
        discussion = paragraphs(d["discussion"], "discussion")
        if d.get("limitations"):
            discussion += "<h3>作者指出的局限</h3>" + paragraphs(d["limitations"], "limitations")
        if d.get("discussion_source"):
            discussion += disclosure(d["discussion_source"], "discussion-source", "讨论原文与译文")
        comments = paragraphs(d["comment"], "comment")
        for index, question_item in enumerate(d.get("questions", []), 1):
            anchor = f"question-{index}"
            question_text = text(question_item["title"], anchor)
            follow = f'<p><a href="#{identifier(question_item["target"])}">回看证据</a></p>' if question_item.get("target") else ""
            comments += (f'<details id="{anchor}" class="report-source"><summary>{question_text}</summary>'
                         f'{paragraphs(question_item["answer"], anchor)}{follow}</details>')
        parts = [
            self.header(), self.author(), section("intro", "研究背景", background + question), self.workflow(),
            section("results", "结果 Results", results, css="reader-results"),
            section("report-summary", "研究总结 Summary", paragraphs(d["summary"], "summary")),
            section("discussion", "讨论与局限 Discussion", discussion),
            section("report-comment", "汇报评议 Comment", comments),
        ]
        if d.get("methods"):
            parts.append(section("methods", "补充方法", paragraphs(d["methods"], "methods")))
        if d.get("cards"):
            cards = []
            for card in d["cards"]:
                key = "concept-" + identifier(card["id"])
                cards.append(f'<details id="{key}" class="reader-card" data-reader-card>'
                             f'<summary>{text(card["title"], key)}</summary>{paragraphs(card["body"], key)}</details>')
            parts.append(section("knowledge", "知识卡", "".join(cards),
                                 extras=' data-reader-card-group', tier="knowledge"))
        if d.get("license_url"):
            parts.append(f'<footer><p><a href="{url(d["article_url"])}">原文及图版</a> · '
                         f'<a href="{url(d["license_url"])}">原文许可</a>。图版裁切，附中文译文和讲解。</p></footer>')
        return '<article data-reader-presentation>\n' + "\n".join(parts) + "\n</article>\n"


def build(args):
    reader = Reader(args.paper)
    manuscript = reader.manuscript()
    presentation_title(manuscript)
    baseline = make_manifest(manuscript)
    args.work.mkdir(parents=True, exist_ok=True)
    content, snapshot, data = (args.work / name for name in ("content.html", "teaching-baseline.json", "figure-data.json"))
    content.write_text(manuscript, encoding="utf-8")
    snapshot.write_text(json.dumps(baseline, ensure_ascii=False, indent=2), encoding="utf-8")
    data.write_text(json.dumps({"panels": reader.figure_data}, ensure_ascii=False, indent=2), encoding="utf-8")
    command = [sys.executable, "-X", "utf8", str(Path(__file__).with_name("build_reader.py")),
               "--content", str(content), "--paper-id", args.paper_id, "--out", str(args.work / "paper-reading-working.html"),
               "--teaching-baseline", str(snapshot)]
    for option, value in (("--figure-data", data if reader.figure_data else None),
                          ("--concepts", args.concepts), ("--reader-url", args.reader_url)):
        if value is not None:
            command.extend((option, str(value)))
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper", type=Path, required=True)
    parser.add_argument("--paper-id", required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--reader-url")
    parser.add_argument("--concepts", type=Path)
    try:
        build(parser.parse_args())
    except (ValueError, TypeError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
