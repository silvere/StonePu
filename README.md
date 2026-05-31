# 石谱 · StonePu

> **中文圈最全面的手玩石头知识库** — 覆盖六大类 250+ 石头品种，专注手玩盘玩、产地人文与品鉴细节。

[![Built with Hugo](https://img.shields.io/badge/built%20with-Hugo-FF4088.svg)](https://gohugo.io/)
[![Deployed on Cloudflare Pages](https://img.shields.io/badge/deploy-Cloudflare%20Pages-F38020.svg)](https://pages.cloudflare.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 这是什么

StonePu 试图成为**中文圈手玩石头领域最全面、最专业的知识库**。区别于国际权威如 [mindat.org](https://www.mindat.org/)（矿物百科）和 [GIA](https://www.gia.edu/gem-encyclopedia)（宝石学），本项目专注：

- 🔍 **手玩 / 盘玩赛道**：盘玩适配度评分、手感、包浆养护、接鲜 / 退堤
- 🗺️ **产地人文**：每石标 GPS 产区、采掘史、贫人点、文化典故
- 💰 **市场行情**：分级置信度（权威 / 商家科普 / 市场混乱）+ 季度更新机制
- 🇨🇳 **中文圈本地化**：南红、战国红、灵璧、寿山等中国传统石种的深度覆盖

## 站点结构

```
/                     首页（卡片网格 + 过滤器）
/stones/<slug>/       单石详情页
/categories/<cat>/    分类页（宝石玉石/水晶石英/...）
/origins/<region>/    单产地页
/play-guide/          盘玩主题专栏
/identify/            品鉴速查
/glossary/            术语表
```

## 石头数据模型（frontmatter）

每颗石头对应一个 markdown 文件，例如 `content/stones/gem/diamond.md`：

```yaml
---
name: 钻石                       # 中文名
slug: diamond                    # URL slug
aliases: [金刚石, Diamond]
category: gem                    # gem | quartz | ornamental | mineral | fossil | special
composition: 碳 (C)
hardness: 10
origin:
  - { name: 南非, note: "戴比尔斯主要矿区" }
appearance: 无色透明为主，极强金刚光泽...
identification:
  - 4C 标准：克拉/颜色/净度/切工
price_2025:
  range_cny: [20000, 240000]
  per: 克拉
  confidence: high              # high | medium | low
  source: Rapaport
play_score: 1                   # 1-5 盘玩适配度
play_notes: 镶嵌为主，不属盘玩品类
culture: 4 月生辰石，象征永恒爱情
related: [cultured-diamond, zircon]
updated: 2026-05-31
status: full                    # full | stub
---

正文：深度内容、产地故事、盘玩心得…
```

## 本地开发

```bash
# 依赖
brew install hugo

# 启动 dev server
hugo server -D

# 生产构建
hugo --gc --minify
```

## 内容贡献

加一颗石头 = 一个 markdown 文件 + 一张图 + 一个 PR。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

```bash
# 1. 复制模板
cp content/stones/gem/diamond.md content/stones/<cat>/<slug>.md

# 2. 编辑 frontmatter 和正文

# 3. 本地预览
hugo server

# 4. 提交 PR
```

## raw 内容来源

`raw/` 目录保留原始研究素材：

- `石头.md` — 250+ 品种结构化研究报告，按"十维卡片"组织（名称/类别/成分/硬度/产地/外观/品鉴/价格/盘玩/文化）
- `石谱-手玩石头知识库-扩展版.html` — 49 张卡片的中国风网站初版（作为视觉参考）

新增品种或更新数据时优先参考 raw 资料。`scripts/extract-from-raw.py` 可一键从 raw md 重新生成所有 stub 骨架（不覆盖已精修内容）。

## 长期维护机制

1. **加一颗 = 一 PR**：`.github/ISSUE_TEMPLATE/new-stone.yml` 是结构化表单
2. **CI 自动校验**：`scripts/validate-frontmatter.py` 拦截字段缺失/slug 重复
3. **价格过期警告**：超 18 个月未更新自动标红
4. **季度数据快照**：每季度 `git tag v2026-Q2`，方便价格行情追溯
5. **自动化抓手**（路线图）：每月扫 Wikimedia 补图、每季度抓权威报价

## 致谢

- 数据基础来自社区研究与公开市场资料
- 视觉设计灵感来源于中国传统宣纸 + 印章美学
- 项目主张"看货议价、认准证书"，不构成投资建议

## License

MIT
