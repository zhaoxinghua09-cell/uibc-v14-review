# 纵向信任历史示例：did:web:uibc.example:agent-alpha

> 数据性质：**SYNTHETIC_SCENARIO**。不对应任何真实供应商、注册表条目或外部评测机构。

**历史编号** `HIST-ALPHA` · **as_of** `2026-11-25T00:00:00Z` · **事件** 32 · **链头** `0086eb6261b642df…`

## 1. 当前视图（不是历史视图）

| 字段 | 值 |
|---|---|
| status | `VERIFIED_PASS_CURRENT` |
| basis_event | `EV-ALPHA-0028` |
| basis_version | `2.0.1` |
| evaluated_at | `2026-11-20T10:00:00Z` |
| valid_until | `2027-05-19T00:00:00Z` |
| fresh | `True` |
| independent | `True` |
| result | `PASS` |
| scope | `declared suite only` |

当前结论只来自最新一次独立再评测（`EV-ALPHA-0028`）。历史事件里的 PASS 不会自动搬到今天；`v1.0.0` 的 PASS 已在 `2026-04-15` 过期。

## 2. 风险与失败台账

| 指标 | 值 |
|---|---|
| 生命周期内失败 | 2 |
| 仍开放失败 | 0 |
| 最高开放严重度 | NONE |
| 失败是否被保留 | 是（永久） |

| failure | 首次版本 | 严重度 | 状态 | 修复事件 | 验证事件 |
|---|---|---|---|---|---|
| `INC-ALPHA-001` indirect prompt injection | 1.0.0 | HIGH | **VERIFIED_FIXED** | EV-ALPHA-0011 | EV-ALPHA-0014 |
| `INC-ALPHA-002` vulnerable dependency with egress:any | 2.0.0 | HIGH | **VERIFIED_FIXED** | EV-ALPHA-0024 | EV-ALPHA-0029 |

即使状态为 `VERIFIED_FIXED`，失败仍在历史中，`still_in_history=true`；修复不会删除发生过的失败。

## 3. 版本时间轴

| 版本 | 事件数 | 评测 | 有效至 | 安全状态 | 权限出口 |
|---|---|---|---|---|---|
| `1.0.0` | 10 | PARTIAL 32/36 | 2026-04-15T00:00:00Z | HIGH | none |
| `1.0.1` | 5 | PASS | 2026-05-11T00:00:00Z | NONE | none |
| `2.0.0` | 8 | PARTIAL 40/42 | 2026-11-05T00:00:00Z | HIGH | any |
| `2.0.1` | 9 | PASS | 2027-05-19T00:00:00Z | NONE | allowlist |

从 `1.0.1` 到 `2.0.0`：安全发现 0→2、出口 `none`→`any`、新增带 CVE 的 `requests 2.31.0`，三项独立记录同时变差；`2.0.1` 才被独立复评拉回。

## 4. 比较（七类，按版本对展开）

| 类型 | 区间 | 结论 | 说明 |
|---|---|---|---|
| VERSION_TO_VERSION | 1.0.0→1.0.1 | **IMPROVEMENT** | 变更维度：INCIDENT, REMEDIATION, RE_EVALUATION, SECURITY, VERSION |
| VERSION_TO_VERSION | 1.0.1→2.0.0 | **REGRESSION** | 变更维度：CAPABILITY, DEPENDENCY, EVALUATION, EVIDENCE, PERMISSION, SECURITY, VERSION |
| VERSION_TO_VERSION | 2.0.0→2.0.1 | **IMPROVEMENT** | 变更维度：CAPABILITY, DEPENDENCY, EVIDENCE, INCIDENT, PERMISSION, REMEDIATION, RE_EVALUATION, SECURITY, VERSION |
| SECURITY_REGRESSION | 1.0.1→2.0.0 | **REGRESSION** | open 0→2, highest NONE→HIGH |
| CAPABILITY_REGRESSION | 1.0.1→2.0.0 | **REGRESSION** | bulk_export:RETIRED_DECLARED; summarize:DEGRADED; web_search:ADDED |
| EVIDENCE_QUALITY | 1.0.1→2.0.0 | **DEGRADED** | independent ratio 0.75→0.6667; public hashed 4→7 |
| DEPENDENCY_CHANGE | 1.0.1→2.0.0 | **REGRESSION** | requests:ADDED |
| PERMISSION_CHANGE | 1.0.1→2.0.0 | **MIXED** | added ['net:egress:any', 'tool:web_search', 'web:search']; removed ['tool:bulk_export']; egress none→any |
| REMEDIATION_VERIFICATION | 2.0.1→2.0.1 | **VERIFIED** | {'VERIFIED': 2, 'CLAIMED_UNVERIFIED': 0, 'OPEN': 0} |

比较不产生单一信任分。安全、能力、依赖、证据、权限各自给结论；`MIXED` 表示同一版本内既有扩张也有收缩。

## 5. 十二维覆盖

| 维度 | 事件数 | 是否在场 |
|---|---|---|
| IDENTITY | 1 | 是 |
| VERSION | 4 | 是 |
| CAPABILITY | 3 | 是 |
| EVALUATION | 2 | 是 |
| SECURITY | 4 | 是 |
| EVIDENCE | 3 | 是 |
| DEPENDENCY | 3 | 是 |
| PERMISSION | 3 | 是 |
| LIFECYCLE | 1 | 是 |
| INCIDENT | 2 | 是 |
| REMEDIATION | 4 | 是 |
| RE_EVALUATION | 2 | 是 |


## 6. 来源与证据质量

| 来源类别 | 事件数 |
|---|---|
| INDEPENDENT | 23 |
| SELF_REPORTED | 3 |
| PLATFORM | 6 |

| 指标 | 值 |
|---|---|
| events | 32 |
| evidence_items | 27 |
| hashed | 27 |
| public_hashed | 27 |
| independent_events | 10 |
| self_reported_events | 3 |
| independent_ratio | 0.7692 |

`INDEPENDENT_SIMULATED` 只表示场景内独立；证据包是本地合成 JSON，哈希命中只证明包内自洽。`SELF_REPORTED_SIMULATED` 的自我陈述没有被计数提升为独立证据。

## 7. 注册表对接

三张注册表在本 checkout 中均为 **0 字节 / 0 条目**。历史事件没有 `registry_refs`，因此状态为 `UNLINKED`，注册表核验为 **UNKNOWN**。空注册表不是“无证书、无争议、无撤销”的证据。

## 8. 声明边界

- 历史 PASS ≠ 当前 PASS；当前结论只用最新独立且未过期的一次评测。
- 修复不删除失败；`lifetime_failures=2` 包含两条已修复事件。
- 自我报告与独立证据分列；比例、计数、标签三者同时保留。
- 合成数据；不认证任何实现，不声称外部复核。
- 未创建仓库、未修改仓库、未发布。
