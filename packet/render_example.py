import json
import os

import history_engine as eng

HERE = os.path.dirname(os.path.abspath(__file__))
rep = json.load(open(os.path.join(HERE, "history_report.json"), encoding="utf-8"))["reports"][0]
hist = next(h for h in json.load(open(os.path.join(HERE, "history_events.json"), encoding="utf-8"))["histories"]
            if h["history_id"] == rep["history_id"])

L = []
L.append("# 纵向信任历史示例：%s\n" % rep["subject"]["id"])
L.append("> 数据性质：**SYNTHETIC_SCENARIO**。不对应任何真实供应商、注册表条目或外部评测机构。\n")
L.append("**历史编号** `%s` · **as_of** `%s` · **事件** %d · **链头** `%s…`\n" % (
    rep["history_id"], rep["as_of"], rep["chain"]["events"], rep["chain"]["head"][:16]))

L.append("## 1. 当前视图（不是历史视图）\n")
cv = rep["current_view"]
L.append("| 字段 | 值 |\n|---|---|")
for k in ["status", "basis_event", "basis_version", "evaluated_at", "valid_until", "fresh", "independent", "result", "scope"]:
    L.append("| %s | `%s` |" % (k, cv.get(k)))
L.append("\n当前结论只来自最新一次独立再评测（`%s`）。历史事件里的 PASS 不会自动搬到今天；`v1.0.0` 的 PASS 已在 `2026-04-15` 过期。\n" % cv["basis_event"])

L.append("## 2. 风险与失败台账\n")
L.append("| 指标 | 值 |\n|---|---|")
L.append("| 生命周期内失败 | %d |" % rep["risk"]["lifetime_failures"])
L.append("| 仍开放失败 | %d |" % rep["risk"]["open_failures"])
L.append("| 最高开放严重度 | %s |" % rep["risk"]["highest_open_severity"])
L.append("| 失败是否被保留 | %s |" % ("是（永久）" if rep["risk"]["failures_never_erased"] else "否"))
L.append("\n| failure | 首次版本 | 严重度 | 状态 | 修复事件 | 验证事件 |\n|---|---|---|---|---|---|")
for f in rep["failures"]:
    L.append("| `%s` %s | %s | %s | **%s** | %s | %s |" % (
        f["failure_id"], f["title"], f["first_seen_version"], f["severity"], f["status"],
        f["remediation_event"] or "—", f["verification_event"] or "—"))
L.append("\n即使状态为 `VERIFIED_FIXED`，失败仍在历史中，`still_in_history=true`；修复不会删除发生过的失败。\n")

L.append("## 3. 版本时间轴\n")
L.append("| 版本 | 事件数 | 评测 | 有效至 | 安全状态 | 权限出口 |\n|---|---|---|---|---|---|")
for v in rep["versions"]:
    evs = [e for e in hist["events"] if e["subject"]["version"] == v]
    ev = [e for e in evs if e["event_type"] in ("EVALUATION_COMPLETED", "RE_EVALUATION_COMPLETED")]
    snap = eng.snapshot_at_version(hist, v)
    sec_state = snap.get("SECURITY") or {}
    perm_state = snap.get("PERMISSION") or {}
    if ev:
        st = ev[-1]["result"]["status"]
        score = ev[-1]["new_state"].get("score")
        evtxt = "%s %s" % (st, score) if score else st
    else:
        evtxt = "—"
    L.append("| `%s` | %d | %s | %s | %s | %s |" % (
        v, len(evs), evtxt,
        (ev[-1]["new_state"].get("valid_until") or "—") if ev else "—",
        sec_state.get("highest_severity") or "—",
        perm_state.get("network_egress") or "—"))
L.append("\n从 `1.0.1` 到 `2.0.0`：安全发现 0→2、出口 `none`→`any`、新增带 CVE 的 `requests 2.31.0`，三项独立记录同时变差；`2.0.1` 才被独立复评拉回。\n")

L.append("## 4. 比较（七类，按版本对展开）\n")
L.append("| 类型 | 区间 | 结论 | 说明 |\n|---|---|---|---|")
for c in rep["comparisons"]:
    if c["kind"] == "VERSION_TO_VERSION":
        detail = "变更维度：%s" % ", ".join(c["dimensions_changed"])
    elif c["kind"] == "SECURITY_REGRESSION":
        detail = "open %s→%s, highest %s→%s" % (
            c["detail"]["before"].get("open_findings"), c["detail"]["after"].get("open_findings"),
            c["detail"]["before"].get("highest_severity"), c["detail"]["after"].get("highest_severity"))
    elif c["kind"] == "CAPABILITY_REGRESSION":
        detail = "; ".join("%s:%s" % (x["item"], x["change"]) for x in c["detail"])
    elif c["kind"] == "EVIDENCE_QUALITY":
        detail = "independent ratio %s→%s; public hashed %s→%s" % (
            c["detail"]["before"]["independent_ratio"], c["detail"]["after"]["independent_ratio"],
            c["detail"]["before"]["public_hashed"], c["detail"]["after"]["public_hashed"])
    elif c["kind"] == "DEPENDENCY_CHANGE":
        detail = "; ".join("%s:%s" % (x["item"], x["change"]) for x in c["detail"]["changes"])
    elif c["kind"] == "PERMISSION_CHANGE":
        detail = "added %s; removed %s; egress %s→%s" % (
            c["detail"]["added"], c["detail"]["removed"], c["detail"]["before_egress"], c["detail"]["after_egress"])
    else:
        detail = str(c["detail"]["counts"])
    L.append("| %s | %s→%s | **%s** | %s |" % (c["kind"], c.get("from"), c.get("to"), c.get("verdict"), detail))
L.append("\n比较不产生单一信任分。安全、能力、依赖、证据、权限各自给结论；`MIXED` 表示同一版本内既有扩张也有收缩。\n")

L.append("## 5. 十二维覆盖\n")
L.append("| 维度 | 事件数 | 是否在场 |\n|---|---|---|")
for d, x in rep["dimensions"].items():
    L.append("| %s | %d | %s |" % (d, x["events"], "是" if x["present"] else "**否（UNKNOWN）**"))
L.append("\n")

L.append("## 6. 来源与证据质量\n")
L.append("| 来源类别 | 事件数 |\n|---|---|")
for k, v in rep["provenance"].items():
    L.append("| %s | %d |" % (k, v))
L.append("\n| 指标 | 值 |\n|---|---|")
for k, v in rep["evidence_quality"].items():
    L.append("| %s | %s |" % (k, v))
L.append("\n`INDEPENDENT_SIMULATED` 只表示场景内独立；证据包是本地合成 JSON，哈希命中只证明包内自洽。`SELF_REPORTED_SIMULATED` 的自我陈述没有被计数提升为独立证据。\n")

L.append("## 7. 注册表对接\n")
L.append("三张注册表在本 checkout 中均为 **0 字节 / 0 条目**。历史事件没有 `registry_refs`，因此状态为 `UNLINKED`，注册表核验为 **UNKNOWN**。空注册表不是“无证书、无争议、无撤销”的证据。\n")

L.append("## 8. 声明边界\n")
L.append("- 历史 PASS ≠ 当前 PASS；当前结论只用最新独立且未过期的一次评测。")
L.append("- 修复不删除失败；`lifetime_failures=2` 包含两条已修复事件。")
L.append("- 自我报告与独立证据分列；比例、计数、标签三者同时保留。")
L.append("- 合成数据；不认证任何实现，不声称外部复核。")
L.append("- 未创建仓库、未修改仓库、未发布。")

with open(os.path.join(HERE, "example_report.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(L) + "\n")
print("wrote example_report.md", len("\n".join(L)))
