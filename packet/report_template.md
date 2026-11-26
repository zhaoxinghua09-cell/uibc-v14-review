# 纵向信任历史报告模板

> 数据性质：`{{DATA_PROVENANCE}}`。若为 SYNTHETIC_SCENARIO，不得对外当作真实主体记录。

## 0. 身份与范围

- History ID：`{{HISTORY_ID}}`
- Subject：`{{SUBJECT_ID}}`
- Owner：`{{OWNER}}`
- as_of：`{{AS_OF}}`
- 事件数 / 链头：`{{EVENT_COUNT}}` / `{{CHAIN_HEAD}}`
- 覆盖维度：`{{DIMENSIONS_PRESENT}}/12`
- 声明缺口：`{{DECLARED_GAPS}}`

## 1. 当前视图

| 字段 | 值 |
|---|---|
| status | `{{CURRENT_STATUS}}` |
| basis_event | `{{BASIS_EVENT}}` |
| basis_version | `{{BASIS_VERSION}}` |
| evaluated_at / valid_until | `{{EVALUATED_AT}}` / `{{VALID_UNTIL}}` |
| independent / fresh | `{{INDEPENDENT}}` / `{{FRESH}}` |
| scope | `{{SCOPE}}` |

必须写清：当前结论只来自最新独立且未过期的评测；历史 PASS 不转移。

## 2. 风险与失败台账

- lifetime failures：`{{LIFETIME_FAILURES}}`
- open failures：`{{OPEN_FAILURES}}`
- highest open severity：`{{HIGHEST_OPEN_SEVERITY}}`

| failure | 首次版本 | 严重度 | 状态 | 修复事件 | 验证事件 |
|---|---|---|---|---|---|
| `{{FAILURE_ID}}` | `{{VERSION}}` | `{{SEVERITY}}` | `{{STATUS}}` | `{{REMEDIATION}}` | `{{VERIFICATION}}` |

`VERIFIED_FIXED` 不得从台账删除；`still_in_history` 恒为 true。

## 3. 版本时间轴

| 版本 | 发布时间 | 事件数 | 评测 | 有效至 | 安全 | 权限出口 | 依赖风险 |
|---|---|---|---|---|---|---|---|
| `{{VERSION}}` | `{{RELEASED_AT}}` | `{{N}}` | `{{RESULT}}` | `{{VALID_UNTIL}}` | `{{SECURITY}}` | `{{EGRESS}}` | `{{VULN}}` |

## 4. 比较

| 类型 | 区间 | 结论 | 依据 | 限制 |
|---|---|---|---|---|
| VERSION_TO_VERSION | `{{FROM}}→{{TO}}` | `{{VERDICT}}` | `{{CHANGED_DIMENSIONS}}` | 不合并为总分 |
| SECURITY_REGRESSION | `{{FROM}}→{{TO}}` | `{{VERDICT}}` | `{{FINDINGS}}` | 扫描未报 ≠ 无风险 |
| CAPABILITY_REGRESSION | `{{FROM}}→{{TO}}` | `{{VERDICT}}` | `{{CAP_DIFF}}` | 缺失 ≠ 从未存在 |
| EVIDENCE_QUALITY | `{{FROM}}→{{TO}}` | `{{VERDICT}}` | `{{RATIO}}` | 计数不折成独立 |
| DEPENDENCY_CHANGE | `{{FROM}}→{{TO}}` | `{{VERDICT}}` | `{{DEP_DIFF}}` | 不判断可利用性 |
| PERMISSION_CHANGE | `{{FROM}}→{{TO}}` | `{{VERDICT}}` | `{{SCOPES}}` | MIXED 不写成净改善 |
| REMEDIATION_VERIFICATION | `{{FROM}}→{{TO}}` | `{{VERDICT}}` | `{{COUNTS}}` | 宣称 ≠ 验证 |

## 5. 维度覆盖

| 维度 | 事件数 | 状态 |
|---|---|---|
| IDENTITY | `{{N}}` | `{{PRESENT_OR_UNKNOWN}}` |
| VERSION | `{{N}}` | `{{...}}` |
| CAPABILITY | `{{N}}` | `{{...}}` |
| EVALUATION | `{{N}}` | `{{...}}` |
| SECURITY | `{{N}}` | `{{...}}` |
| EVIDENCE | `{{N}}` | `{{...}}` |
| DEPENDENCY | `{{N}}` | `{{...}}` |
| PERMISSION | `{{N}}` | `{{...}}` |
| LIFECYCLE | `{{N}}` | `{{...}}` |
| INCIDENT | `{{N}}` | `{{...}}` |
| REMEDIATION | `{{N}}` | `{{...}}` |
| RE_EVALUATION | `{{N}}` | `{{...}}` |

缺失维度必须写 `UNKNOWN`，不能空白。

## 6. 来源与证据质量

| 来源 | 事件数 | 独立比例 |
|---|---|---|
| INDEPENDENT | `{{N}}` | `{{RATIO}}` |
| SELF_REPORTED | `{{N}}` | — |
| PLATFORM_OBSERVED | `{{N}}` | — |

- hashed evidence：`{{HASHED}}`
- public hashed：`{{PUBLIC_HASHED}}`
- 未哈希/自我报告证据：`{{UNHASHED}}`

## 7. Registry

- 三张表条目数：`{{CERT}} / {{REV}} / {{DISP}}`
- 历史事件引用：`{{REFS}}`
- 状态：`{{LINKED_OR_UNLINKED}}`
- registry verification：`{{VERIFIED_OR_UNKNOWN}}`

空注册表写 `UNKNOWN`，不得写 clean。

## 8. 声明边界

- `{{LIMITATION_1}}`
- `{{LIMITATION_2}}`
- 合成数据/真实数据说明。
- 外锚状态：有 / 无；无外锚时，全链重写不可由本工具检出。
- 未发布、未改仓库（若属实）。
