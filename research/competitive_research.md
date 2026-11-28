# UIBC 纵向信任历史：竞品全景、差距与 v1.4 超越路径

版本：v1.4.1 竞品册（30 家平台 + 3 项标准）  
日期：2026-11-26  
方法：只读公开厂商文档与产品页；未购买租户、未运行私有 demo、未做独立性能测评。下表是“厂商自述能力”，不是第三方实测结论。  
配套数据：`competitive_research.json`。

## 1. 结论先说

**不要在所有维度都宣称“全面超越”。** 在评测执行、trace 接入、在线监控、CI 红队、企业治理注册表这些维度，LangSmith、Braintrust、Arize、Langfuse、MLflow、Promptfoo、Credo、IBM、Microsoft 比我们成熟得多。硬说超过，外审第一轮就会被拆。

**真正能超越的位置是“保证层”，不是“评测层”。** 上述平台回答“这次跑得怎么样”；UIBC 纵向历史回答“从 1.0.0 到 2.0.1，谁能证明哪一次通过仍然有效，哪一次失败被修复，哪一次能力/权限/依赖退化了”。这是他们公开文档里没有连成闭环的部分。

因此 v1.4 的策略是 **“接入他们的强项，补上他们不做的账本”**：

1. 用 OTel GenAI 桥接接入主流 trace，但只把“带哈希证据的完成评测”作为候选事件，工具调用永远不能变成信任事件。
2. 用本地检查点 + 锚定回执，把“全链重写”从不可检变成可检；同时明确它仍不是 Rekor/OTS/TSA 的第三方证明。
3. 用用户自有阈值策略，把“当前状态”翻译成 ALLOW / ALLOW_WITH_DISCLOSURE / DENY，而不是再造一个通用信任分。
4. 把行业最佳实践逐项标成 ADOPTED / PARTIAL / NOT_ADOPTED，承认 18 项里真正对齐 7 项。

## 2. 能力矩阵

图例：● 强；◐ 部分/有限；○ 公开文档未见到。矩阵只比较公开可核对的声明，不做打分加总。

| 平台 | 定位 | 离线评测 | 在线评测 | Trace | 实验对比 | CI 阻断 | 漂移 | 治理注册表 | 事件级哈希链 | 当前/历史硬隔离 | 失败不删除 | 外部锚 | 开源自托管 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LangSmith | evaluation + observability | ● | ● | ● | ● | ◐ | ◐ | ◐ | ○ | ◐ | ◐ | ○ | ◐ |
| Braintrust | evaluation + observability | ● | ● | ● | ● | ● | ◐ | ○ | ○ | ◐ | ◐ | ○ | ◐ |
| Arize AX / Phoenix | observability + evaluation | ● | ● | ● | ● | ◐ | ● | ◐ | ○ | ◐ | ◐ | ○ | ● |
| Langfuse | observability + evaluation | ● | ● | ● | ● | ● | ◐ | ○ | ○ | ◐ | ◐ | ○ | ● |
| W&B Weave | evaluation + observability | ● | ◐ | ● | ● | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ◐ |
| MLflow | evaluation + tracing + monitoring | ● | ● | ● | ● | ◐ | ◐ | ◐ | ○ | ◐ | ◐ | ○ | ● |
| Galileo | agent observability + runtime guardrails | ● | ● | ● | ◐ | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ○ |
| Promptfoo | eval + red team CI | ● | ○ | ◐ | ◐ | ● | ● | ○ | ○ | ○ | ◐ | ○ | ● |
| Inspect AI | eval framework | ● | ○ | ○ | ◐ | ◐ | ○ | ○ | ○ | ○ | ◐ | ○ | ● |
| IBM watsonx.governance | AI governance | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ◐ | ◐ | ◐ | ○ | ○ |
| Credo AI | AI governance | ◐ | ◐ | ◐ | ○ | ◐ | ● | ● | ◐ | ◐ | ◐ | ○ | ○ |
| Microsoft Foundry + Entra Agent ID | observability + agent identity | ● | ● | ● | ● | ◐ | ● | ● | ◐ | ◐ | ◐ | ○ | ○ |
| **UIBC 纵向历史 v1.4** | **保证账本** | ◐ | ◐ | ◐ | ● | ◐ | ● | ◐ | **●** | **●** | **●** | **● TSA 已验签** | ● 本机可跑 |
| Comet Opik | open-source eval + observability | ● | ● | ● | ● | ● | ◐ | ○ | ○ | ◐ | ◐ | ○ | ● |
| Patronus AI | eval + hallucination detection | ● | ◐ | ● | ● | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ○ |
| TruLens | open-source eval + tracing | ● | ◐ | ● | ◐ | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ● |
| AgentOps | agent observability + eval | ● | ◐ | ● | ◐ | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ● |
| Datadog LLM Observability | observability + evaluation | ● | ● | ● | ● | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ○ |
| Fiddler AI | observability + governance | ● | ● | ● | ● | ◐ | ◐ | ● | ◐ | ◐ | ◐ | ○ | ○ |
| Arthur AI | AI governance + observability | ● | ● | ● | ◐ | ◐ | ● | ● | ◐ | ◐ | ◐ | ○ | ◐ |
| LangWatch | agent simulation + eval | ● | ● | ● | ● | ● | ◐ | ○ | ○ | ◐ | ◐ | ○ | ◐ |
| Amazon Bedrock AgentCore | managed agent runtime + eval | ● | ● | ● | ◐ | ◐ | ◐ | ◐ | ○ | ◐ | ◐ | ○ | ○ |
| Google Vertex AI Gen AI Evaluation | managed evaluation | ● | ◐ | ◐ | ● | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ○ |
| Vellum | prompt/workflow + evaluation | ● | ◐ | ◐ | ● | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ○ |
| WhyLabs + LangKit | LLM monitoring + guardrails | ◐ | ● | ◐ | ◐ | ◐ | ● | ◐ | ○ | ◐ | ◐ | ○ | ◐ |
| Confident AI / DeepEval | eval framework + CI | ● | ◐ | ◐ | ● | ● | ◐ | ○ | ○ | ◐ | ◐ | ○ | ● |
| Pydantic Logfire | observability + evaluation | ◐ | ● | ● | ◐ | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ◐ |
| Traceloop / OpenLLMetry | OTel instrumentation + observability | ◐ | ● | ● | ◐ | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ● |
| Giskard | testing + red teaming | ● | ◐ | ◐ | ◐ | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ● |
| Evidently AI | monitoring + evaluation | ● | ● | ◐ | ◐ | ◐ | ● | ○ | ○ | ◐ | ◐ | ○ | ● |
| New Relic AI Monitoring | observability + monitoring | ◐ | ● | ● | ◐ | ◐ | ◐ | ◐ | ○ | ◐ | ◐ | ○ | ○ |

这张表刻意把 UIBC 的“评测执行”标成 ◐：我们不生产 judge、不跑红队语料、不做生产 trace 采样。把强项标成 ●，把弱项标成 ◐/○，才经得起外部 AI 逐格追问。

## 3. 逐家判断：他们强在哪，我们差在哪

### 3.1 LangSmith

公开文档给出离线/在线 evaluation、datasets、evaluators、experiments，实验对比原生标红 regression、标绿 improvement；annotation queue 支持人工标注；生产失败 trace 可回流 dataset；online evaluator 支持采样、异常检测和告警。  
**他们赢**：评测工作流、实验对比 UX、生产采样、人工标注、规模。  
**我们赢**：没有事件级 SHA-256 链，没有“历史 PASS 不能当当前 PASS”的硬状态机，没有 12 维版本 diff。  
**结论**：把 LangSmith 当“评测前端”，UIBC 当“结论账本”。不要正面比 judge 数量。

### 3.2 Braintrust

datasets + task + scorers；生产 trace 一键进 dataset；GitHub Action 可按阈值阻断；`runMode` / `isFinal` 区分非最终子集运行；dataset version history / snapshots；Git metadata 绑定实验与代码版本；online scoring 回流。  
**他们赢**：CI 阻断、dataset 版本、代码版本绑定、生产失败转回归。  
**我们赢**：dataset version history 不是 append-only 事件链；没有失败登记不删除；没有“独立评测者 + 哈希证据 + 有效期”三条件合成的当前状态。  
**结论**：把 Braintrust 的 CI 结果作为候选证据接入，UIBC 决定它能不能升级为当前通过。

### 3.3 Arize AX / Phoenix

生产 observability + evaluation；OpenTelemetry / OpenInference；span/trace/session 级评估；离线与在线；dataset/experiment 对比；drift 监控支持 PSI、KL、JS、KS；Phoenix 可自托管，AX 为企业版。Arize 自己的对比文章把 LangSmith、Braintrust、Langfuse、W&B Weave、Comet Opik 并列为候选，并强调 agent 要评 tool selection、arguments、path、error recovery、multi-turn、task success。  
**他们赢**：trace 级 agent 评测、统计漂移、开源自托管、生产规模。  
**我们赢**：PSI/KL 看分布漂移，不看“安全 open 0→2、权限 none→any、依赖新增 CVE”这类逐版本状态回归；没有证据哈希链和当前状态证明。  
**结论**：用 OTel 桥接吃他们的 trace，用 UIBC 的 12 维 diff 补“这次版本到底退了什么”。

### 3.4 Langfuse

tracing、datasets、experiments、scores；实验 compare 以 dataset item 对齐，标 green/red delta；GitHub Action 可按阈值失败；dataset versioning；官方建议 binary pass/fail 优于 1–5 分，减少跨 evaluator 漂移。  
**他们赢**：开源自托管、trace UI、dataset 对齐比较、评测漂移的务实建议。  
**我们赢**：没有逐事件链、没有当前/历史状态机、没有 12 维审计记录。  
**结论**：Langfuse 的 binary pass/fail 建议可以吸收为 UIBC 的“结果判定优先二值”，但 UIBC 还要保留 42/42 这类计数分母，不把 98.4 和 36/36 混成同一尺度。

### 3.5 W&B Weave

Evaluation = dataset + scorers；发布 leaderboard；eval 结果、trace lineage、code/dataset/scorer 版本追踪；online evaluations；对比多模型。  
**他们赢**：leaderboard、lineage、可视化对比。  
**我们赢**：lineage 是复现元数据，不是密码学信任链；没有失败永不删除的台账，没有当前状态门。  
**结论**：leaderboard 可以展示排名，但不能展示“这个第一名的通过是否仍有效”。UIBC 的当前状态必须独立于 leaderboard 名次。

### 3.6 MLflow

traces 为核心；`mlflow.genai.evaluate()` 用 dataset + scorer + predict fn；生产自动 LLM judge 按采样率跑；开发与生产用同一 scorer；trace evaluation、feedback、monitoring。  
**他们赢**：trace 数据模型、judge 复用、采样控制、开源生态。  
**我们赢**：没有事件哈希链、没有当前/历史状态机、没有不可删除的失败台账。  
**结论**：MLflow 适合做“证据生产”，UIBC 适合做“证据入账”。二者不是替代关系。

### 3.7 Galileo

agent observability + runtime intervention；Luna-2 小模型做低延迟评分；Signals 自动发现失败模式；eval-to-guardrail；100% traffic coverage 的成本主张；产品文档把 agent 测试、指标与运行时保护放在同一平台。  
**他们赢**：运行时护栏、低延迟评分、失败模式发现、生产覆盖。  
**我们赢**：运行时信号不是不可变信任历史；没有 12 维版本 diff 和证据链。  
**结论**：Galileo 的 runtime intervention 是“现在拦住”，UIBC 是“事后证明拦了什么、修了什么、是否仍然有效”。两者可以串行，不冲突。

### 3.8 Promptfoo

eval + red team 两条 CI 工作流；JSON/HTML/JUnit 输出；`--tag` 附 CI run id / git sha；model drift 专题建议 scheduled red-team + custom tests 组合；OTel tracing 可把 tool call 作为红队证据。  
**他们赢**：红队广度、CI 易用性、攻击语料、开源。  
**我们赢**：没有信任注册表、没有当前状态证明、没有 append-only 逐事件记录。它靠“再跑一次”发现漂移，我们靠“证明历史”发现漂移。  
**结论**：把 Promptfoo 的红队结果作为 SECURITY 证据候选，但不能让它自动改当前状态。

### 3.9 Inspect AI

eval 任务 + dataset + scorer；每次 eval 写 `.eval` 日志，含 results.scores、samples、stats、eval.config；`inspect view`、`samples_df()` / `evals_df()`；可对已有 log 重新 score，但明确提示只对可信日志运行。  
**他们赢**：可复现 eval 日志、样本级检查、重新评分、开源。  
**我们赢**：日志不是跨版本信任账本；没有证据链、当前状态规则、失败不删除保证。  
**结论**：Inspect 的“只对可信日志重新评分”与 UIBC 的“只对带哈希证据的评测升格”是同一安全直觉，可以互相引用。

### 3.10 IBM watsonx.governance

AI asset discovery（agent/tools/MCP/LLM）、版本变化与工具增删审计、AI Factsheets、生命周期跟踪、持续监控、Enforcement Tracking 把 agent 评估指标转为治理证据；2026-10 集成 Langfuse 与 Arize AX，并支持 OWASP Agentic Top 10 静态代码评估。  
**他们赢**：企业治理深度、资产发现、factsheet、合规集成、规模。  
**我们赢**：审计轨迹和 factsheet 是治理制品，不是逐事件 SHA-256 链；没有 previous_state 重放和当前状态门。  
**结论**：IBM 是最接近的治理竞品。UIBC 应明确“我们不是替代 IBM，而是给它提供一个可独立复核的事件账本格式”。

### 3.11 Credo AI

AI registry/discovery、continuous monitoring、drift detection、policy packs（EU AI Act / NIST AI RMF / ISO 42001 / SOC 2）、审计 artifacts、trace-level runtime governance、human-in-the-loop escalation；强调 register、assess、govern、monitor、report 全生命周期。  
**他们赢**：监管策略包、企业注册表、持续监控、人工升级。  
**我们赢**：policy pack + audit artifact 不是 append-only 事件链；没有历史 PASS 与当前 PASS 的硬隔离，没有 12 维版本 diff。  
**结论**：Credo 的 policy pack 可以映射到 UIBC 的 `risk_policy.example.json`，但 UIBC 的判定必须可回到逐条事件和哈希证据。

### 3.12 Microsoft Foundry + Entra Agent ID

Foundry：evaluation + tracing + monitoring；continuous evaluation 按采样率；scheduled evaluation/red teaming；Agent Monitoring Dashboard 展示 token、latency、success rate、evaluation、red teaming；OTel GenAI 语义约定；Azure Monitor alerts；drift detection；model leaderboards。Entra Agent ID：agent registry、sponsor、lifecycle workflows、least-privilege identity、OAuth/OIDC。  
**他们赢**：身份平台、企业 telemetry、告警、计划红队、leaderboard、区域规模。  
**我们赢**：Entra 管身份，不管评测证据；Foundry 管运行监控，不管不可变 12 维版本历史。没有逐事件哈希链和当前/历史证明。  
**结论**：Entra 是身份真源，UIBC 可以作为“评测证据真源”挂在它旁边；不要冒充身份注册表。

### 3.13 第二圈 10 家：开源、云托管、模拟与治理邻近产品

| 平台 | 强项 | 我们的位置 |
|---|---|---|
| Comet Opik | Apache-2.0 全栈、trace、dataset/experiment、PyTest CI、在线规则 | 开放性与规模强于我们；无事件链/当前状态 |
| Patronus AI | 50+ 评测器、Lynx 幻觉模型、Percival 失败模式 | 评测器强；无 12 维账本 |
| TruLens | agentic 指标、feedback 模板、CoT 理由、开源 | 指标与理由强；无失败不删除台账 |
| AgentOps | telemetry 转 dataset 候选、replay、三种评测路径 | 明确自称“不是安全边界”，正好由 UIBC 补上 |
| Datadog LLM Observability | 托管评测、APM、topic 聚类、DeepEval 可移植 | 生产规模强；无证据链 |
| Fiddler AI | 环境内 Centor 评分、<80ms guardrail、注册表、执法审计 | 治理和运行时强；审计轨迹不是逐事件链 |
| Arthur AI | 发现 shadow agent、策略/attestation、审计日志/lineage | 发现与治理强；无当前/历史硬隔离 |
| LangWatch | 模拟用户、scenario suite、pairwise judge、红队 | 模拟与红队强；无事件链 |
| Amazon Bedrock AgentCore | 13 个内置 evaluator、CloudWatch、OTel、Identity/Policy | 托管规模强；CloudTrail 不是评测证据链 |
| Google Vertex AI Evaluation | adaptive rubrics、pointwise/pairwise、ROUGE/BLEU、tool-call 指标 | rubric 生成强；无纵向账本 |

这 10 家把“评测执行、模拟、运行时、云托管”推到更高水平，也把 UIBC 的定位逼得更清楚：**不做另一个 eval 平台，做它们之上的保证账本。**


### 3.14 第三圈 8 家：评测框架、监控、OTel 与 APM

| 平台 | 强项 | 我们的位置 |
|---|---|---|
| Vellum | prompt/workflow 管理、eval run、test suite、dataset 对比 | 工作流与评测 UX 强；无逐事件链和当前状态 |
| WhyLabs + LangKit | 文本质量/相关性/注入/毒性指标、whylogs、漂移与阈值监控 | 监控与安全指标强；观测不等于信任账本 |
| Confident AI / DeepEval | 50+ 指标、pytest 风格 CI、数据集、红队、托管报告 | 指标与 CI 强；测试结果不是不可删除历史 |
| Pydantic Logfire | OTel 原生 trace/log/metric、Pydantic 集成、面板与告警 | 接入与关联强；不判定历史 PASS 是否仍当前 |
| Traceloop / OpenLLMetry | 广覆盖框架插桩、OTel 可移植、托管 trace 与评测 | 插桩强；span 不是证据来源分层 |
| Giskard | 自动测试生成、漏洞扫描、RAG 评测、开源 | 预部署测试强；扫描报告不是纵向账本 |
| Evidently AI | 数据/模型监控、漂移检验、LLM 评测预设、报告 | 统计漂移与报告强；无版本级信任状态 |
| New Relic AI Monitoring | APM 内 AI trace、token/延迟/错误、告警、企业集成 | 生产运维强；APM 数据不是密码学证据链 |

这 8 家把“评测执行、监控、插桩、APM”继续做深，也再次确认 UIBC 的位置：**不生产 judge、不替代监控，只做它们之上的保证账本。**

## 4. 标准侧：我们补的是哪一段

**NIST AI RMF GenAI Profile**：MS-2.8-003 要求用数字内容透明方案记录每次生成、修改、共享，提供 tamperproof history，并用版本控制跟踪 AI 生命周期变化；MG-4.1-006 要求跟踪数据集修改的 provenance。它给方向，不给事件 schema、链规则、当前状态规则。UIBC 把这段落成 H01–H13 和 12 维事件模型。

**OpenTelemetry GenAI**：`gen_ai.operation.name`、`gen_ai.agent.id`、`gen_ai.conversation.id`、`tool.name`、`gen_ai.tool.call.id` 等是互操作属性；W3C trace/span id 是关联元数据，不是密码学证据。v1.4 的 OTel 桥因此只把“完成评测 + evaluator id + 可解析哈希证据”作为候选，工具 span 只做证据引用。

**OWASP Agentic Top 10 / AISVS**：要求唯一 agent 身份、签名时间戳动作记录、hash-chain receipt（chain_id、prev_hash、payload hash、policy hash、result hash、agent identity），以及不可变审计日志。UIBC 已有链、失败保留和 RFC3161 TSA；仍没有 Rekor/OTS 透明日志，这一点继续明示，不用本地回执冒充第三方证明。

## 5. 差距分析：六个必须承认的落后项

1. **生产 trace 规模**：我们没有采样、流式接入、多租户存储。竞品按百万 span 设计，我们是单机 JSON。
2. **Judge 与红队语料**：LangSmith/Braintrust/Galileo/Promptfoo 有成熟 scorer 和攻击库；我们只有 42 条声明套件。
3. **企业注册表与责任链**：Credo/IBM/Entra 有 sponsor、资产发现、策略包；我们只有 0 字节 registry 的只读适配。
4. **外部锚**：有 RFC3161 TSA 回执并已验签；仍没有 OTS/Rekor 透明日志。TSA 证明“某时刻摘要已存在”，不证明 Bitcoin 确认或审计结论。
5. **UI 与告警**：单页 HTML，无多租户、无告警、无权限。
6. **独立测评**：竞品数据是厂商自述，我们的 98.4/36/36 也仍是合成场景；双方都不能把自述当认证。

## 6. v1.3 已落地的七项增强

### 6.1 检查点 + 锚定回执：把“全链重写”变成可检

- 每 8 个事件一个 checkpoint，含 event_hashes、Merkle root、previous_checkpoint_root、checkpoint_hash。
- `anchor_receipt.json` 只锚定最新 checkpoint 的 root/height/hash，明确 `mode=LOCAL_SYNTHETIC`、`external_anchor=false`、`verifiable_by_third_party=false`。
- 负例 N06 删除 `INC-ALPHA-001`、重算全链、重建 checkpoints，锚定回执不变，C06 捕获 root/height 不匹配。
- 负例 N07 若攻击者同时改锚定回执，本地锚确认检不出；C07 明确记录这条局限，不写成安全通过。
- **仍不宣称**：如果攻击者能同时改锚定回执，本地锚无效。真实外部锚是下一阶段，不是本阶段。

实测：`anchor_validation.json` 15/15，C06、C07 通过。

### 6.2 用户阈值策略：不做通用信任分

`risk_policy.example.json` 把“可接受”定义成可审计阈值：当前状态必须 `VERIFIED_PASS_CURRENT`、独立、有有效期、180 天内；安全不得有 HIGH/CRITICAL；权限不得 `egress:any`；独立证据比例 ≥0.5、公开哈希 ≥2；依赖不得有 HIGH/CRITICAL CVE；修复必须全部 VERIFIED；必需维度缺失即 FAIL。

实测：
- Alpha：`ALLOW_WITH_DISCLOSURE`，0 个阻断失败；披露 registry UNKNOWN、数据为 SYNTHETIC。
- Beta：`DENY`，阻断项 CURRENT、SECURITY、PERMISSION、EVIDENCE、DEPENDENCY、REMEDIATION、INCIDENT、COVERAGE。

这不是“Alpha 98 分、Beta 60 分”的排名，而是“Alpha 允许但带披露；Beta 不允许”的可解释判定。

### 6.3 OTel GenAI 准入桥：能接，但不轻信

`otel_spans.example.jsonl` 5 个 span：invoke_agent 根、2 个 execute_tool（1 ALLOW、1 DENY）、1 个带 evaluator + 哈希证据的评测、1 个 vendor 自报无证据评测。

结果：1 个候选、2 个拒绝、2 个仅证据引用；6/6 检查通过。工具 span 永远不成为信任事件；候选 `chain_ready=false`、`can_change_current_status=false`；evaluator 独立性标 `UNVERIFIED`，不从 span 字段自称独立。

### 6.4 RFC3161 TSA：已提交、已验签

`external_anchor.py` 生成 `anchor_target.txt`（最新 checkpoint 的 root/height/checkpoint hash，SHA-256 前缀 `f74a034343765a26`）。已按批准提交到 FreeTSA，获得 token：serial `177833467`、genTime `20261125231500Z`。`verify_tsa.py` 验证消息摘要、CMS 签名和 `freetsa_cacert.pem` 直接签发链均通过。

状态 `SUBMITTED_TSA_VERIFIED`，`external_anchor=true`。OTS 四家公共日历均返回 404，没有 OTS receipt，不宣称 OTS/Bitcoin。TSA 证明“该摘要在该时间已存在”，不等于认证。

### 6.5 最佳实践采纳表：承认只对齐 7 项

`best_practice_adoption.json` 把 18 项行业最佳实践映射到 UIBC：ADOPTED 7、PARTIAL 5、NOT_ADOPTED 6。外部时间戳把 immutable audit trail 从业内弱 analogue 推到 ADOPTED；明确不做在线采样、runtime guardrail、红队语料库、turnkey judge 库、adaptive rubric、低延迟本地评分。这张表用来防止“全面超越”被读成全面覆盖。

### 6.6 CI 门禁：能阻断，而不是只写报告

`uibc_gate.py` 只读 `risk_policy_result.json`，按历史返回 0（允许/带披露）、1（DENY）、2（UNKNOWN），不重新打分。自测 6/6；`ci_gate_example.yml` 给出未安装的 Actions 模板。它把 Braintrust/Langfuse/Promptfoo 的“CI 阻断”从文字对标变成可执行行为。

### 6.7 失败回归包与 PDF：把失败变成可复跑用例

`regression_pack.py` 从失败登记和回归比较生成 12 个用例：3 条失败、7 条维度守卫、2 条修复校验。每个用例 `can_change_current_status=false`，不从失败直接改当前状态；自测 6/6。`history.pdf` 由整页可视化导出，用于离线评审。它们补的是“失败不删除之后还能怎么用”，不是再造一个 eval 平台。

## 7. 什么才算“全面超越”

不是把 30 家都写成“不如我们”，而是同时做到三件事：

1. **可接入**：他们的 trace/eval 结果能进来，不需要客户放弃现有平台。
2. **可区分**：进来之后，平台观测、自我报告、独立评测三类证据不被混为一谈。
3. **可证伪**：任何“当前通过”都能回到具体事件、哈希证据、有效期和独立 evaluator；任何“已修复”都能回到独立复评测；任何删除都会被链或锚发现。

在这三点上，v1.4 比公开文档里任何一家都完整。  
在评测执行、生产规模、企业治理、OTS/Rekor 透明日志这四点上，v1.4 明确落后；RFC3161 TSA 已补上外部时间戳，但不等同于透明日志或认证。

## 8. 下一步（需批准才做）

- 接真实 Rekor / OpenTimestamps / RFC 3161 TSA，把本地回执升级为第三方可验证锚。
- 接 LangSmith/Braintrust/Arize 的导出格式，做“候选事件导入器”，每类给 3 个真实样例。
- 把 0 字节 registry 换成真实签名注册表，验证 `key_id → subject → version` 的解析。
- 做外部 AI 全量实跑：让外部模型只读包，按 R1–R15 逐条找反例，回执入包。
- 以上任一项未经用户明确批准，不实施、不发布、不建仓库、不改仓库。

## 9. 来源

- LangSmith Evaluation: https://docs.langchain.com/langsmith/evaluation
- LangSmith compare experiments: https://docs.smith.langchain.com/evaluation/how_to_guides/compare_experiment_results
- Braintrust CI: https://www.braintrust.dev/articles/llm-eval-pipeline-github-actions
- Braintrust production failures: https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests
- Arize platform comparison: https://arize.com/resources/llm-and-agent-evaluation-platforms/
- Arize Phoenix: https://www.arize.com/docs/phoenix
- Arize drift: https://arize.com/docs/ax/machine-learning/machine-learning/how-to-ml/feature-store-monitoring
- Langfuse experiments: https://langfuse.com/docs/evaluation/experiments/experiments-via-sdk
- Langfuse golden dataset: https://langfuse.com/resources/engineering/golden-dataset-evaluation
- W&B Weave evaluations: https://site.wandb.ai/evaluations
- W&B leaderboard: https://docs.wandb.ai/weave/cookbooks/leaderboard_quickstart
- MLflow eval/monitor: https://www.mlflow.org/docs/latest/genai/eval-monitor/
- MLflow production tracing: https://mlflow.github.io/mlflow-website/docs/latest/genai/tracing/prod-tracing/
- Galileo agent testing and reliability: https://galileo.ai/learn/test-ai-agents
- Galileo evaluation metrics: https://docs.galileo.ai/release-notes
- Promptfoo CI/CD: https://pypi.org/project/promptfoo/
- Promptfoo model drift: https://pypi.org/project/promptfoo/
- Promptfoo agent skills: https://pypi.org/project/promptfoo/
- Inspect AI tutorial: https://inspect.aisi.org.uk/tutorial.html
- Inspect AI scoring: https://inspect.aisi.org.uk/scoring-workflow.html
- IBM Enforcement Tracking: https://www.ibm.com/cn-zh/new/announcements/from-governance-policies-to-governance-proof-with-enforcement-tracking-for-watsonx-orchestrate
- IBM watsonx.governance updates: https://www.ibm.com/new/announcements/new-in-ibm-watsonx-governance-govern-ai-agents-as-you-build-expand-accountability-and-streamline-compliance
- Credo AI product: https://www.credo.ai/product
- Credo AI artifacts: https://www.credo.ai/solutions/artifacts
- Microsoft Foundry agent dashboard: https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard
- Microsoft Foundry observability: https://learn.microsoft.com/bg-bg/azure/foundry/concepts/observability
- Microsoft Entra Agent ID: https://learn.microsoft.com/en-ca/entra/agent-id/what-is-agent-id-platform
- NIST AI 600-1: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
- NIST AI 100-1: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
- OpenTelemetry GenAI instrumentation: https://opentelemetry.io/blog/2026/agent-harness-genai-instrumentation/
- OWASP AST09: https://owasp.org/www-project-agentic-skills-top-10/ast09
- OWASP agentic risks evidence pack: https://predictionguard.com/blog/owasp-agentic-ai-risks-security-architects-should-review

- Vellum docs: https://docs.vellum.ai/
- WhyLabs LangKit: https://pypi.org/project/langkit/
- WhyLabs LLM use cases: https://pypi.org/project/whylogs/
- Confident AI docs: https://pypi.org/project/deepeval/
- DeepEval repo: https://pypi.org/project/deepeval/
- Pydantic Logfire docs: https://logfire.pydantic.dev/docs/why-logfire/
- Traceloop OpenLLMetry: https://www.traceloop.com/docs/openllmetry
- Giskard docs: https://docs.giskard.ai/
- Giskard repo: https://docs.giskard.ai/
- Evidently docs: https://docs.evidentlyai.com/
- Evidently repo: https://docs.evidentlyai.com/
- New Relic AI Monitoring docs: https://docs.newrelic.com/docs/ai-monitoring/intro-to-ai-monitoring/
