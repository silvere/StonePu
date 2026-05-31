#!/usr/bin/env python3
"""一次性合并自动建出的重复 stub 到对应的 canonical 文件。"""
from __future__ import annotations
import re
import shutil
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "static" / "images" / "stones"

# (dupe_path, canonical_path)
PAIRS = [
    ("content/stones/fossil/chong-po.md", "content/stones/fossil/hu-po.md"),
    ("content/stones/fossil/san-ye-chong.md", "content/stones/fossil/san-ye-chong-hua-shi.md"),
    ("content/stones/fossil/shu-hua-yu.md", "content/stones/fossil/gui-hua-mu.md"),
    ("content/stones/gem/hong-shan-hu.md", "content/stones/gem/shan-hu.md"),
    ("content/stones/mineral/qing-jin-shi-yuan-kuang.md", "content/stones/mineral/qing-jin-shi.md"),
]


def get_aliases(text: str) -> list[str]:
    m = re.search(r"^aliases:\s*\[([^\]]+)\]", text, re.M)
    if not m:
        return []
    return [a.strip().strip("'\"") for a in m.group(1).split(",") if a.strip()]


def get_name(text: str) -> str:
    m = re.search(r"^name:\s*(.+)$", text, re.M)
    return m.group(1).strip().strip("'\"") if m else ""


def get_raw_html_section(text: str) -> str:
    """提取 <!-- raw-html-import --> 整段。"""
    m = re.search(r"<!-- raw-html-import -->.*", text, re.S)
    return m.group(0).strip() if m else ""


def get_image_filename(text: str) -> Optional[str]:
    m = re.search(r"src:\s*([^,}\s]+)", text)
    return m.group(1).strip() if m else None


def main():
    for dupe_rel, canon_rel in PAIRS:
        dupe = ROOT / dupe_rel
        canon = ROOT / canon_rel
        if not dupe.exists():
            print(f"  ❌ dupe 不存在: {dupe_rel}")
            continue
        if not canon.exists():
            print(f"  ❌ canon 不存在: {canon_rel}")
            continue

        dupe_text = dupe.read_text(encoding="utf-8")
        canon_text = canon.read_text(encoding="utf-8")

        dupe_name = get_name(dupe_text)
        canon_name = get_name(canon_text)
        # 把 dupe 名加为 canon 的 alias
        canon_aliases = get_aliases(canon_text)
        if dupe_name and dupe_name != canon_name and dupe_name not in canon_aliases:
            canon_aliases.append(dupe_name)
            aliases_str = ", ".join(canon_aliases)
            if re.search(r"^aliases:\s*\[", canon_text, re.M):
                canon_text = re.sub(
                    r"^aliases:\s*\[[^\]]*\]",
                    f"aliases: [{aliases_str}]",
                    canon_text,
                    count=1,
                    flags=re.M,
                )
            else:
                canon_text = canon_text.replace(
                    f"name: {canon_name}",
                    f"name: {canon_name}\naliases: [{aliases_str}]",
                    1,
                )

        # 把 dupe 的图片移到 canon 的 slug
        dupe_img = get_image_filename(dupe_text)
        canon_img = get_image_filename(canon_text)
        if dupe_img and dupe_img != "_default.svg":
            dupe_img_path = IMG_DIR / dupe_img
            if dupe_img_path.exists():
                new_img_name = f"{canon.stem}-01" + dupe_img_path.suffix
                new_img_path = IMG_DIR / new_img_name
                if not new_img_path.exists() or canon_img == "_default.svg":
                    shutil.move(str(dupe_img_path), str(new_img_path))
                    # 更新 canon 的 images 字段
                    if canon_img == "_default.svg" or not canon_img:
                        canon_text = re.sub(
                            r"images:\s*\n(\s+-\s*\{[^}]+\}\n)+",
                            f"images:\n  - {{ src: {new_img_name}, credit: raw-html, type: real }}\n",
                            canon_text,
                            count=1,
                        )
                        if "images:" not in canon_text:
                            # 没有 images 字段则插入
                            canon_text = re.sub(
                                r"^updated:",
                                f"images:\n  - {{ src: {new_img_name}, credit: raw-html, type: real }}\nupdated:",
                                canon_text,
                                count=1,
                                flags=re.M,
                            )

        # 把 dupe 的 raw-html-import 段追加到 canon
        dupe_raw = get_raw_html_section(dupe_text)
        if dupe_raw and "<!-- raw-html-import -->" not in canon_text:
            canon_text = canon_text.rstrip() + "\n\n\n" + dupe_raw + "\n"
        elif dupe_raw:
            # 合并：把 dupe 的内容追加到现有 raw-html-import 区块后
            canon_text = canon_text.rstrip() + "\n\n### 子品种 / 别名 raw HTML 资料\n\n" + re.sub(
                r"^<!-- raw-html-import -->\s*\n## raw-HTML 卡片资料（自动导入）\n", "", dupe_raw
            ) + "\n"

        canon.write_text(canon_text, encoding="utf-8")
        dupe.unlink()
        print(f"  ✅ {dupe_rel} → {canon_rel}")


if __name__ == "__main__":
    main()
