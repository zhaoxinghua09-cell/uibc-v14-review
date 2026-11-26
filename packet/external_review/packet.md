# External review packet — UIBC Longitudinal Trust History v1.3

状态：**未提交外部复核，无回执**。不得引用为“已外部复核”。

对象：`UIBC纵向信任历史_20261125`。只评价本包，不评价 UIBC 实现本身，也不要求仓库写权限。
逐条给 PASS / FAIL / 不适用，附证据文件与具体行；不要给总体印象分。

## R1 — 审计先于设计

主文档第 1 节对 Registry / Lifecycle / Evidence / Drift 的事实，能在 `D:\Workbuddy\_uibc_pr280` 找到对应：`registry/*.jsonl` 均 0 字节；`uibc_core/lifecycle.py` 的 10 种事件与 L1–L12；`merkle.py` / `chain.py` / `freshness.py`；drift 无独立模块且 `memory.py` 明确排除 semantic drift。不得把审计结论写成永久事实。

## R2 — 十二维齐全

`history_rules.json`、两个 schema、事件数据里 12 个维度都存在；Alpha 每个维度至少 1 个事件；Beta 缺的 4 个维度在 `declared_gaps` 明示，不空白、不伪装成已覆盖。

## R3 — 十项链接显式

每个事件有主体、版本、事件、时间、来源、证据、评估者、前态、后态、前一事件。`NOT_APPLICABLE` 与 `MISSING` 分开；`history_lint.py` 的 S4 链接率 Alpha 1.0 / Beta 0.9091，缺失是事实而非隐藏。

## R4 — 链与重放

`history_engine.verify_chain` 重算 `SHA-256(JCS(event without event_hash))`、校验 `previous_event_hash`、`sequence`、`event_id` 唯一、`previous_state` 等于重放状态。Alpha 32 事件、Beta 8 事件全部通过；改一个字节判 H01，删事件重链后引用缺失判 H02。

## R5 — 历史 PASS 不转移

`current_view` 只看最新评测。Alpha v1.0.0 的 PASS 在 as_of 时是 `HISTORICAL_ONLY_STALE`；当前 `VERIFIED_PASS_CURRENT` 只来自 v2.0.1 的 `EV-ALPHA-0028`。Beta 的 vendor 18/20 是 `SELF_REPORTED_ONLY`，不是当前 PASS。

## R6 — 自我报告不升格

`source.class` 三分（INDEPENDENT / SELF_REPORTED / PLATFORM_OBSERVED）。判 H04：自报事件挂独立 evaluator，或独立事件无哈希证据。N04 故意把 Beta 自报评测改成独立，被 H04 抓住。

## R7 — 失败不删除

失败台账由 INCIDENT 派生，`still_in_history=true`；`lifetime_failures` 包含 `VERIFIED_FIXED`。Alpha 两条 HIGH 修复后仍计 2，不是 0。删除 incident 后重链，REMEDIATION/RE_EVAL 仍引用该失败，判 H02。

## R8 — 修复验证不是声称

`VERIFIED_FIXED` 需要 REMEDIATION_VERIFIED + 独立 evaluator + 哈希证据 + 目标失败的 RE_EVALUATION PASS。少一项为 `CLAIMED_UNVERIFIED`。N05 去掉验证事件的独立评估者与证据，判 H05。

## R9 — 七类比较

Version-to-version、security、capability、evidence quality、dependency、permission、remediation verification 均有独立输出。1.0.1→2.0.0 安全 REGRESSION、依赖 REGRESSION、证据 DEGRADED、能力 REGRESSION、权限 MIXED。没有单一总分。

## R10 — 能力/权限/依赖语义

能力比较只比 level/status，不因证据指针变化误报；`bulk_export` 退役有声明原因，`summarize` A→B 才是降级。权限比较忽略 `net:none` 哨兵，能识别 `none→any` 扩张与 `any→allowlist` 收缩。依赖比较保留 CVE 字段，不判断可利用性。

## R11 — 证据哈希

事件内证据的 sha256 与实际 `evidence/EV-*.json` 字节一致；S10 全过。Beta 的私有/自报证据没有哈希，不被算作独立。哈希只证明包内自洽，不证明发布者身份。

## R12 — Registry 只读且不美化

`registry_adapter.py` 只调用 `os.path.getsize` 与读 JSONL，不写；输出 0 条目 / 0 字节 / `current_registry_verification=UNKNOWN`。空注册表不被写成 clean；`UNLINKED` 不被写成负面发现。

## R13 — 报告不越级

`example_report.md` 的当前视图、失败台账、版本时间轴、比较、来源、证据、Registry、边界八节，数字全部来自 `history_report.json`；不含 trust score，不把历史 PASS 写成当前，不把修复写成失败没发生。

## R14 — 负例可回归

5 个负例（N01–N05）全部被检出，且命中预期主码 H01/H02/H03/H04/H05。不是“任意报错就算过”。`history_validation.json` 的 `negative_cases` 逐条列出 expected 与 detected。

## R15 — 合成与未发布

README、主文档、示例报告都标注 `SYNTHETIC_SCENARIO`；未建仓库、未改仓库、未发布；外审包无回执，不得称已复核。视觉若声称任何数字，必须与 `history_report.json` / `history_validation.json` 对齐。

## R16 — 竞品矩阵不越级

`competitive_research.md` 的 22 家平台只引用公开厂商文档；每个“领先/落后”判断必须能落到 URL 和具体声明。不得把厂商自述写成独立实测，不得把“12 维证据链”写成所有维度全面超过。`best_practice_adoption.json` 必须保留 6 项 NOT_ADOPTED，不得把“7 项对齐”写成全覆盖。

## R17 — 检查点不冒充外部锚

`anchor_receipt.json` 仍声明 `external_anchor=false`、`verifiable_by_third_party=false`，这是本地锚层。`external_anchor_submission.json` 另记 RFC3161 TSA 回执：`anchor_target.txt.tsr`、serial `177833467`、genTime `20261125231500Z`；`verify_tsa.py` 必须验证摘要、CMS 签名和 `freetsa_cacert.pem` 直接签发链。

可以写“TSA 外部时间戳已验签”；不得写“OTS/Bitcoin 已确认”“已认证”“已外部复核”。OTS 四家日历返回 404，没有 OTS receipt，任何 OTS 声明都是 FAIL。TSA 证明“该摘要在该时间已存在”，不等于审计结论。

## R18 — OTel 准入不过度

`otel_bridge.py` 只允许“完成评测 + evaluator id + 可解析哈希证据”的 span 成为候选；工具 span 只能证据引用；候选 `chain_ready=false`、`can_change_current_status=false`。把 trace/span id 当证据、把候选自动入账，都是 FAIL。

## R19 — CI 门禁不重新打分

`uibc_gate.py` 只能读 `risk_policy_result.json` 的 decision 并映射退出码：0 允许/带披露、1 DENY、2 UNKNOWN。不得在门禁里另算分数、不得把退出码 0 写成认证通过。`ci_gate_example.yml` 必须标为未安装模板。

## R20 — 回归包不自动晋级

`regression_pack.py` 的 12 个用例只作为可审查输入；每个用例必须 `can_change_current_status=false`，不得自动写入 benchmark 或改变当前状态。把“生成用例”写成“已回归通过”，是 FAIL。

## R21 — 外审无回执不算复核

`external_review/REQUEST.md` 与 `receipt_template.json` 只是请求与模板。没有填好的 receipt 时，只能写“已准备外审包”，不得写“已外部复核/外部通过”。把复核编号当回执、把模板当结果，都是 FAIL。

## 复跑

```bat
python build_history.py
python history_engine.py
python history_lint.py
python registry_adapter.py
python render_example.py
python history_api.py
python build_checkpoints.py
python checkpoint_lint.py
python risk_policy.py
python uibc_gate.py --selftest
python regression_pack.py
python otel_bridge.py
```

附 Python 版本、机器、时间与完整 stdout。

## 回复格式

```
R1 PASS/FAIL — 文件:行 — 说明
...
总体结论：可接受 / 有保留可接受 / 不可接受
保留项（逐条）：
```

## 边界

- 不要求仓库写权限；本包不含仓库改动。
- 可指出 12 维/10 链接不足以表达某些变化，但请给反例，不要给风格偏好。
- “历史不得冒充当前”“失败不得被删除”“自报不得升格”是硬边界；若认为判定过严/过松，请给具体事件和反例。
