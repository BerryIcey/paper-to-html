# 真实论文公开案例

[打开成品预览](https://berryicey.github.io/paper-to-html/)

当前预览是 Watson 等的《急性髓系白血病确诊前数年的演化动力学》，包含汇报主线、连续结果、中文译文、五张主图的 34 个整图及小图视图和知识卡。[Nature 原文](https://doi.org/10.1038/s41586-026-11269-x) · [许可与改编署名](../THIRD_PARTY_NOTICES.md)

公开版复用通过核对的成品文字和图版，原图资源按字节外置并记录哈希。访客的随手记草稿保存在当前浏览器。作者页采用文字介绍，论文和 PDF 从期刊入口访问。

## 验收与替换

提交前按 `site/attribution.json` 核对论文引用、开放许可、HTML 和图像哈希。公开站点只部署 `site/`。用下面两条命令检查静态文件及真实浏览器交互：

```sh
python -X utf8 scripts/validate_public_site.py
node scripts/test_public_preview.cjs
```

浏览器测试覆盖视口宽度变化、图框尺寸、面板切换、缩放平移、知识卡返回、标黄和浏览器草稿。它不写入作者项目的真实队列。通过 `PLAYWRIGHT_MODULE` 与 `READER_BROWSER_EXECUTABLE` 可使用本地运行环境。

后续替换时保留同一预览网址，更新页面、图片及署名清单。主分支的检查通过后触发 Pages 部署。上一版 Mulet-Lazaro 等的案例可从 [v2.6 快照](https://github.com/BerryIcey/paper-to-html/tree/v2.6/site)回查。
