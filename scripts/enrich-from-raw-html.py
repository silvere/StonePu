#!/usr/bin/env python3
"""
enrich-from-raw-html.py
从 raw/石谱-手玩石头知识库-扩展版.html 解析 89 张完整卡片：
  1. 提取每张主图 base64 → 落地为 static/images/stones/<slug>-01.jpg
  2. 提取 dt/dd 字段 → 增补到对应石头 md 的正文里
  3. 写入 images frontmatter 字段（保留人工精修的其他字段）

不会破坏已有 status:full 文件的 frontmatter，只追加正文。
"""

from __future__ import annotations
import base64
import re
import sys
from pathlib import Path

try:
    from bs4 import BeautifulSoup
    from pypinyin import lazy_pinyin
except ImportError:
    sys.exit("缺少依赖：pip3 install --user beautifulsoup4 lxml pypinyin")

ROOT = Path(__file__).resolve().parents[1]
RAW_HTML = ROOT / "raw" / "石谱-手玩石头知识库-扩展版.html"
CONTENT_DIR = ROOT / "content" / "stones"
IMG_DIR = ROOT / "static" / "images" / "stones"

# data-cat → category key 映射
CAT_MAP = {
    "宝石玉石": "gem",
    "水晶石英": "quartz",
    "传统赏石": "ornamental",
    "矿物晶体": "mineral",
    "化石": "fossil",
    "陨石": "special",
    "印章石": "special",
    "其他": "special",
    "陨石·印章·其他": "special",
}


def slugify(name: str) -> str:
    name = re.sub(r"[（(].+?[)）]", "", name).strip()
    name = re.split(r"[/、，,]", name)[0].strip()
    if re.match(r"^[A-Za-z][A-Za-z0-9 _-]*$", name):
        return name.lower().replace(" ", "-")
    parts = lazy_pinyin(name)
    slug = "-".join(p for p in parts if p).lower()
    slug = re.sub(r"[^a-z0-9-]", "", slug)
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug or "unknown"


def name_index() -> dict[str, Path]:
    """扫所有现有 md：name + aliases → 文件路径。"""
    idx: dict[str, Path] = {}
    for md in CONTENT_DIR.glob("**/*.md"):
        text = md.read_text(encoding="utf-8")
        m = re.search(r"^name:\s*(.+)$", text, re.M)
        if m:
            idx[m.group(1).strip().strip("'\"")] = md
        for am in re.findall(r"^aliases:\s*\[([^\]]+)\]", text, re.M):
            for a in am.split(","):
                a = a.strip().strip("'\"")
                if a:
                    idx.setdefault(a, md)
    return idx


def detect_category(card) -> str:
    raw_cat = card.get("data-cat", "")
    for k, v in CAT_MAP.items():
        if k in raw_cat:
            return v
    return "gem"


def extract_card_fields(card) -> dict:
    """从 .card-body 的 dl 里提取 dt:dd 字段。"""
    fields: dict[str, str] = {}
    dl = card.select_one(".card-body dl")
    if not dl:
        return fields
    current_dt = None
    for el in dl.children:
        if getattr(el, "name", None) == "dt":
            current_dt = el.get_text(strip=True)
        elif getattr(el, "name", None) == "dd" and current_dt:
            text = el.get_text(" ", strip=True)
            fields[current_dt] = fields.get(current_dt, "")
            fields[current_dt] = (fields[current_dt] + " " + text).strip()
    return fields


def update_md(md_path: Path, fields: dict, img_filename: str, raw_name: str, sub: str, origin_attr: str, play_attr: str, category: str):
    """更新 md：images frontmatter + 正文增补"""
    if md_path.exists():
        text = md_path.read_text(encoding="utf-8")
    else:
        # 新建
        fm_lines = [
            "---",
            f"name: {raw_name}",
            f"slug: {slugify(raw_name)}",
            f"category: {category}",
        ]
        if sub:
            fm_lines.append(f"subcategory: {sub}")
        if origin_attr:
            origins = [o.strip() for o in re.split(r"[、，,；;]", origin_attr) if o.strip()]
            fm_lines.append("origin:")
            for o in origins:
                fm_lines.append(f"  - {{ name: '{o}' }}")
        if play_attr:
            try:
                fm_lines.append(f"play_score: {int(play_attr)}")
            except ValueError:
                pass
        fm_lines.append(f"images:")
        fm_lines.append(f"  - {{ src: {img_filename}, credit: raw-html, type: real }}")
        fm_lines.append("status: stub")
        fm_lines.append("updated: 2026-05-31")
        fm_lines.append("---")
        text = "\n".join(fm_lines) + "\n"
        md_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. 更新 images 字段：插入 raw HTML 提取的图
    if "images:" not in text:
        # 找到 frontmatter 结束位置插入
        end = text.find("\n---", 3)  # 跳过开头 ---
        if end > 0:
            text = (
                text[:end]
                + f"\nimages:\n  - {{ src: {img_filename}, credit: raw-html, type: real }}"
                + text[end:]
            )
    else:
        # 已有 images：判断里面是否只是 placeholder，是的话替换
        if "_default.svg" in text or "placeholder" in text:
            text = re.sub(
                r"images:\s*\n(\s+- \{[^}]+\}\n)+",
                f"images:\n  - {{ src: {img_filename}, credit: raw-html, type: real }}\n",
                text,
                count=1,
            )
        # 否则保留已有 images（人工配的图优先）

    # 2. 在正文末尾追加 raw HTML 卡片信息（避免重复追加）
    marker = "<!-- raw-html-import -->"
    if marker not in text:
        body_extra = ["", "", marker, "## raw-HTML 卡片资料（自动导入）", ""]
        for dt, dd in fields.items():
            body_extra.append(f"- **{dt}** {dd}")
        body_extra.append("")
        text += "\n".join(body_extra) + "\n"

    md_path.write_text(text, encoding="utf-8")


def main():
    if not RAW_HTML.exists():
        sys.exit(f"raw HTML 不存在: {RAW_HTML}")
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    print(f"解析 {RAW_HTML} ...")
    soup = BeautifulSoup(RAW_HTML.read_text(encoding="utf-8"), "lxml")
    cards = soup.select("article.card")
    print(f"找到 {len(cards)} 张卡片\n")

    idx = name_index()
    print(f"已有 stone md：{len(idx)} 个 name/alias 索引\n")

    enriched = 0
    new_files = 0
    img_saved = 0
    not_matched: list[str] = []

    for card in cards:
        raw_name = card.get("data-name", "").strip()
        if not raw_name:
            continue
        sub = card.get("data-sub", "").strip()
        origin_attr = card.get("data-origin", "").strip()
        play_attr = card.get("data-play", "").strip()
        category = detect_category(card)

        # 找对应 md：先精确，后模糊（去括号去斜杠等）
        md_path: Path | None = idx.get(raw_name)
        if not md_path:
            # 拆分各种别名形式：南红玛瑙 / 三叶虫（燕子石） / 戈壁石/风凌石
            candidates = [raw_name]
            cleaned = re.sub(r"[（(].+?[)）]", "", raw_name).strip()
            if cleaned and cleaned != raw_name:
                candidates.append(cleaned)
            for part in re.split(r"[/、，,]", raw_name):
                part = part.strip()
                if part:
                    candidates.append(part)
                    candidates.append(re.sub(r"[（(].+?[)）]", "", part).strip())
            for cand in candidates:
                if cand in idx:
                    md_path = idx[cand]
                    break

        if not md_path:
            # 新建文件
            slug = slugify(raw_name)
            md_path = CONTENT_DIR / category / f"{slug}.md"
            new_files += 1
            not_matched.append(f"  {raw_name} → 新建 {md_path.relative_to(ROOT)}")

        # 提取主图
        img_tag = card.select_one(".card-media img.main-img")
        img_filename = ""
        if img_tag and img_tag.get("src", "").startswith("data:image"):
            data_url = img_tag["src"]
            header, b64 = data_url.split(",", 1)
            ext = "jpg" if "jpeg" in header or "jpg" in header else "png" if "png" in header else "webp"
            slug = md_path.stem
            img_filename = f"{slug}-01.{ext}"
            img_path = IMG_DIR / img_filename
            if not img_path.exists():
                img_path.write_bytes(base64.b64decode(b64))
                img_saved += 1
        else:
            img_filename = "_default.svg"

        # 提取 dl 字段
        fields = extract_card_fields(card)

        update_md(md_path, fields, img_filename, raw_name, sub, origin_attr, play_attr, category)
        enriched += 1
        print(f"  [enrich] {md_path.relative_to(ROOT)} ← {raw_name} (img: {img_filename})")

    print(f"\n完成: 处理 {enriched} 张卡片 · 新建 {new_files} 个 md · 保存 {img_saved} 张图")
    if not_matched:
        print(f"\n未匹配现有 md（已新建文件）:")
        for line in not_matched[:20]:
            print(line)


if __name__ == "__main__":
    main()
