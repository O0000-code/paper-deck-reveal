#!/usr/bin/env python3
"""Assemble the seven runtime examples from the shipped scaffold and templates."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "assets"

LABELS = {
    "对照主题": "面板对照",
    "逐步形成的结构": "构建顺序",
    "结构中的几个部分": "局部高亮",
    "结果页名": "结果样本",
    "流程名称": "三段流程",
    "参数与读数": "参数控件",
    "区间图标题": "区间图样本",
    "场合 · 文献精读": "演示",
    "论文英文原题：完整、不截断，大小写照原文": "Runtime demo",
    "一句中文题目，二十字以内，直说研究了什么": "生成式组件 骨架验证",
    "姓名": "示例",
    "YYYY-MM-DD": "2026-11-27",
    "本页口述": "这是运行时测试封面。",
}


def assemble(out):
    scaffold = (SOURCE / "deck_scaffold.html").read_text()
    templates = (SOURCE / "section_templates.html").read_text()
    group = templates.split('<template id="gen-ui-examples">', 1)[1].split("</template>", 1)[0]
    examples = re.findall(r"<section\b.*?</section>", group, re.S)
    assert len(examples) == 7
    slides = []
    for example in examples:
        notes = '<aside class="notes"><ul><li>这是组件测试占位。</li></ul></aside>'
        slides.append(example.replace("</section>", notes + "\n</section>"))
    scaffold = scaffold.replace('      <section class="closing"', "\n\n".join(slides) + '\n\n      <section class="closing"', 1)
    scaffold = scaffold.replace("[论文标题] · [场次] 文献精读", "生成式组件离线演示")
    scaffold = re.sub(r"〔([^〕]+)〕", lambda m: LABELS.get(m[1], m[1]), scaffold)

    out.mkdir(parents=True, exist_ok=True)
    for name in ("reveal", "fonts"):
        target = out if name == "reveal" else out / "assets"
        shutil.copytree(SOURCE / name, target / name, dirs_exist_ok=True)
    for name in ("tokens.css", "theme.css", "layouts.css", "components.css", "gen-ui.css", "motion.css", "deck.css"):
        shutil.copy2(SOURCE / name, out / name)
    # Use the same local scripts as the shipped deck, including versioned bundles.
    for name in re.findall(r'<script\s+src="(assets/[^"]+)"', scaffold):
        relative = Path(name).relative_to("assets")
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE / relative, target)
    for notice in (SOURCE / "vendor").glob("*LICENSE*"):
        shutil.copy2(notice, out / "assets" / "vendor" / notice.name)
    icons = out / "assets/icons"
    icons.mkdir(exist_ok=True)
    for name in sorted(set(re.findall(r'data-i="([^"]+)"', scaffold))):
        shutil.copy2(SOURCE / "icons" / f"{name}.svg", icons)
    shutil.copy2(SOURCE / "icons/LICENSE-lucide.txt", icons)
    index = out / "index.html"
    index.write_text(scaffold)
    subprocess.run([sys.executable, str(ROOT / "scripts/inline_icons.py"), str(index), str(icons)], check=True)
    print(f"Assembled {len(slides)} runtime examples + cover and closing in {out}")


if __name__ == "__main__":
    assemble(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "build")
