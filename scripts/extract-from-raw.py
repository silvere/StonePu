#!/usr/bin/env python3
"""
extract-from-raw.py — 从 raw/石头.md 解析 250+ 石头品种，生成 Hugo 内容骨架。

用法:
  python3 scripts/extract-from-raw.py [--dry-run] [--overwrite]

默认只创建尚不存在的 markdown 文件，避免覆盖人工精修内容。
--overwrite 强制覆盖（慎用）。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Optional

try:
    from pypinyin import lazy_pinyin, Style
except ImportError:
    sys.stderr.write("ERROR: 缺少依赖 pypinyin，请运行: pip3 install --user pypinyin\n")
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[1]
RAW_MD = ROOT / "raw" / "石头.md"
CONTENT_DIR = ROOT / "content" / "stones"

# 大类章节标题 → 目录 slug
CATEGORY_MAP = {
    "宝石玉石": "gem",
    "石英": "quartz",
    "水晶": "quartz",
    "玛瑙": "quartz",
    "玉髓": "quartz",
    "传统赏石": "ornamental",
    "奇石": "ornamental",
    "矿物晶体": "mineral",
    "化石": "fossil",
    "其他特殊": "special",
    "陨石": "special",
    "印章石": "special",
    "岩石与其他": "special",
}

# 字段名（中文）→ frontmatter key 映射
FIELD_MAP = {
    "别称": "aliases_raw",
    "英文": "aliases_raw",
    "类别": "_skip",
    "成分": "composition",
    "硬度": "hardness_raw",
    "晶系": "crystal_system",
    "密度": "density_raw",
    "折射率": "refractive_index",
    "产地": "origin_raw",
    "子品种": "subvariants_raw",
    "按颜色品种": "subvariants_raw",
    "按产状": "subvariants_raw",
    "外观": "appearance",
    "品鉴": "identification_raw",
    "品鉴提示": "identification_raw",
    "价格": "price_raw",
    "市场占比": "market_raw",
    "种水分级与价格": "price_raw",
    "盘玩": "play_raw",
    "盘玩提示": "play_raw",
    "文化": "culture",
}

# 已存在的精修文件（不应被覆盖）
ALREADY_CURATED = set()  # 运行时动态扫描


def slugify(name: str) -> str:
    """中文石头名 → kebab-case 拼音 slug。"""
    # 取主名（去掉括号内的别称/英文）
    name = re.sub(r"[（(].+?[)）]", "", name).strip()
    # 已有英文则用英文
    if re.match(r"^[A-Za-z][A-Za-z0-9 _-]*$", name):
        return name.lower().replace(" ", "-").replace("_", "-")
    # 处理多名拼接 (X/Y、A,B) → 取第一个
    name = re.split(r"[/、，,]", name)[0].strip()
    parts = lazy_pinyin(name, style=Style.NORMAL)
    slug = "-".join(p for p in parts if p).lower()
    slug = re.sub(r"[^a-z0-9-]", "", slug)
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug or "unknown"


def detect_category(title_line: str) -> Optional[str]:
    """从 ### 二、石英类大家族 这类标题里提取 category key。"""
    for keyword, cat in CATEGORY_MAP.items():
        if keyword in title_line:
            return cat
    return None


def parse_stones(text: str) -> list[dict]:
    """切分 raw md 为单石数据列表。"""
    lines = text.splitlines()
    stones: list[dict] = []
    current_category: Optional[str] = None
    current_stone: Optional[dict] = None

    for line in lines:
        if line.startswith("### "):
            cat = detect_category(line)
            if cat:
                current_category = cat
            continue

        # 单石标题：#### 【XXX】 或 #### 【XXX】简短描述
        m = re.match(r"^####\s*【([^】]+)】(.*)$", line)
        if m:
            if current_stone:
                stones.append(current_stone)
            raw_name = m.group(1).strip()
            inline_desc = m.group(2).strip()
            current_stone = {
                "raw_name": raw_name,
                "category": current_category or "gem",
                "fields": {},
                "extra_lines": [],
                "inline_desc": inline_desc,
            }
            continue

        if current_stone is None:
            continue

        # 跳过其他 heading
        if line.startswith("#"):
            if current_stone:
                stones.append(current_stone)
                current_stone = None
            continue

        # 字段行：- **字段**：值  或  - **字段**: 值
        fm = re.match(r"^\s*-\s*\*\*([^*]+)\*\*\s*[:：]\s*(.+)$", line)
        if fm:
            field_name = fm.group(1).strip()
            value = fm.group(2).strip()
            key = FIELD_MAP.get(field_name, None)
            if key and key != "_skip":
                # 多次出现的字段合并
                existing = current_stone["fields"].get(key, "")
                if existing:
                    current_stone["fields"][key] = existing + " | " + value
                else:
                    current_stone["fields"][key] = value
            else:
                current_stone["extra_lines"].append(line.strip())
            continue

        if line.strip():
            current_stone["extra_lines"].append(line.strip())

    if current_stone:
        stones.append(current_stone)

    return stones


def parse_origin(raw: str) -> list[dict]:
    """产地字符串 → [{name, note}]。"""
    if not raw:
        return []
    raw = re.sub(r"[（(]([^)）]+)[)）]", r"|\1", raw)
    parts = re.split(r"[、，,；;]", raw)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if "|" in p:
            name, note = p.split("|", 1)
            out.append({"name": name.strip(), "note": note.strip()})
        else:
            out.append({"name": p, "note": ""})
    return out


def parse_hardness(raw: str) -> Optional[str]:
    """硬度 '7–7.5；玻璃光泽' → '7-7.5'。"""
    if not raw:
        return None
    m = re.match(r"^([\d.]+(?:\s*[-–~]\s*[\d.]+)?)", raw)
    return m.group(1).replace(" ", "") if m else None


def parse_density(raw: str) -> Optional[str]:
    if not raw:
        return None
    m = re.match(r"^([\d.]+)", raw)
    return m.group(1) if m else None


def parse_play(raw: str) -> Optional[int]:
    """盘玩 '★★★（圆珠手串常见）' → 3"""
    if not raw:
        return None
    return raw.count("★") or None


def parse_aliases(raw: str) -> list[str]:
    if not raw:
        return []
    raw = raw.split("；")[0].split(";")[0]
    parts = re.split(r"[、，,/]", raw)
    return [a.strip() for a in parts if a.strip()]


def yaml_str(s: str) -> str:
    """YAML 单引号安全转义。"""
    if s is None:
        return "''"
    s = str(s).strip()
    if not s:
        return "''"
    # 若含双引号或冒号，用单引号包裹，并把单引号转义
    needs_quote = any(c in s for c in [':', '"', "'", '#', '&', '*', '!', '|', '>', '%', '@', '`', '\n'])
    if needs_quote:
        return "'" + s.replace("'", "''") + "'"
    return s


def build_frontmatter(stone: dict) -> dict:
    """把 raw fields 转化为 frontmatter 字典。"""
    fields = stone["fields"]
    raw_name = stone["raw_name"]
    # 主名：去掉括号注解
    name = re.sub(r"[（(].+?[)）]", "", raw_name).strip()
    slug = slugify(raw_name)

    aliases_raw = fields.get("aliases_raw", "")
    aliases = parse_aliases(aliases_raw)
    # 若 raw_name 带括号别称，也加进去
    paren = re.findall(r"[（(]([^)）]+)[)）]", raw_name)
    for p in paren:
        for a in re.split(r"[、，,/]", p):
            a = a.strip()
            if a and a not in aliases and a != name:
                aliases.append(a)

    fm: dict = {
        "name": name,
        "slug": slug,
        "aliases": aliases,
        "category": stone["category"],
    }
    if comp := fields.get("composition"):
        fm["composition"] = comp
    if cs := fields.get("crystal_system"):
        fm["crystal_system"] = cs
    if h := parse_hardness(fields.get("hardness_raw", "")):
        fm["hardness"] = h
    if d := parse_density(fields.get("density_raw", "")):
        fm["density"] = d
    if ri := fields.get("refractive_index"):
        fm["refractive_index"] = ri
    if origins := parse_origin(fields.get("origin_raw", "")):
        fm["origin"] = origins
    if app := fields.get("appearance"):
        fm["appearance"] = app
    if play := parse_play(fields.get("play_raw", "")):
        fm["play_score"] = play
    if cult := fields.get("culture"):
        fm["culture"] = cult

    # 价格作为 text 字段，等人工后期再结构化
    if price := fields.get("price_raw"):
        fm["price_2025"] = {
            "text": price,
            "confidence": "medium",
            "source": "raw/石头.md (待人工核对)",
        }

    fm["status"] = "stub"
    fm["updated"] = "2026-05-31"
    return fm


def serialize_frontmatter(fm: dict) -> str:
    """生成 YAML frontmatter 文本。"""
    out = ["---"]
    for k, v in fm.items():
        if v is None or v == "" or v == []:
            continue
        if isinstance(v, list):
            if not v:
                continue
            # 若元素是 dict（origin 数组），用 flow 风格
            if v and isinstance(v[0], dict):
                out.append(f"{k}:")
                for item in v:
                    parts = ", ".join(f"{ik}: {yaml_str(iv)}" for ik, iv in item.items() if iv)
                    out.append(f"  - {{ {parts} }}")
            else:
                items = ", ".join(yaml_str(x) for x in v)
                out.append(f"{k}: [{items}]")
        elif isinstance(v, dict):
            out.append(f"{k}:")
            for ik, iv in v.items():
                out.append(f"  {ik}: {yaml_str(iv)}")
        elif isinstance(v, (int, float)):
            out.append(f"{k}: {v}")
        else:
            out.append(f"{k}: {yaml_str(v)}")
    out.append("---")
    return "\n".join(out)


def build_body(stone: dict) -> str:
    """生成 markdown 正文。"""
    lines = []
    extra = [l for l in stone["extra_lines"] if l.strip()]
    if extra:
        lines.append("## 补充资料（待整理）")
        lines.append("")
        lines.append("以下为 raw/石头.md 中尚未结构化的原始资料，待人工整理为正文：")
        lines.append("")
        for l in extra[:20]:  # 最多 20 行避免太长
            lines.append(f"> {l}")
        lines.append("")
    if stone.get("inline_desc"):
        lines.insert(0, stone["inline_desc"])
        lines.insert(1, "")
    if not lines:
        lines = [
            f"> 此石头资料正在整理中。如有补充欢迎 [GitHub PR](https://github.com/silvere/StonePu/pulls)。",
            "",
        ]
    return "\n".join(lines).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true", help="只打印不写入")
    ap.add_argument("--overwrite", action="store_true", help="强制覆盖已存在的非 stub 文件")
    ap.add_argument("--filter", help="只处理名字包含 keyword 的石头")
    args = ap.parse_args()

    if not RAW_MD.exists():
        sys.exit(f"raw 文件不存在: {RAW_MD}")

    text = RAW_MD.read_text(encoding="utf-8")
    stones = parse_stones(text)
    print(f"解析到 {len(stones)} 个石头条目")

    # 扫已存在的非 stub 文件，按 name 字段 + aliases 收集已精修条目
    existing_curated_names: set[str] = set()
    for md in CONTENT_DIR.glob("**/*.md"):
        content = md.read_text(encoding="utf-8")
        if "status: stub" in content:
            continue
        m = re.search(r"^name:\s*(.+)$", content, re.M)
        if m:
            existing_curated_names.add(m.group(1).strip().strip("'\""))
        for am in re.findall(r"^aliases:\s*\[([^\]]+)\]", content, re.M):
            for a in am.split(","):
                existing_curated_names.add(a.strip().strip("'\""))

    created = updated = skipped = 0
    used_slugs: dict[str, str] = {}  # slug -> filename, 用于去重
    for stone in stones:
        if args.filter and args.filter not in stone["raw_name"]:
            continue
        fm = build_frontmatter(stone)
        slug = fm["slug"]
        cat = fm["category"]

        # 跳过已精修
        if fm["name"] in existing_curated_names and not args.overwrite:
            skipped += 1
            print(f"  [skip] {cat}/{slug}.md（{fm['name']} 已精修）")
            continue

        # slug 冲突去重
        if slug in used_slugs and used_slugs[slug] != fm["name"]:
            base = slug
            n = 2
            while f"{base}-{n}" in used_slugs:
                n += 1
            slug = f"{base}-{n}"
            fm["slug"] = slug
        used_slugs[slug] = fm["name"]
        out_path = CONTENT_DIR / cat / f"{slug}.md"

        body = build_body(stone)
        content = serialize_frontmatter(fm) + "\n\n" + body

        if args.dry_run:
            print(f"  [dry-run] {cat}/{slug}.md ({len(content)} bytes)")
            continue

        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path.exists():
            updated += 1
            verb = "update"
        else:
            created += 1
            verb = "new"
        out_path.write_text(content, encoding="utf-8")
        print(f"  [{verb}] {cat}/{slug}.md → {fm['name']}")

    print(f"\n完成: 新建 {created} · 更新 {updated} · 跳过精修 {skipped}")


if __name__ == "__main__":
    main()
