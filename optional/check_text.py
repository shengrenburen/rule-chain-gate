#!/usr/bin/env python3
"""显性约束粗筛：只查字面项，不替代语义审查。v0.1 冻结，不再扩展。"""
import re
import sys

# 八条硬约束的显性触发模式（命中=可疑，需人工看上下文）
PATTERNS = [
    (r"没有?(?:问题|缺陷|错误)|完全?(?:正确|没问题)|(?<!不)已覆盖", "绝对化通过表述"),
    (r"模型自评|置信度(?:很)?高|我觉得应该|大概率是对的", "模型自评当验证"),
    (r"据说|通常|一般来说|大家都|业界公认", "无来源泛指"),
    (r"(?:我|AI)(?:已经)?(?:通过|验证|审过)(?:了)?", "自称验证"),
    (r"投票(?:决定|通过)|多数(?:认为|通过)", "投票定真假"),
    (r"(?:全部|所有|100%)(?:通过|覆盖|无风险)", "全称肯定"),
]
# 三问闸门必备标记（兼容文档里的三种写法）
GATE = [r"来源|从哪来", r"谁验证|谁证明", r"没说清"]
# 冻结信号
FREEZE = [r"反复修\s*[≥> =]*\s*3\s*轮", r"靠.{0,6}例外.{0,6}自洽", r"只改措辞"]
# 证据等级
EVIDENCE = re.compile(r"\bE[1-4]\b")


def scan(text):
    findings = []
    for pat, label in PATTERNS:
        for m in re.finditer(pat, text):
            line = text.count("\n", 0, m.start()) + 1
            findings.append((line, "SUSPECT", label, m.group()[:40]))
    for marker in GATE:
        if not re.search(marker, text):
            findings.append((0, "MISSING", f"三问缺项：{marker}", ""))
    for pat in FREEZE:
        if re.search(pat, text):
            findings.append((0, "FREEZE", "命中冻结触发条件", ""))
    levels = sorted(set(EVIDENCE.findall(text)))
    if not levels:
        findings.append((0, "MISSING", "无证据等级标注（E1-E4）", ""))
    return findings


def main():
    if len(sys.argv) < 2:
        print("用法: python check_text.py <待审文本.md>")
        return 2
    text = open(sys.argv[1], encoding="utf-8").read()
    fs = scan(text)
    if not fs:
        print("粗筛未发现显性项（这不代表通过语义审查）")
        return 0
    for line, kind, label, frag in fs:
        loc = f"L{line}" if line else "全文"
        print(f"{loc:>6} [{kind}] {label} {frag}")
    print(f"\n共 {len(fs)} 项，均为显性线索，需人工看上下文后判定。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
