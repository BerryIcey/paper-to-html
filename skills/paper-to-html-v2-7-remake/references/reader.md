# 页面与装配

整页使用自带蓝白样式、左侧目录和默认可读的 Results。图组切换时外层白框宽高一致。一般图左文右，时间轴或多列轨迹上图下文。密集图可扩大左列，简单图按标注可读所需限制宽度。图像保持比例，长文字在框内滚动。点原图或使用键盘打开预览，图下直接放数据说明。

## 原图

从 PDF 分别裁整图和面板，矢量图用 PyMuPDF 直接渲染，位图能无损提取时优先提取。命令 `python scripts/render_figure.py PAPER --page N --clip X0 Y0 X1 Y1 --dpi 450 --out PANEL.png` 使用从 1 开始的页码和 PDF 坐标。裁区保留面板字母、坐标、刻度、单位、标注、统计符号和共享图例。查看原尺寸和网页显示，核对邻图碎片、最小字以及译读提到的点。

## 定稿格式

复制 [paper.json](../assets/templates/paper.json) 到工作目录，填写 UTF-8 JSON。图像路径相对于稿件，支持 PNG、JPEG 和 WebP。刊期按来源精度用 YYYY、YYYY-MM 或 YYYY-MM-DD，`title_zh` 及 `short_title` 按需填。主 PI 填已核实的资料，可选 `portrait`、`portrait_credit`、`publication_count`。代表作用 `label`、`title`、`description`、`url`。无肖像时用文字布局。

- 背景、总结、讨论、局限和评议为段落数组。可选 `abstract` 与 `methods` 也用段落数组。Workflow 步骤用 `title`、`detail`、`target`，目标写图或面板 ID，例如 `fig3-e`。步骤按需附 `image` 与 `alt`。
- 可选 `intro_source` 和 `discussion_source` 含 `original`／`translation` 对应段落数组，以及可选的 `title`。`questions` 列表中的备问用 `title`、`answer` 段落及可选 `target`。
- `results` 按实际阅读顺序放正文单元和图组。正文用 `id`、`title`、`original`、`translation`，后两项是对应段落数组。可加 `explanation` 和目录归属 `figure`，例如 `fig3`。图组用 `id`、`title`、`panels`，第一项为 `overview`，随后按原图顺序填字母面板。
- 面板用 `key`、`image`、`alt`、`caption_original`、`caption_zh`、`overview`、`finding`、`guide` 和 `data`。带读短块 `guide` 可用 `{"text":"…"}`、`{"items":["…"]}` 或 `{"table":{"headers":["…"],"rows":[["…"]]}}`，可加 `title`。数据说明 `data` 写 `source_locator` 和 `layers`，每层填 `data`、`processing`，按需填 `label`。布局可选 `stacked`、`wide-image`、`compact-image`。简讲用 `mode:"brief"` 和 `reason`；合讲用 `mode:"shared"`、`reason`、`shared_target`。
- 知识卡用 `id`、`title` 和 `body`（段落数组）。用 `--concepts` 加载核对后的术语清单。例如 `{"domain":"biology","concepts":[{"id":"vaf","aliases":["VAF"],"decision":"core","category":"concept","target":"concept-vaf"}]}`。按需用 `scope_ids` 限定文本块以消歧。生物学类别键为 `gene-protein`、`method`、`regulatory`、`cell-type`、`concept`。其他领域填 `domain:"nonbiology"` 及本文的 `legend`，各项用 `id`、`label`、`color`。

```sh
python scripts/build_paper.py --paper work/paper.json --paper-id PAPER-ID --work work/reader --reader-url http://127.0.0.1:PORT/paper-reading.html
```

工具保存定稿 `content.html`、图数据清单、定稿基线与工作页。只精读指定图但仍做组会页时，照样填写结构稿，将 Results 限在指定范围。特殊公式、复杂对照、续改或只交付图文片段时，可直接编辑定稿 HTML，再用[交付与验收](delivery.md)的底层装配命令。全篇有 `article[data-reader-presentation]`，图号、面板、术语卡和笔记定位使用稳定 ID。
