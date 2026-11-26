import os

HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, "competitive_research.md")
s = open(p, encoding="utf-8").read()
s = s.replace("# UIBC 纵向信任历史：竞品全景、差距与 v1.1 超越路径", "# UIBC 纵向信任历史：竞品全景、差距与 v1.2 超越路径")
s = s.replace("版本：v1.1 竞品册", "版本：v1.2 竞品册（22 家平台 + 3 项标准）")
s = s.replace("日期：2026-11-25", "日期：2026-11-26", 1)
s = s.replace("因此 v1.1 的策略", "因此 v1.2 的策略")
s = s.replace("3. 用用户自有阈值策略，把“当前状态”翻译成 ALLOW / ALLOW_WITH_DISCLOSURE / DENY，而不是再造一个通用信任分。",
              "3. 用用户自有阈值策略，把“当前状态”翻译成 ALLOW / ALLOW_WITH_DISCLOSURE / DENY，而不是再造一个通用信任分。\n4. 把行业最佳实践逐项标成 ADOPTED / PARTIAL / NOT_ADOPTED，承认 18 项里只真正对齐 4 项。")
s = s.replace("| Microsoft Foundry + Entra Agent ID | observability + agent identity | ● | ● | ● | ● | ◐ | ● | ● | ◐ | ◐ | ◐ | ○ | ○ |",
              "| Microsoft Foundry + Entra Agent ID | observability + agent identity | ● | ● | ● | ● | ◐ | ● | ● | ◐ | ◐ | ◐ | ○ | ○ |\n| **UIBC 纵向历史 v1.2** | **保证账本** | ◐ | ◐ | ◐ | ● | ◐ | ● | ◐ | **●** | **●** | **●** | ◐ 本地检查点 | ● 本机可跑 |")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("updated")
