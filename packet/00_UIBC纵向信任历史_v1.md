# UIBC 纵向信任历史 v1.4

> 一次性基准回答“此刻怎样”；纵向历史回答“怎么变成此刻”。本阶段把后者做成可校验的事件流，同时拒绝把历史当成今天的验证。

**数据性质：** 全部为合成场景，不对应真实供应商、注册表条目或外部评测机构。未创建仓库、未修改仓库、未对外发布。

---

## 1. 先审计：四个现有能力各自能做什么

只读基线 `D:\Workbuddy\_uibc_pr280`。

### 1.1 Registry

三张 append-only JSONL：`certificates.jsonl`、`revocations.jsonl`、`disputes.jsonl`。当前三份文件都是 **0 字节 / 0 条目**。`registry_server/server.py` 只读，POST 明确 405。

已有：追加写、修正作为新条目、按 `created_at` 排序、签名者 `key_id`。

缺口：条目没有 `subject.version`，没有 previous/new state，没有 evaluator，没有 evidence link；`certificates` 只有 `evidence_root/key_id/issued_at/expires_at/cert_ref`，`revocations` 只有 `target_key_id/reason/key_id/signature/created_at`，`disputes` 只有 `package_ref/claim/raised_by/status/created_at`。因此空注册表只能读作 **UNKNOWN**，不能读作“无证书、无争议、无撤销”。

### 1.2 Lifecycle

`uibc_core/lifecycle.py` 有 10 种事件 `REGISTER/ACTIVATE/UPDATE/TRANSFER/DELEGATE/MIGRATE/SUSPEND/RESUME/REVOKE/RETIRE`，字段包括 `event_id/event_type/agent_id/timestamp/actor/payload_hash/previous_event/signature`。校验 L1–L12 覆盖顺序、唯一、链、SUSPEND→RESUME、终态、时间单调/未来容忍、actor 白名单、ACTIVATE 一次性、`sequence_number` 连续性。

这是全仓最接近“可验证历史”的机制，但仍只是生命周期维度：没有 capability/security/permission 等维度，没有 `state_before/state_after`，没有 evidence/evaluator，没有跨版本比较；日志在 `manifest.created_at` 处封存。

### 1.3 Evidence

`uibc_core/merkle.py` 提供 Merkle 包含证明，`uibc_core/chain.py` 提供线性 receipt chain（前一回执摘要、64 个 0 创世），`uibc_core/freshness.py` 提供 high-water mark（过期/分叉/跳步），`EVIDENCE-INDEX.md` 提供 L1–L4 证据分级。

已有的是**包级快照完整性**：一个包在某一刻的字节是否被改、是否在树里、是否比上次旧。缺的是跨版本的事件指针——同一能力在 1.0 与 2.0 的证据是否同一套、是否降级，现有结构回答不了。

### 1.4 Drift

仓库里没有一等公民的 drift 模块。相关能力是分散的：

- `freshness.evaluate`：stale / fork / skipped step，只针对 head 与 sequence。
- `adapters/a2a/backup.py`：文件级 drift。
- `uibc_core/memory.py`：明确写出 semantic drift 不在范围内。
- `tools/check_competitors.py`：生态数据 drift，与本主题无关。

缺 capability drift、permission drift、security drift、evidence-quality drift、version-to-version diff。本阶段不是再写一个 drift 检查器，而是把“变化”变成有前态、后态、证据和评估者的事件，再做分维度比较。

### 1.5 与既有阶段的关系

- 第六阶段透明度档案是**系统级六章**；本阶段是**主体级、事件级、跨版本**。
- 第十二阶段评估透明度框架是**单次结果的 19 字段披露**；本阶段引用其结果，但不替代它。
- 第十一阶段信任决策支持消费“当前事实”；本阶段补充“这些事实怎么来的、什么时候变坏、是否修好”。

---

## 2. 事件模型

一次变化一个事件，12 个维度：

`IDENTITY / VERSION / CAPABILITY / EVALUATION / SECURITY / EVIDENCE / DEPENDENCY / PERMISSION / LIFECYCLE / INCIDENT / REMEDIATION / RE_EVALUATION`

每个事件必须携带：

| 字段 | 含义 |
|---|---|
| `event_id`, `sequence` | 事件身份与追加序号 |
| `subject.id / owner / version` | 主体身份、所有者、版本 |
| `dimension`, `event_type` | 维度与事件类型 |
| `occurred_at`, `recorded_at` | 发生时间与入账时间；允许补录，不允许倒序入账 |
| `source.class / publisher / uri` | 来源类别、发布者、可定位地址 |
| `evaluator` | 评估者 id、版本、是否独立；无则显式 null |
| `evidence[]` | id、uri、sha256、media_type、availability |
| `evidence_status` | LINKED / SELF_REPORTED_ONLY / NOT_APPLICABLE / MISSING |
| `previous_state`, `new_state` | 该维度的完整前态与后态 |
| `result.status / summary` | PASS / FAIL / PARTIAL / INFO 与一句话 |
| `severity`, `failure_ref`, `metadata` | 严重度、失败引用、扩展信息 |
| `previous_event`, `previous_event_hash` | 线性链 |
| `event_hash` | `SHA-256(JCS(事件去掉 event_hash))` |

`previous_state` 必须等于重放后的该维度状态，`new_state` 是事件后的完整状态。这样“前态/后态”不是叙述，而是可重放检查的结构。

### 2.1 十个链接

题目要求的十项在事件内全部显式化：主体身份、版本、事件、时间戳、来源、证据、评估者、前态、后态、前一事件。缺失不能留空：`NOT_APPLICABLE` 是明确结论，`MISSING` 是缺陷。评估事件若声明 `INDEPENDENT`，必须有独立 evaluator 且有哈希证据；自我报告事件不得挂独立 evaluator。

### 2.2 来源三分

- `INDEPENDENT_SIMULATED`：场景内独立评估者/研究者，且证据有 sha256。
- `SELF_REPORTED_SIMULATED`：主体或其供应商自述。
- `PLATFORM_OBSERVED_SIMULATED`：注册/发布/激活日志，由平台侧记录。

三者不按数量互相折算。Beta 有 7 个 self-reported、1 个 independent，独立比例 0.125；这个比例不是“信任分”，只是来源结构。

---

## 3. 当前状态：历史 PASS 不自动变成今天 PASS

当前状态只由**最新一次** `EVALUATION_COMPLETED` 或 `RE_EVALUATION_COMPLETED` 推导：

- 必须独立 evaluator、哈希证据、`valid_until >= as_of`、结果 PASS，才是 `VERIFIED_PASS_CURRENT`。
- 自我报告 PASS 一律降为 `SELF_REPORTED_ONLY`。
- 过期 PASS 降为 `HISTORICAL_ONLY_STALE`。
- 当前 basis 的版本必须等于历史里的最新版本；拿旧版本评测冒充当前，判 H03。

Alpha 的 v1.0.0 曾 32/36 PARTIAL，`valid_until=2026-04-15`；到 as_of 2026-11-25 早已过期，绝不能因为“曾经 PASS”就说现在 PASS。当前 `VERIFIED_PASS_CURRENT` 只来自 `EV-ALPHA-0028`（v2.0.1，42/42，独立，有效至 2027-05-19）。

Beta 的 vendor 说 18/20 PASS，但没有 evaluator、没有 case log、没有有效期；当前状态是 `SELF_REPORTED_ONLY`，且另有一条 HIGH 事件仍 `OPEN`。它的 `result` 字段仍是 PASS，但 PASS 只属于 vendor 的陈述，不是当前验证。

---

## 4. 失败不可被删除

失败台账由 `INCIDENT` 事件派生，状态只有三种：

- `OPEN`
- `CLAIMED_UNVERIFIED`
- `VERIFIED_FIXED`

`VERIFIED_FIXED` 要求同时满足：有 `REMEDIATION_VERIFIED` 链接该失败；该事件有独立 evaluator 与哈希证据；存在 `RE_EVALUATION_COMPLETED`，其结果 PASS、独立、目标是该失败。少一项就是 `CLAIMED_UNVERIFIED`。

即使修复完成，失败仍 `still_in_history=true`，生命周期计数不减。Alpha 两条 HIGH 失败都已 `VERIFIED_FIXED`，但 `lifetime_failures=2`，不是 0。Beta 一条 HIGH 仍 `OPEN`，`open_failures=1`。

结构上，修复事件若引用一个已不存在于 incident 历史中的失败，判 H02——这就是“改动抹掉旧失败”的可检测形态。

---

## 5. 七类比较

| 类型 | 输出 | 不做什么 |
|---|---|---|
| Version-to-version | 12 维状态差异、变更维度、总 verdict | 不折算成单一分 |
| Security regression | open findings、最高严重度方向 | 不把“扫描没报”当安全 |
| Capability regression | added / removed / degraded / declared retirement | 缺失不等于从未存在 |
| Evidence quality | public hashed 数、独立比例 | 不把 self-reported 计数当独立 |
| Dependency change | 新增/删除/版本变化、CVE 状态 | 不判断 CVE 可利用性 |
| Permission change | scope 增删、egress 方向 | 不把 `MIXED` 说成净改善 |
| Remediation verification | VERIFIED / CLAIMED_UNVERIFIED / OPEN | 不把“宣称修复”当修复 |

Alpha 的 `1.0.1 → 2.0.0` 是设计好的反例：安全 0→2 个 HIGH、出口 `none→any`、新增 `requests 2.31.0`（CVE-2024-35195）、`summarize` 从 A 降到 B、独立证据比例 0.75→0.6667。五个维度同时变差，`2.0.0 → 2.0.1` 才由独立复评测拉回。这里没有“总分下降 12 分”这种输出，因为总分会把五种不同风险压成一个不可解释的数。

`PERMISSION_CHANGE` 判 `MIXED`：新增 `net:egress:any`、`web:search`、`tool:web_search`，同时退役 `tool:bulk_export`。扩张与收缩同时存在，不能简写成“权限优化”。

---

## 6. Registry integration

`registry_adapter.py` 只读三张 JSONL，输出 `registry_link.json`：

```json
{"status":"EMPTY","total_entries":0,
 "current_registry_verification":"UNKNOWN"}
```

历史事件通过 `metadata.registry_refs` 挂注册表条目。当前没有引用，所以 `UNLINKED`。`UNLINKED` 不是负面发现，是“没有可核验的注册表引用”。空注册表不能证明没有撤销或争议；反过来，有条目也必须验签后才能使用。

设计上，注册表写入不是历史写入：注册表新增条目应产生一个 `PLATFORM_OBSERVED` 历史事件，而不是回写旧事件。这样 registry 的 append-only 与 history 的 append-only 各自保持。

---

## 7. MVP 与 API

数据：

- Alpha：32 事件，4 个版本，12 维全覆盖。
- Beta：8 事件，1 个版本，8/12 维；缺 SECURITY、DEPENDENCY、REMEDIATION、RE_EVALUATION。

实现：

- `build_history.py`：生成事件、证据包、链。
- `history_engine.py`：链校验、重放、版本快照、比较、失败台账、当前视图、报告。
- `history_lint.py`：Schema、H01–H13、5 个负例。
- `registry_adapter.py`：只读注册表状态。
- `history_api.py`：只读函数 API，统一 envelope `{ok, data|error, evidence_refs, limitations}`。

API 操作：`list_histories`、`get_history`、`get_current`、`get_failures`、`compare`、`get_registry`、`validate`。没有写端点。

实测：

- Schema：根 2/2，事件 40/40。
- 校验：**11/11**。
- 比较类型：**7/7**。
- 链接率：Alpha 1.0；Beta 0.9091（自我报告事件缺证据是事实，不是隐藏）。
- API selftest：**10/10**。
- 负例：**5/5**，预期主码全部命中（H01、H02、H03、H04、H05）。
- 注册表：0 条目，UNKNOWN。

---

## 8. v1.4：竞品基准、检查点、外部锚与执行闭环

### 8.1 竞品调研结论

`competitive_research.md` / `.json` 对照 22 家平台与 3 项标准。方法边界：只读公开厂商文档，未购买租户、未运行私有 demo、未做独立性能测评，因此矩阵记录的是“厂商自述”，不是第三方实测。第二圈新增 Comet Opik、Patronus、TruLens、AgentOps、Datadog、Fiddler、Arthur、LangWatch、AWS AgentCore、Google Vertex AI，覆盖开源全栈、云托管、模拟用户、幻觉检测和治理邻近产品。

| 平台 | 强项 | 我们是否领先 |
|---|---|---|
| LangSmith | 评测、实验对比、在线 evaluator、人工标注 | 事件链/当前状态/12 维 diff 领先；评测执行落后 |
| Braintrust | CI 阻断、dataset 版本、生产失败转回归 | 链与失败保留领先；CI 与 dataset 版本落后 |
| Arize AX / Phoenix | trace 级评测、统计漂移、开源自托管 | 逐版本安全/权限/能力回归领先；trace 规模落后 |
| Langfuse | 开源自托管、dataset 对齐比较、binary pass/fail 建议 | 事件链与当前状态领先；UI/规模落后 |
| W&B Weave | leaderboard、code/dataset/scorer lineage | 密码学账本领先；可视化落后 |
| MLflow | trace 数据模型、judge 复用、采样 | 当前/历史状态机领先；生态落后 |
| Galileo | 运行时护栏、低延迟评分、失败模式发现 | 不可变历史领先；运行时拦截落后 |
| Promptfoo | 红队广度、CI、model drift | 信任台账领先；攻击语料落后 |
| Inspect AI | `.eval` 日志、样本级检查、重新评分 | 跨版本账本领先；评测框架成熟度落后 |
| IBM watsonx.governance | 资产发现、factsheet、Enforcement Tracking | 事件级哈希链领先；企业治理落后 |
| Credo AI | 策略包、注册表、持续监控、人工升级 | 事件级可证伪领先；合规包落后 |
| Microsoft Foundry + Entra Agent ID | 身份注册、telemetry、告警、计划红队 | 评测证据账本领先；身份平台落后 |

**定位：不做评测执行层的替代品。** UIBC 是 LangSmith/Braintrust/Arize/MLflow 之上的“保证账本”：接入他们的评测结果，再补来源分层、当前状态、失败保留和 12 维版本 diff。全面超越只成立于“纵向可审计性”这一层，不成立于评测规模、企业治理或 OTS/Rekor 透明日志。

对照标准：NIST AI 600-1 MS-2.8-003 要求 tamperproof history 与版本控制；OWASP Agentic/AISVS 要求带 `prev_hash`、payload/policy/result hash 的签名动作记录；OpenTelemetry GenAI 提供 `gen_ai.*` 与 `tool.name` 等互操作属性，但 trace/span id 不是密码学证据。UIBC 补的是把这些要求落成事件 schema、链规则、H01–H13 和当前状态机。

### 8.2 检查点与锚定回执

- `build_checkpoints.py`：每 8 个事件生成一个 checkpoint，含 event_hashes、Merkle root、previous_checkpoint_root、checkpoint_hash。Alpha 4 个、Beta 1 个。
- `anchor_receipt.json`：只锚定最新 checkpoint 的 root/height/hash；`mode=LOCAL_SYNTHETIC`、`external_anchor=false`、`verifiable_by_third_party=false`。
- `checkpoint_lint.py`：C01–C07，实测 15/15。
- N06：删除 `INC-ALPHA-001`、重算全链、重建 checkpoints，但锚定回执不变；最新 root/height 不匹配，C06 捕获。
- N07：若攻击者同时改锚定回执，本地锚确认检不出。C07 记录的是已知边界，不是安全控制通过。
- 边界：若攻击者能同时改锚定回执，本地锚无效。这不是 Rekor/OTS/TSA 第三方证明。

### 8.2b 外部锚：RFC3161 TSA 已验签，OTS 未通

`anchor_target.txt` 的 SHA-256 为 `f74a034343765a26…`。已按批准提交到 FreeTSA `https://freetsa.org/tsr`，返回 RFC3161 token（serial `177833467`，genTime `20261125231500Z`）。`verify_tsa.py` 已验证：消息摘要匹配、CMS 签名有效、TSA 证书由 `freetsa_cacert.pem` 直接签发。

状态为 `SUBMITTED_TSA_VERIFIED`：`submitted=true`、`external_anchor=true`、`external_anchor_final=true`，`anchor_type=RFC3161_TSA`。OTS 四家公共日历均返回 404，没有 OTS receipt，因此不宣称 OTS。

本地 `anchor_receipt.json` 仍是 `external_anchor=false`，它和外部 TSA receipt 是两层证据。C07 记录的“只查本地回执时 N07 不可检”仍然成立；加入 TSA receipt 后，同时改 target 和本地回执会与 TSA 的旧摘要冲突，但必须独立验签 TSA 才能发现。

### 8.2c 最佳实践采纳表

`best_practice_adoption.json` 把 18 项行业最佳实践映射到 UIBC：ADOPTED 7 项、PARTIAL 5 项、NOT_ADOPTED 6 项。新增对齐的是 CI 门禁、失败转回归、PDF 报告、外部时间戳；明确不做在线采样、runtime guardrail、红队语料库、turnkey judge 库、adaptive rubric、低延迟本地评分。

### 8.2d CI 门禁

`uibc_gate.py` 只读 `risk_policy_result.json`，不重新打分。Alpha 返回 0（允许但披露），Beta 返回 1（DENY），缺失历史返回 2（UNKNOWN）。自测 6/6；`gate_result.json` 保留判定与阻断项，`ci_gate_example.yml` 是未安装的 GitHub Actions 模板。

### 8.2e 失败回归包与 PDF

`regression_pack.py` 把失败和回归比较转成 12 个可审查用例：3 条失败、7 条维度守卫、2 条修复校验。每个用例 `can_change_current_status=false`，不从失败直接改当前状态；自测 6/6。`history.pdf` 由 `history.html` 导出，用于离线评审，并记录 TSA 验签状态与 OTS 未通边界。

### 8.3 用户阈值策略

`risk_policy.example.json` 把“可接受”定义成可审计阈值，不产生通用信任分：

| 维度 | 阈值 |
|---|---|
| CURRENT | 必须 `VERIFIED_PASS_CURRENT`、独立、有 `valid_until`、180 天内 |
| SECURITY | 不得有 HIGH/CRITICAL open finding |
| PERMISSION | 不得 `network_egress=any` |
| EVIDENCE | 独立比例 ≥0.5、公开哈希 ≥2 |
| DEPENDENCY | 不得有 HIGH/CRITICAL CVE |
| REMEDIATION | open=0 且全部 VERIFIED |
| INCIDENT | 不得有 open HIGH/CRITICAL |
| COVERAGE | SECURITY/DEPENDENCY/REMEDIATION/RE_EVALUATION 必须已声明 |

实测 `risk_policy_result.json`：

- Alpha：`ALLOW_WITH_DISCLOSURE`，0 个阻断失败；披露 registry UNKNOWN、数据为 SYNTHETIC。
- Beta：`DENY`，阻断 CURRENT、SECURITY、PERMISSION、EVIDENCE、DEPENDENCY、REMEDIATION、INCIDENT、COVERAGE。

### 8.4 OTel GenAI 准入桥

`otel_bridge.py` 读取 `otel_spans.example.jsonl` 5 个 span：

- invoke_agent 根：只作上下文，不作信任事件。
- 2 个 execute_tool（ALLOW / DENY）：只作证据引用，永不成为信任事件。
- 1 个完成评测，带 evaluator id、哈希证据且本地可解析：成为候选事件，但 `chain_ready=false`、`can_change_current_status=false`，独立性 `UNVERIFIED`。
- 1 个 vendor 自报无证据评测：拒绝。

结果：1 候选 / 2 拒绝 / 2 仅证据引用，6/6 检查通过。OTel 的标准属性保证互操作，不保证独立性；候选必须经人工或策略批准、补 subject version、previous_state 重放和链位置后才能入账。

### 8.5 v1.4 复跑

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
python competitive_lint.py
python external_anchor.py
python verify_tsa.py
python build_history_visual.py
```

预期：11/11、10/10、15/15、9/9、ALLOW_WITH_DISCLOSURE/DENY、gate 6/6、regression 6/6、12 cases、OTel 6/6、TSA 验签通过、external_anchor=true。

---

## 9. 明确不声称

1. **链的完整性是内部一致性，外部锚是独立时间证明。** 本地 checkpoint + 锚定回执能抓住“改历史但不动回执”的全链重写；N07 明确确认：若同时改本地回执，仅查本地锚检不出。RFC3161 TSA receipt 对 `anchor_target.txt` 的旧摘要提供外部时间证明，但必须独立验签；它不等于 OTS/Bitcoin 证明，也不等于认证。
2. **来源标签是场景内声明。** `INDEPENDENT_SIMULATED` 不代表真实第三方；合成数据无法制造真实独立性。
3. **证据哈希只证明包内自洽。** 本地 JSON 的 sha256 命中，不证明发布者身份或内容真实。
4. **不判断评测本身是否正确。** 框架检查记录完整性与主张纪律，不替 evaluator 背书的正确性。
5. **不认证。** `VERIFIED_PASS_CURRENT` 只对声明 suite 和有效窗口成立，不是认证，不是跨 evaluator 等价。
6. **注册表为空不等于干净。** `UNKNOWN` 必须原样保留。
7. **外审包无回执。** 不得称“已外部复核”。

未创建仓库、未修改仓库、未对外发布；所有原型只在交付目录。
