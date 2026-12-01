# 交付与验收

## 验收定稿

- **按论文核对。** 核对核心原文与译文、每个图的轴、图例、关键比较、作者结论和局限。口头走读，确认听众能说出做法、结果和还值得追问的问题。
- **按网页核对。** 在桌面浏览器从页首读到 Comment，确认署名直接显示，图文同步且文字能滚到末尾。切换同组全部面板，检查白框大小、图表清晰度和窄窗口边界。测试 Workflow 跳图、点图及键盘放大、知识卡返回、标黄撤销及术语颜色。
- **按项目核对。** 用独立测试队列保存一条笔记后读回。正式入口应与验收的工作稿一致，原 PDF 可打开。分别记录内容、界面与服务的实测范围和缺项。

## 装配自定义定稿

结构化稿件由 `build_paper.py` 完成下面两步。编辑 HTML 时从修订后的定稿重新审核并生成基线。

```sh
python scripts/teaching_contract.py --html work/content.html --snapshot work/teaching-baseline.json
python scripts/build_reader.py --content work/content.html --paper-id PAPER-ID --out work/paper-reading-working.html --teaching-baseline work/teaching-baseline.json --reader-url http://127.0.0.1:PORT/paper-reading.html
```

按需要追加 `--concepts`、`--concept-report`、`--figure-data`。定稿基线比较顺序、文字、数字、表格和显式隐藏状态。它检查装配前后的保真，学术内容由论文核对和走读确认。现有旧页或仅做局部图文片段时，装配追加 `--existing-or-excerpt`。

## 固定入口

在项目输出目录放好 `source-paper.pdf`，复制 [服务组件](../assets/reader-components)中的两个 Python 服务脚本。先在测试目录验收，正式发布使用同一工作稿和基线。

```sh
python scripts/publish_reader.py --root OUTPUT --source work/reader/paper-reading-working.html --title PAPER-TITLE --teaching-baseline work/reader/teaching-baseline.json
python OUTPUT/reader_supervisor.py --root OUTPUT --port PORT
```

交付 `http://127.0.0.1:PORT/paper-reading.html`。通过 `/api/health`、阅读入口及 PDF 响应核对正式服务。桌面快捷方式可指向同一地址。Python 负责装配与服务，PyMuPDF 用于裁 PDF，可选浏览器脚本需要 Node.js、Playwright 及浏览器。
