# UIBC v1.4 外部复核请求

复核编号：**UIBC-EXT-20261126-01**  
状态：**外审包已就绪，尚未交给外部评审人**  
版本：v1.4，2026-11-26

## 1. 复核对象

只复核 `UIBC纵向信任历史_20261125` 这个交付包，不评价 UIBC 生产实现，不要求仓库写权限。

核心主张：

1. 40 个事件、2 个历史、12 维，逐事件 SHA-256 链，失败不删除。
2. 当前状态只从最新独立、有效评估派生；历史 PASS 不自动当前有效。
3. 5 个 Merkle checkpoint；本地锚能抓 N06，明确承认 N07 抓不到同时改回执。
4. 22 家竞品只做公开文档能力对照，不做分数加总。
5. 18 项最佳实践中 7 ADOPTED / 5 PARTIAL / 6 NOT_ADOPTED。
6. RFC3161 TSA 回执已生成并本地验签；OTS 日历无回执，不宣称 OTS。

## 2. 必读文件

- `00_UIBC纵向信任历史_v1.md`
- `README.md`
- `v1.4_交付说明.md`
- `交付验收单_v1.4.md`
- `history.html` 或 `history.pdf`
- `competitive_research.md`
- `best_practice_adoption.json`
- `external_anchor_submission.json`
- `anchor_target.txt.tsr`、`freetsa_cacert.pem`
- `external_review/packet.md`（R1–R21 逐条检查）
- `final_audit_v14_clean.log`

## 3. 复跑

在包根目录运行：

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
```

预期：11/11、10/10、15/15、9/9、gate 6/6、regression 6/6、OTel 6/6、TSA 验签通过。

## 4. 必须回答

逐条给 **PASS / FAIL / 不适用**，附文件与行号或命令输出。不要给总体印象分。

重点红队问题：

1. 有没有把“本地一致性”写成“第三方可验证”？
2. 有没有把“厂商文档声称”写成“独立实测”？
3. 有没有把“TSA 回执”写成“已认证/已外部复核”？
4. 有没有把“回归用例生成”写成“回归测试通过”？
5. 有没有隐藏的过度宣称、循环论证、证据不可达？

## 5. 回执格式

请填写 `receipt_template.json`，并附：

- 评审人/模型名称与版本
- 评审日期与时区
- 实际运行的命令与关键 stdout
- 每条 FAIL 的文件、行号、可复现步骤
- 是否允许公开引用本次复核结论（是/否）

没有回执，不得写“已外部复核”。本请求本身不构成回执。
