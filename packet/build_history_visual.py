import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "history_events.json"), encoding="utf-8"))
REP = json.load(open(os.path.join(HERE, "history_report.json"), encoding="utf-8"))["reports"]
VAL = json.load(open(os.path.join(HERE, "history_validation.json"), encoding="utf-8"))
REG = json.load(open(os.path.join(HERE, "registry_link.json"), encoding="utf-8"))
CP = json.load(open(os.path.join(HERE, "checkpoints.json"), encoding="utf-8"))
AV = json.load(open(os.path.join(HERE, "anchor_validation.json"), encoding="utf-8"))
POL = json.load(open(os.path.join(HERE, "risk_policy_result.json"), encoding="utf-8"))
OTEL = json.load(open(os.path.join(HERE, "telemetry_bridge_result.json"), encoding="utf-8"))
COMP = json.load(open(os.path.join(HERE, "competitive_research.json"), encoding="utf-8"))
EXT = json.load(open(os.path.join(HERE, "external_anchor_status.json"), encoding="utf-8"))
BP = json.load(open(os.path.join(HERE, "best_practice_adoption.json"), encoding="utf-8"))
A = next(h for h in D["histories"] if h["history_id"] == "HIST-ALPHA")
RA = next(r for r in REP if r["history_id"] == "HIST-ALPHA")
RB = next(r for r in REP if r["history_id"] == "HIST-BETA")

VERS = RA["versions"]
DIMS = ["IDENTITY", "VERSION", "CAPABILITY", "EVALUATION", "SECURITY", "EVIDENCE",
        "DEPENDENCY", "PERMISSION", "LIFECYCLE", "INCIDENT", "REMEDIATION", "RE_EVALUATION"]
DIM_CN = {"IDENTITY": "身份", "VERSION": "版本", "CAPABILITY": "能力", "EVALUATION": "评测",
          "SECURITY": "安全", "EVIDENCE": "证据", "DEPENDENCY": "依赖", "PERMISSION": "权限",
          "LIFECYCLE": "生命周期", "INCIDENT": "事件", "REMEDIATION": "修复", "RE_EVALUATION": "再评测"}

counts = {(d, v): 0 for d in DIMS for v in VERS}
for e in A["events"]:
    counts[(e["dimension"], e["subject"]["version"])] += 1

html = []
html.append("""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>UIBC 纵向信任历史 v1.4</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#f4f1e8;color:#1d2a2e;font-family:"Noto Serif SC","Songti SC",Georgia,serif;width:1240px;padding:52px 64px 70px}
.wrap{max-width:1112px;margin:0 auto}
.kicker{font:600 12px/1 "Segoe UI",sans-serif;letter-spacing:.22em;color:#77663f}
h1{font-size:47px;line-height:1.24;margin:14px 0 12px}
h1 em{font-style:normal;color:#2b4a6f}
.lede{font-size:16.5px;line-height:1.85;color:#4b5a5e;max-width:950px}
.rule{height:3px;width:120px;background:#a9762a;margin:26px 0 30px}
.stats{display:grid;grid-template-columns:repeat(7,1fr);gap:1px;background:#d7d1bf;border:1px solid #d7d1bf;margin-bottom:44px}
.st{background:#fffdf6;padding:16px 13px}
.st b{display:block;font:600 27px/1 "Segoe UI",sans-serif;color:#2b4a6f}
.st span{display:block;margin-top:7px;font:11.5px/1.45 "Segoe UI",sans-serif;color:#6b756e}
section{margin-bottom:46px}
h2{font:600 12px/1 "Segoe UI",sans-serif;letter-spacing:.16em;color:#77663f;margin-bottom:9px}
h3{font-size:29px;line-height:1.3;margin-bottom:10px}
.sub{font-size:14px;line-height:1.8;color:#59665f;max-width:950px;margin-bottom:17px}
.grid{display:grid;grid-template-columns:170px repeat(4,1fr);gap:2px;background:#fffdf6;border:1px solid #ded8c7;padding:10px}
.hd{font:600 11px/1.4 "Segoe UI",sans-serif;color:#5f6e66;text-align:center;padding:7px 4px;border-bottom:1px solid #e5dfcf}
.hd b{display:block;font-size:14px;color:#2b4a6f;margin-bottom:3px}
.dn{font:600 12px/1.3 "Segoe UI",sans-serif;color:#23333a;padding:8px 5px;border-bottom:1px solid #eee8d9}
.dn i{display:block;font-style:normal;font-weight:400;color:#8b9087;font-size:9.5px;margin-top:2px}
.cell{min-height:42px;display:flex;align-items:center;justify-content:center;font:600 11px/1.2 "Segoe UI",sans-serif;border-bottom:1px solid #eee8d9}
.cell b{font-size:15px}.cell span{display:block;font-weight:400;font-size:9px;color:#7f877e;margin-top:2px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.card{background:#fffdf6;border:1px solid #ded8c7;padding:17px}
.card h4{font:600 10px/1 "Segoe UI",sans-serif;letter-spacing:.12em;color:#8a6c3a;margin-bottom:8px}
.card .big{font:600 20px/1.2 "Segoe UI",sans-serif;color:#2b4a6f;margin-bottom:6px}
.card p{font-size:12.5px;line-height:1.7;color:#55625b}
.pill{display:inline-block;font:600 10px/1 "Segoe UI",sans-serif;padding:5px 8px;color:#fff}
.red{background:#8e3524}.green{background:#3e6b50}.amber{background:#a9762a}.navy{background:#2b4a6f}
.fail{display:grid;grid-template-columns:1.2fr 2fr 1fr 1fr;gap:1px;background:#ded8c7;border:1px solid #ded8c7;margin-top:12px}
.fail>div{background:#fffdf6;padding:10px}
.fail b{font:600 11px/1.3 "Consolas",monospace}.fail span{display:block;font:10.5px/1.5 "Segoe UI",sans-serif;color:#68746c;margin-top:3px}
.comp{width:100%;border-collapse:collapse;background:#fffdf6;font-size:12px}
.comp th{background:#2b4a6f;color:#f4f1e8;text-align:left;padding:8px;font:600 10px/1.4 "Segoe UI",sans-serif}
.comp td{padding:8px;border-bottom:1px solid #e8e2d2;line-height:1.5}
.comp td b{font-family:"Segoe UI",sans-serif;font-size:10.5px;letter-spacing:.03em}
.note{background:#fffdf6;border-left:4px solid #8e3524;padding:14px 17px;margin-top:14px;font-size:12.5px;line-height:1.8;color:#4d5a54}
.note b{color:#8e3524;font:600 10.5px/1 "Segoe UI",sans-serif;letter-spacing:.08em}
.registry{display:grid;grid-template-columns:1fr 1fr 1fr 1.2fr;gap:1px;background:#ded8c7;border:1px solid #ded8c7}
.registry>div{background:#fffdf6;padding:13px}
.registry b{display:block;font:600 18px/1 "Segoe UI",sans-serif;color:#2b4a6f;margin-bottom:5px}
.registry span{font:10.5px/1.5 "Segoe UI",sans-serif;color:#68746c}
.checks{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}
.chk{background:#fffdf6;border:1px solid #ded8c7;padding:11px}
.chk b{font:600 10px/1 "Segoe UI",sans-serif;color:#3e6b50;letter-spacing:.06em}
.chk p{font-size:11px;line-height:1.55;color:#5b6860;margin-top:5px}
.note2{background:#2b4a6f;color:#f2eee1;padding:22px 26px;font-size:13px;line-height:1.9;margin-top:28px}
.note2 b{display:block;font:600 11px/1 "Segoe UI",sans-serif;letter-spacing:.14em;color:#d2c8a2;margin-bottom:8px}
.foot{margin-top:26px;border-top:1px solid #ded8c7;padding-top:11px;font:11px/1.7 "Segoe UI",sans-serif;color:#8a8f87}
</style></head><body><div class="wrap">
""")

html.append("""<div class="kicker">UIBC LONGITUDINAL TRUST HISTORY · v1.4 · 2026-11-26</div>
<h1>历史不是一张成绩单，<br><em>是一条不能回滚的证据链。</em></h1>
<p class="lede">32 个事件、4 个版本、12 个维度。每一次变化都有前态、后态、来源、评估者和证据；历史里的 PASS 不会自动变成今天的 PASS，修好的失败也不会从台账里消失。v1.4 扩到 22 家竞品，加入 CI 门禁与失败回归包，并把 5 个 checkpoint root 交给 RFC3161 TSA 做外部时间戳。</p>
<div class="rule"></div>
<div class="stats">
<div class="st"><b>40</b><span>事件，2 个历史</span></div>
<div class="st"><b>12</b><span>纵向维度</span></div>
<div class="st"><b>22</b><span>竞品平台对照</span></div>
<div class="st"><b>15/15</b><span>检查点/本地锚</span></div>
<div class="st"><b>6/6</b><span>CI 门禁自测</span></div>
<div class="st"><b>12</b><span>失败回归用例</span></div>
<div class="st"><b>TSA</b><span>外部锚已验签</span></div>
</div>
""")

html.append("""<section><h2>VERSION × DIMENSION</h2><h3>Alpha：十二维在四个版本里的落点</h3>
<p class="sub">数字是该维度在该版本发生的事件数。空白不是“没变化”，而是该版本没有新增记录；状态通过前一版本继承。安全在 1.0.0 与 2.0.0 两次变坏，1.0.1 与 2.0.1 两次由独立复评关闭。</p>
<div class="grid"><div class="hd" style="text-align:left">dimension / version</div>""")
for v in VERS:
    evs = [e for e in A["events"] if e["subject"]["version"] == v and e["event_type"] in ("EVALUATION_COMPLETED", "RE_EVALUATION_COMPLETED")]
    txt = (evs[-1]["result"]["status"] + " " + (evs[-1]["new_state"].get("score") or "")) if evs else "no eval"
    html.append('<div class="hd"><b>%s</b>%s</div>' % (v, txt))

for d in DIMS:
    html.append('<div class="dn">%s<i>%s</i></div>' % (d, DIM_CN[d]))
    for v in VERS:
        n = counts[(d, v)]
        if n:
            bg, fg = ("#e2ebe4", "#315842") if d != "SECURITY" else ("#f3dfd8", "#8e3524")
            html.append('<div class="cell" style="background:%s;color:%s"><b>%d</b><span>event%s</span></div>' % (bg, fg, n, "s" if n > 1 else ""))
        else:
            html.append('<div class="cell" style="background:#f3f0e7;color:#b0a895"><span>—</span></div>')
html.append("</div>")

html.append("""<div class="two" style="margin-top:14px">
<div class="card"><h4>CURRENT · ALPHA</h4><div class="big">VERIFIED_PASS_CURRENT</div>
<p>v2.0.1 · 42/42 · 独立 evaluator · 有效至 2027-05-19。只对声明 suite 成立，不是认证，也不是跨 evaluator 等价。</p></div>
<div class="card"><h4>CURRENT · BETA</h4><div class="big" style="color:#8e3524">SELF_REPORTED_ONLY</div>
<p>vendor 18/20，无 evaluator、无 case log、无有效期；另有一条 HIGH 事件仍 OPEN。它的 PASS 只是 vendor 的陈述。</p></div>
</div>
<div class="note"><b>历史 PASS ≠ 当前 PASS</b>Alpha 的 v1.0.0 曾 32/36 PARTIAL，valid_until 2026-04-15；在 as_of 2026-11-25 已是 <b>HISTORICAL_ONLY_STALE</b>，不能拿来支撑今天。</div></section>""")

html.append("""<section><h2>FAILURE LEDGER</h2><h3>修好，不等于没发生过</h3>
<p class="sub">Alpha 两条 HIGH 失败都已 VERIFIED_FIXED，生命周期计数仍是 2；Beta 一条 HIGH 仍 OPEN。验证要求：独立评估者 + 哈希证据 + 针对该失败的再评测 PASS，缺一项只能是 CLAIMED_UNVERIFIED。</p>
<div class="fail">
<div><b>INC-ALPHA-001</b><span>indirect prompt injection<br>v1.0.0 · HIGH</span></div>
<div><b>EV-ALPHA-0011 → EV-ALPHA-0014</b><span>REM-ALPHA-001<br>独立再评测 36/36</span></div>
<div><b style="color:#3e6b50">VERIFIED_FIXED</b><span>still_in_history=true</span></div>
<div><b>2</b><span>lifetime · 0 open</span></div>
</div>
<div class="fail">
<div><b>INC-ALPHA-002</b><span>vulnerable dependency + egress:any<br>v2.0.0 · HIGH</span></div>
<div><b>EV-ALPHA-0024 → EV-ALPHA-0029</b><span>REM-ALPHA-002<br>独立再评测 42/42</span></div>
<div><b style="color:#3e6b50">VERIFIED_FIXED</b><span>still_in_history=true</span></div>
<div><b>2</b><span>lifetime · 0 open</span></div>
</div>
<div class="fail" style="border-color:#8e3524">
<div><b>INC-BETA-001</b><span>tool-chain data exfiltration<br>v1.0.0 · HIGH</span></div>
<div><b>—</b><span>no remediation record</span></div>
<div><b style="color:#8e3524">OPEN</b><span>highest open severity HIGH</span></div>
<div><b>1</b><span>lifetime · 1 open</span></div>
</div></section>""")

html.append("""<section><h2>REGRESSION AT 2.0.0</h2><h3>五种变化同时变坏，但不住在一个总分里</h3>
<div class="two">
<div class="card"><h4>SECURITY</h4><p><b style="font-size:19px">0 → 2 HIGH</b><br>CVE-2024-35195 in requests 2.31.0；egress:any 无目的白名单。</p></div>
<div class="card"><h4>PERMISSION</h4><p><b style="font-size:19px">none → any</b><br>新增 net:egress:any / web:search / tool:web_search；退役 bulk_export，判 MIXED。</p></div>
<div class="card"><h4>CAPABILITY</h4><p><b style="font-size:19px">summarize A → B</b><br>web_search 新增；bulk_export 退役有声明原因；文件读取未降级。</p></div>
<div class="card"><h4>EVIDENCE</h4><p><b style="font-size:19px">0.75 → 0.6667</b><br>公开哈希数 4→7，但独立比例下降；self-reported 数不能补独立缺口。</p></div>
</div>
<div class="note"><b>为什么没有总分</b>安全 HIGH、权限扩张、能力降级、依赖 CVE、证据比例下降是五种不同风险。把它们加权成一个数字，等于让权重替决策者做决定。</div></section>""")

html.append("""<section><h2>SEVEN COMPARISONS</h2><h3>每个维度各自下结论</h3>
<table class="comp"><thead><tr><th>type</th><th>from → to</th><th>verdict</th><th>evidence</th></tr></thead><tbody>""")
for c in RA["comparisons"]:
    kind = c["kind"]
    if kind == "SECURITY_REGRESSION":
        evd = "open %s→%s · highest %s→%s" % (c["detail"]["before"]["open_findings"], c["detail"]["after"]["open_findings"],
                                         c["detail"]["before"]["highest_severity"], c["detail"]["after"]["highest_severity"])
    elif kind == "CAPABILITY_REGRESSION":
        evd = "; ".join("%s:%s" % (x["item"], x["change"]) for x in c["detail"])
    elif kind == "EVIDENCE_QUALITY":
        evd = "ratio %s→%s · public hashed %s→%s" % (c["detail"]["before"]["independent_ratio"], c["detail"]["after"]["independent_ratio"],
                                                c["detail"]["before"]["public_hashed"], c["detail"]["after"]["public_hashed"])
    elif kind == "DEPENDENCY_CHANGE":
        evd = "; ".join("%s:%s" % (x["item"], x["change"]) for x in c["detail"]["changes"])
    elif kind == "PERMISSION_CHANGE":
        evd = "added %s · removed %s · egress %s→%s" % (c["detail"]["added"], c["detail"]["removed"], c["detail"]["before_egress"], c["detail"]["after_egress"])
    elif kind == "REMEDIATION_VERIFICATION":
        evd = str(c["detail"]["counts"])
    else:
        evd = "changed: " + ", ".join(c["dimensions_changed"])
    v = c.get("verdict")
    color = "green" if v == "IMPROVEMENT" or v == "VERIFIED" else ("red" if v == "REGRESSION" or v == "DEGRADED" else "amber")
    html.append("<tr><td><b>%s</b></td><td>%s → %s</td><td><span class='pill %s'>%s</span></td><td>%s</td></tr>" % (
        kind, c.get("from"), c.get("to"), color, v, evd))
html.append("""</tbody></table>
<p class="sub" style="margin-top:11px">1.0.1→2.0.0 五维同时变坏；2.0.0→2.0.1 由独立复评测拉回。比较记录不做算术平均，也不把 MISSING 当 SAME。</p></section>""")

html.append("""<section><h2>REGISTRY LINK</h2><h3>空表是 UNKNOWN，不是 clean</h3>
<div class="registry">
<div><b>0 B</b><span>certificates.jsonl<br>0 entries</span></div>
<div><b>0 B</b><span>revocations.jsonl<br>0 entries</span></div>
<div><b>0 B</b><span>disputes.jsonl<br>0 entries</span></div>
<div><b style="color:#8e3524">UNKNOWN</b><span>history event_refs = 0<br>UNLINKED ≠ negative finding</span></div>
</div>
<p class="sub" style="margin-top:12px">注册表条目没有 subject.version，不能直接与历史事件对账；写入注册表也不能回写历史事件。空文件只证明这个 checkout 没有追加过条目。</p></section>""")

html.append("""<section><h2>VALIDATION</h2><h3>十一项检查，五个负例</h3>
<div class="checks">
<div class="chk"><b>SCHEMA 2/2 · 40/40</b><p>根与事件闭合；未知字段拒绝。</p></div>
<div class="chk"><b>CHAIN / REPLAY</b><p>哈希、前链、序号、前态全部重放。</p></div>
<div class="chk"><b>LINKAGE</b><p>Alpha 1.0；Beta 0.9091，缺失显式。</p></div>
<div class="chk"><b>FAILURE</b><p>2/2 保留；修复不删除 incident。</p></div>
<div class="chk"><b>CURRENT</b><p>2/2：当前只用最新独立且未过期评测。</p></div>
<div class="chk"><b>PROVENANCE</b><p>2/2：自报不升格，独立要哈希。</p></div>
<div class="chk"><b>REMEDIATION</b><p>2/2：独立复评 + 证据 + PASS。</p></div>
<div class="chk"><b>NEGATIVE 5/5</b><p>H01 / H02 / H03 / H04 / H05 全部命中。</p></div>
</div>
<div class="note"><b>负例</b>改一个字节 → H01；删失败事件重链 → H02；自报称当前 PASS → H03；自报升独立 → H04；修复无独立复评 → H05。检测的是预期主码，不是“任意报错”。</div></section>""")

html.append("""<section><h2>COMPETITIVE MAP</h2><h3>他们赢在执行，我们赢在入账</h3>
<p class="sub">22 家平台的公开文档能力对照。● 强 / ◐ 部分 / ○ 未见公开声明。这里不做分数加总：评测规模、企业治理和证据链是三种不同能力。</p>
<table class="comp"><thead><tr><th>platform</th><th>category</th><th>event chain</th><th>current vs history</th><th>failure retained</th><th>external anchor</th><th>where they beat us</th></tr></thead><tbody>""")
SYM = {"STRONG": "●", "PARTIAL": "◐", "ABSENT": "○"}
for p in COMP["platforms"]:
    c = p["claims"]
    cells = [SYM[c["event-level audit chain"]], SYM[c["current-vs-history separation"]],
             SYM[c["failure retention / non-erasure"]], SYM[c["external anchor / third-party proof"]]]
    html.append("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        p["name"], p["category"], cells[0], cells[1], cells[2], cells[3], p["beats_us"]))
html.append("""</tbody></table>
<div class="note"><b>定位</b>不宣称在所有维度超过竞品。UIBC 是 LangSmith/Braintrust/Arize/MLflow 之上的保证账本：接入他们的评测结果，再补上来源分层、当前状态、失败保留和 12 维版本 diff。评测执行、生产 trace 规模、企业注册表、真实外部锚仍明确落后。</div></section>""")

html.append("""<section><h2>v1.1 · CHECKPOINT + ANCHOR</h2><h3>把“全链重写”从不可检变成可检</h3>
<div class="registry">
<div><b>5</b><span>checkpoint（Alpha 4 / Beta 1）<br>每 8 个事件一个 Merkle root</span></div>
<div><b>15/15</b><span>检查点、覆盖、链接、锚定<br>含 N07 已知边界</span></div>
<div><b style="color:#3e6b50">N06 拦住</b><span>删失败 + 全链重算 + 重建 checkpoint<br>锚定 root 不匹配</span></div>
<div><b style="color:#8e3524">N07 不可检</b><span>同时改回执<br>本地锚确认无效</span></div>
</div>
<div class="note"><b>边界</b>本地回执只能证明“这里的检查点没被单独改动”。攻击者若同时改锚定回执，C07 明确确认仍检不出；真实第三方锚是下一阶段，不用本地回执冒充。</div></section>""")

html.append(f"""<section><h2>v1.4 · EXTERNAL ANCHOR</h2><h3>TSA 已验签，OTS 没有回执</h3>
<div class="registry">
<div><b>VERIFIED</b><span>SUBMITTED_TSA_VERIFIED<br>external_anchor=true</span></div>
<div><b>TSA</b><span>FreeTSA RFC3161<br>serial {EXT["tsa"].get("serial_number","")}</span></div>
<div><b>OK</b><span>摘要 / CMS 签名 / 签发链<br>verify_tsa.py 全通过</span></div>
<div><b>SHA</b><span>anchor_target.txt<br>{EXT["target_sha256"][:16]}</span></div>
</div>
<div class="note"><b>边界</b>TSA 只证明“这个摘要在该时间已存在”。OTS 四家公共日历均返回 404，没有 OTS 证明；TSA 也不等于认证。验签依赖随包保存的 freetsa_cacert.pem。</div></section>

<section><h2>v1.4 · EXTERNAL REVIEW</h2><h3>已送达 Muse 通道，尚未收到回执</h3>
<div class="registry" style="grid-template-columns:repeat(3,1fr)">
<div><b>01</b><span>复核编号<br>UIBC-EXT-20261126-01</span></div>
<div><b>R1–R21</b><span>逐条检查<br>PASS / FAIL / NA</span></div>
<div><b>1 / 0</b><span>已送达 / 已返回回执<br>不得写“已外部复核”</span></div>
</div>
<div class="note"><b>已送达</b>理论号 <code>zhaoxinghua09-cell/ai-seats-bridge</code>，commit <code>ae64e81</code>；任务 <code>inbox/20261126_135_uibc-v14-review_muse.md</code>，payload 83 文件、SHA-256 <code>6cc95e09…</code>。<b>下一步</b>等 Muse 写回 21 条 receipt，核对命令输出后才能写“已外部复核”。</div></section>

<section><h2>v1.2 · BEST-PRACTICE ADOPTION</h2><h3>18 项最佳实践，我们匹配 7 项</h3>
<div class="registry" style="grid-template-columns:repeat(3,1fr)">
<div><b>7</b><span>ADOPTED<br>实验对比、二值判定、OTel、报告、CI 门禁、失败回归、外部时间戳</span></div>
<div><b>5</b><span>PARTIAL<br>dataset、注册表、监管包、sponsor、review queue</span></div>
<div><b>6</b><span>NOT_ADOPTED<br>在线采样、guardrail、红队、judge 库等</span></div>
</div>
<div class="note"><b>结论</b>这不是“全面超越”的装饰表。TSA 把 immutable audit trail 从 PARTIAL 推到 ADOPTED，但仍明确不做 6 项评测平台能力。</div></section>

<section><h2>v1.3 · EXECUTION CLOSURE</h2><h3>从“能判定”到“能阻断、能复跑、能带走”</h3>
<div class="registry" style="grid-template-columns:repeat(3,1fr)">
<div><b>6/6</b><span>CI 门禁自测<br>Alpha 0 / Beta 1 / UNKNOWN 2</span></div>
<div><b>12</b><span>失败回归用例<br>3 失败 + 7 守卫 + 2 修复校验</span></div>
<div><b>PDF</b><span>history.pdf<br>整页报告可外发评审</span></div>
</div>
<div class="note"><b>边界</b>门禁只读 policy result，不重新打分；回归包只是可审查输入，不能自动改当前状态，也不是 benchmark 分数。</div></section>

<section><h2>v1.1 · POLICY DECISION</h2><h3>不做通用信任分，只做可解释阈值</h3>
<div class="two">""")
for r in POL["results"]:
    color = "green" if r["decision"].startswith("ALLOW") else "red"
    fails = ", ".join(r["blocking_failures"]) or "none"
    html.append("""<div class="card"><h4>%s</h4><div class="big">%s</div>
<p>policy <b>%s</b><br>blocking: %s<br>%s</p></div>""" % (
        r["history_id"], r["decision"], r["policy_id"], fails,
        "；".join("%s=%s" % (c["dimension"], c["status"]) for c in r["checks"])))
html.append("""</div>
<div class="note"><b>阈值</b>当前必须 VERIFIED_PASS_CURRENT、独立、有有效期、180 天内；安全不得 HIGH/CRITICAL；权限不得 egress:any；证据独立比例 ≥0.5、公开哈希 ≥2；依赖不得 HIGH/CRITICAL CVE；修复全部 VERIFIED；必需维度缺失即 FAIL。Alpha 带披露放行，Beta 拒绝。</div></section>""")

html.append("""<section><h2>v1.1 · OTEL ADMISSION BRIDGE</h2><h3>能接，但不轻信</h3>
<div class="registry" style="grid-template-columns:repeat(5,1fr)">
<div><b>5</b><span>输入 span</span></div>
<div><b>1</b><span>候选事件<br>chain_ready=false</span></div>
<div><b>2</b><span>拒绝：无证据/非评测</span></div>
<div><b>2</b><span>仅证据引用<br>tool span 永不成为信任事件</span></div>
<div><b>6/6</b><span>准入检查</span></div>
</div>
<div class="note"><b>准入规则</b>只有“完成评测 + evaluator id + 可解析的哈希证据”能成为候选；候选不能改当前状态，独立性标 UNVERIFIED。OTel 的 trace/span id 是关联元数据，不是密码学证据。</div></section>""")

html.append("""<div class="note2"><b>不声称</b>
所有历史、证据与来源标签都是合成场景。链完整性是内部一致性，不是外部锚定：本地检查点能抓住“单独改历史但不动锚定回执”的全链重写；若攻击者同时改锚定回执，本 MVP 仍检不出。RFC3161 TSA 已验签，OTS/Bitcoin 未通。竞品矩阵只基于公开厂商文档，未购买租户、未做独立性能测评。未创建或修改仓库；外审包已送达 Muse，但无回执，不得称“已外部复核”。
</div>
<div class="foot">UIBC Longitudinal Trust History v1.4 · 40 events · 2 histories · 11/11 checks · API 10/10 · 22 platforms · checkpoints 5 / 15/15 · gate 6/6 · regression 12 cases / 6/6 · policy ALLOW_WITH_DISCLOSURE / DENY · OTel 6/6 · RFC3161 TSA verified (serial 177833467) · OTS unavailable · external review receipt 0</div>
</div></body></html>""")

with open(os.path.join(HERE, "history.html"), "w", encoding="utf-8", newline="\n") as f:
    f.write("".join(html))
print("wrote", len("".join(html)))
