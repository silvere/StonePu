# 贡献指南

## 新增一颗石头

1. 在对应分类目录下创建 markdown：`content/stones/<cat>/<slug>.md`
   - `<cat>` ∈ `gem | quartz | ornamental | mineral | fossil | special`
   - `<slug>` 全小写、kebab-case、英文/拼音（如 `green-phantom`、`hetian-jade`）
2. 复制下面的模板填写
3. 把图片放到 `static/images/stones/<slug>-01.webp`（≤ 1MB，4:3 比例最佳）
4. 跑 `hugo server` 本地预览
5. 提 PR

## frontmatter 字段规范

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | string | ✅ | 中文名（如 钻石、和田玉） |
| `slug` | string | ✅ | URL slug，全小写 |
| `aliases` | list[string] |  | 别称、英文名、市场俗称 |
| `category` | enum | ✅ | gem / quartz / ornamental / mineral / fossil / special |
| `subcategory` | string |  | 子类（如"软玉·透闪石"） |
| `composition` | string |  | 化学成分（含化学式） |
| `crystal_system` | string |  | 晶系 |
| `hardness` | number/string | ✅ | 莫氏硬度，可为范围"6-6.5" |
| `density` | number |  | g/cm³ |
| `refractive_index` | string |  | 折射率 |
| `origin` | list[{name, note?}] | ✅ | 主要产地 |
| `appearance` | string |  | 外观描述 |
| `identification` | list[string] |  | 品鉴鉴别要点 |
| `price_2025` | object |  | 见下 |
| `play_score` | int 1-5 | ✅ | 盘玩适配度 |
| `play_notes` | string |  | 盘玩养护说明 |
| `culture` | string |  | 文化背景 |
| `images` | list[{src, credit?, type?}] |  | 图片列表 |
| `related` | list[string] |  | 相关石头的 slug 列表 |
| `updated` | date | ✅ | YYYY-MM-DD |
| `status` | enum | ✅ | full（已精修） / stub（待补） |

### price_2025 子字段

```yaml
price_2025:
  range_cny: [10000, 300000]    # 价格区间，或省略
  per: 克拉                       # 单位
  text: "详细文字描述"             # 不规则定价用 text 字段
  confidence: high               # high / medium / low
  source: Rapaport / 戴比尔斯     # 来源
  notes: "补充说明"
```

**confidence 分级**：
- `high` — 权威报价表（钻石 Rapaport、培育钻 IGI 等）
- `medium` — 商家科普价、电商均价（翡翠、和田玉等）
- `low` — 市场极不透明（陨石、矿物晶体、灵璧赏石）

## YAML 引号规则（重要）

中文里嵌套双引号会破坏 YAML 解析，请用**单引号**包裹：

```yaml
# ❌ 错误：YAML 解析失败
identification:
  - "**音律**：故宫旧藏《云林石谱》载"叩之锵然""

# ✅ 正确：用单引号外层
identification:
  - '**音律**：故宫旧藏《云林石谱》载"叩之锵然"'
```

## slug 命名规则

- 全小写 ASCII，kebab-case
- 优先使用英文常用名（diamond、ruby、emerald、jadeite）
- 中文石头使用拼音（hetian-jade、lingbi-stone、nanhong）
- 避免缩写歧义（用 `green-phantom` 而非 `gp`）
- 一旦确定不要修改（会破坏外链）

## 价格更新

frontmatter 中 `updated` 字段应反映最后一次内容修订。系统会自动对超过 18 个月未更新的价格信息显示「价格可能已过期」徽章。

季度数据快照通过 `git tag v2026-Q2` 形式打标签，方便追溯。

## 图片版权

当前阶段（自用站）暂不严格审计图片来源。但建议：

- 优先 Wikimedia Commons CC-BY 图片
- Unsplash 商用图
- 自己拍摄的实物图
- 避免微信公众号、淘宝商品图等版权风险高的来源

后期社区化时会引入图片版权审计 CI。

## 关联石头（related）

`related` 字段用于"相似/易混石头对比"。常用对照组：

- `diamond` ↔ `cultured-diamond` ↔ `zircon` ↔ `moissanite`
- `hetian-jade` ↔ `jadeite` ↔ `xiu-jade` ↔ `dushan-jade`
- `nanhong` ↔ `zhanguohong` ↔ `xueshan-agate`
- `lingbi-stone` ↔ `taihu-stone` ↔ `ying-stone` ↔ `kun-stone`

## 校验本地修改

```bash
# 1. Hugo 构建无错
hugo --gc

# 2. 字段校验（脚本待加）
python3 scripts/validate-frontmatter.py

# 3. 视觉验证
hugo server
# 访问 http://localhost:1313/stones/<your-slug>/
```
