# CLAUDE.md

本项目级指引面向 Claude Code（claude.ai/code）使用。

## 项目定位

StonePu 是中文圈手玩石头知识库，目标覆盖六大类 250+ 石头品种。差异化重点：**手玩盘玩 + 产地人文 + 中文圈本地化**。

## 核心命令

```bash
# 本地预览（默认 :1313，与 blog 冲突时用其他端口）
hugo server -D --port 1314

# 生产构建
hugo --gc --minify

# 重新生成所有 stub 骨架（不覆盖已精修内容）
python3 scripts/extract-from-raw.py

# 只重生成包含某关键词的石头
python3 scripts/extract-from-raw.py --filter 翡翠
```

## 文件组织

```
content/stones/<cat>/<slug>.md   单石内容
data/categories.yaml             分类元数据
layouts/                         Hugo 模板
assets/css/main.css              宣纸中国风样式（移植自 raw HTML）
assets/js/filter.js              卡片过滤/搜索/lightbox
scripts/extract-from-raw.py      从 raw/石头.md 生成骨架
raw/                             原始研究素材（保留不删）
```

## 加石头工作流

当用户说"加一颗 XX 石"：

1. 检查 `content/stones/**/*.md` 是否已存在（按 `name` 字段或 aliases 匹配）
2. 参考 `raw/石头.md` 中的相关条目
3. 选择正确的 category 目录
4. 按 `CONTRIBUTING.md` 的 frontmatter 规范创建文件
5. 跑 `hugo --gc` 验证 YAML 无报错
6. 复制相关 raw HTML 卡片的图片到 `static/images/stones/<slug>-01.webp`（如有）

## YAML 陷阱

中文双引号嵌套会破坏 YAML 解析。**用单引号外层**：

```yaml
identification:
  - '**音律**：故宫旧藏《云林石谱》载"叩之锵然，声若金玉"'  # ✅
  - "**音律**：故宫旧藏《云林石谱》载"叩之锵然""              # ❌ 解析失败
```

## 已精修 vs stub

- `status: full` — 人工精修过，内容完整可发布
- `status: stub` — 自动从 raw md 生成的骨架，待人工补全

`scripts/extract-from-raw.py` 默认按 `name` 字段检查已精修条目，不覆盖。

## 部署

- 仓库：`github.com/silvere/StonePu`
- 部署：Cloudflare Pages（自动构建主分支）
- 域名：`stonepu.pages.dev`（后续可绑定自定义域名）

## 与 blog 项目的关系

StonePu 和 `~/Code/blog` 同栈（Hugo + Cloudflare Pages），但完全独立。可以在 StonePu 的盘玩心得 / 选购攻略写成博客文章后，单独推到 blog 项目。

## 不要做

- 不要修改 `raw/` 目录下的文件（原始素材保留）
- 不要把 stub 文件直接当 full 发布（信息不准）
- 不要用 site.Data，已迁移到 hugo.Data（Hugo 0.156+ 弃用警告）
- 不要在 frontmatter 字符串里嵌套同种引号

## 长期路线图

- Sprint 1（当前）：250 颗 stub 骨架 + 80 颗精修 + 上线
- Sprint 2：产地地图（Leaflet）+ 盘玩专栏 + 价格过期警告
- Sprint 3：易混对比页 + PageFind 站内搜索 + Wikimedia 自动补图
