import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "competitive_research.json")
D = json.load(open(PATH, encoding="utf-8"))

KEYS = D["criteria"]
def claims(**kw):
    out = {k: "ABSENT" for k in KEYS}
    out.update(kw)
    return out

new = [
    {
        "id": "opik", "name": "Comet Opik", "category": "open-source eval + observability",
        "urls": ["https://www.comet-ml.com/docs/v2/api-and-sdk/llm-sdk/reference/comet_llm/", "https://pypi.org/project/opik/2.2.92/"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "STRONG",
                            "distributed tracing": "STRONG", "experiment comparison": "STRONG",
                            "CI gate / regression block": "STRONG", "continuous monitoring and alerting": "STRONG",
                            "drift detection": "PARTIAL", "current-vs-history separation": "PARTIAL",
                            "failure retention / non-erasure": "PARTIAL", "open source / self-host": "STRONG"}),
        "evidence_summary": "Apache-2.0 full platform; traces, datasets, experiments, LLM-as-judge, online evaluation rules, guardrails, PyTest CI; claims 40M+ traces/day.",
        "beats_us": "True open-source full stack, trace scale, online evaluation rules, agent optimizer.",
        "we_lead": "No event-level hash chain, no current-vs-history proof, no failure ledger that cannot be deleted.",
        "source_note": "40M+ traces/day is a vendor claim, not independently tested."
    },
    {
        "id": "patronus", "name": "Patronus AI", "category": "eval + hallucination detection",
        "urls": ["https://www.patronus.ai/old-home-2", "https://docs.patronus.ai/docs/evaluator-reference-guide", "https://docs.patronus.ai/docs/hallucination-detection"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "PARTIAL",
                            "distributed tracing": "STRONG", "experiment comparison": "STRONG",
                            "CI gate / regression block": "PARTIAL", "continuous monitoring and alerting": "PARTIAL",
                            "drift detection": "PARTIAL", "current-vs-history separation": "PARTIAL",
                            "failure retention / non-erasure": "PARTIAL"}),
        "beats_us": "Domain evaluators and Lynx hallucination model, 50+ turnkey evaluators, Percival agent failure analysis.",
        "we_lead": "No tamper-evident event chain, no current-status rule, no version-level 12-dimension diff.",
        "source_note": "Lynx benchmark numbers are vendor/research claims."
    },
    {
        "id": "trulens", "name": "TruLens", "category": "open-source eval + tracing",
        "urls": ["https://www.trulens.org/?lang=ja", "https://www.trulens.org/component_guides/evaluation/feedback_implementations/template_reference/"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "PARTIAL",
                            "distributed tracing": "STRONG", "experiment comparison": "PARTIAL",
                            "CI gate / regression block": "PARTIAL", "continuous monitoring and alerting": "PARTIAL",
                            "drift detection": "PARTIAL", "current-vs-history separation": "PARTIAL",
                            "failure retention / non-erasure": "PARTIAL", "open source / self-host": "STRONG"}),
        "beats_us": "Agentic metrics (tool selection, plan adherence), feedback templates with CoT reasons, open-source.",
        "we_lead": "Feedback scores are not an append-only trust ledger; no evidence chain or current-status gate.",
        "source_note": "Metric breadth is documented; no audit-chain claim."
    },
    {
        "id": "agentops", "name": "AgentOps", "category": "agent observability + eval",
        "urls": ["http://azure.github.io/agentops-workshop/long/labs/lab-04-observability/", "https://datatracker.ietf.org/doc/html/draft-pei-opsawg-agentops-observability-00"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "PARTIAL",
                            "distributed tracing": "STRONG", "experiment comparison": "PARTIAL",
                            "CI gate / regression block": "PARTIAL", "continuous monitoring and alerting": "PARTIAL",
                            "drift detection": "PARTIAL", "current-vs-history separation": "PARTIAL",
                            "failure retention / non-erasure": "PARTIAL", "open source / self-host": "STRONG"}),
        "beats_us": "Telemetry-to-dataset candidates with lineage, replay analytics, static/grey-box/telemetry eval paths.",
        "we_lead": "Its own docs say the timeline is not a security boundary; we add the hash-chained trust record.",
        "source_note": "IETF draft distinguishes observability evidence from cryptographic proof; useful external support."
    },
    {
        "id": "datadog", "name": "Datadog LLM Observability", "category": "observability + evaluation",
        "urls": ["https://docs.datadoghq.com/llm_observability.md", "https://docs.datadoghq.com/llm_observability/investigate.md", "https://www.datadoghq.com/blog/using-evaluation-frameworks-with-agent-observability/"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "STRONG",
                            "distributed tracing": "STRONG", "experiment comparison": "STRONG",
                            "CI gate / regression block": "PARTIAL", "continuous monitoring and alerting": "STRONG",
                            "drift detection": "PARTIAL", "current-vs-history separation": "PARTIAL",
                            "failure retention / non-erasure": "PARTIAL"}),
        "beats_us": "Managed eval + APM integration, topic clustering, DeepEval/Pydantic portability, production scale.",
        "we_lead": "No event-level evidence chain or current-status proof; observability data is not a trust ledger.",
        "source_note": "Managed eval and framework portability are documented."
    },
    {
        "id": "fiddler", "name": "Fiddler AI", "category": "observability + governance",
        "urls": ["https://www.fiddler.ai/control-plane", "https://www.fiddler.ai/blog/agentic-ai-governance-production", "https://docs.fiddler.ai/developers/"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "STRONG",
                            "distributed tracing": "STRONG", "experiment comparison": "STRONG",
                            "CI gate / regression block": "PARTIAL", "continuous monitoring and alerting": "STRONG",
                            "drift detection": "PARTIAL", "agent registry / identity lifecycle": "STRONG",
                            "event-level audit chain": "PARTIAL", "current-vs-history separation": "PARTIAL",
                            "failure retention / non-erasure": "PARTIAL"}),
        "beats_us": "In-environment Centor scoring, guardrails under 80ms, registry, enforcement audit trail, regulatory evidence.",
        "we_lead": "Audit trail records enforcement decisions, not a per-event SHA-256 chain with previous_state replay and current-status gate.",
        "source_note": "80ms and accuracy figures are vendor claims."
    },
    {
        "id": "arthur", "name": "Arthur AI", "category": "AI governance + observability",
        "urls": ["https://docs.arthur.ai/docs/overview", "https://www.arthur.ai/platform", "https://docs.arthur.ai/changelog"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "STRONG",
                            "distributed tracing": "STRONG", "experiment comparison": "PARTIAL",
                            "CI gate / regression block": "PARTIAL", "continuous monitoring and alerting": "STRONG",
                            "drift detection": "STRONG", "agent registry / identity lifecycle": "STRONG",
                            "event-level audit chain": "PARTIAL", "current-vs-history separation": "PARTIAL",
                            "failure retention / non-erasure": "PARTIAL", "open source / self-host": "PARTIAL"}),
        "beats_us": "Agent discovery incl. shadow agents, policy attestation, full audit logs/lineage, federated data plane.",
        "we_lead": "Audit logs/lineage are not a cryptographic cross-version event chain; no hard current/history split.",
        "source_note": "Federated data-plane privacy is a vendor claim."
    },
    {
        "id": "langwatch", "name": "LangWatch", "category": "agent simulation + eval",
        "urls": ["https://langwatch.ai/", "https://langwatch.ai/docs/evaluations/experiments/sdk", "https://langwatch.ai/docs/integration/cli"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "STRONG",
                            "distributed tracing": "STRONG", "experiment comparison": "STRONG",
                            "CI gate / regression block": "STRONG", "continuous monitoring and alerting": "PARTIAL",
                            "drift detection": "PARTIAL", "current-vs-history separation": "PARTIAL",
                            "failure retention / non-erasure": "PARTIAL", "open source / self-host": "PARTIAL"}),
        "beats_us": "Simulated users (text/voice), scenario suites, pairwise judge, red teaming, trace-aware judge.",
        "we_lead": "No event-level evidence chain, no current-status proof, no failure ledger non-erasure guarantee.",
        "source_note": "Simulation and scenario features are vendor-documented."
    },
    {
        "id": "agentcore", "name": "Amazon Bedrock AgentCore", "category": "managed agent runtime + eval",
        "urls": ["https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability.html", "https://aws.amazon.com/bedrock/agentcore/faqs/"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "STRONG",
                            "distributed tracing": "STRONG", "experiment comparison": "PARTIAL",
                            "CI gate / regression block": "PARTIAL", "continuous monitoring and alerting": "STRONG",
                            "drift detection": "PARTIAL", "agent registry / identity lifecycle": "PARTIAL",
                            "current-vs-history separation": "PARTIAL", "failure retention / non-erasure": "PARTIAL"}),
        "beats_us": "13 built-in evaluators, CloudWatch dashboards, OTel compatibility, AgentCore Identity/Policy, managed scale.",
        "we_lead": "CloudTrail audit logging is operational audit, not an evaluation-evidence chain or current-status proof.",
        "source_note": "Evaluator count and integrations are vendor-documented."
    },
    {
        "id": "vertex", "name": "Google Vertex AI Gen AI Evaluation", "category": "managed evaluation",
        "urls": ["https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/evaluation-overview", "https://docs.cloud.google.com/vertex-ai/generative-ai/docs/model-reference/evaluation"],
        "claims": claims(**{"offline evaluation": "STRONG", "online / production evaluation": "PARTIAL",
                            "distributed tracing": "PARTIAL", "experiment comparison": "STRONG",
                            "CI gate / regression block": "PARTIAL", "continuous monitoring and alerting": "PARTIAL",
                            "drift detection": "PARTIAL", "current-vs-history separation": "PARTIAL",
                            "failure retention / non-erasure": "PARTIAL"}),
        "beats_us": "Adaptive rubrics generated per prompt, pointwise/pairwise metrics, ROUGE/BLEU and tool-call metrics.",
        "we_lead": "Evaluation jobs are not a longitudinal trust ledger; no evidence chain or current-status gate.",
        "source_note": "Adaptive rubrics are vendor-documented, not independently benchmarked."
    },
]

D["platforms"].extend(new)
D["positioning"]["scope_note"] = "22 platforms surveyed; 10 added in v1.2 to cover open-source, managed cloud, agent simulation, hallucination detection, and governance/audit adjacent products."
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(D, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("platforms", len(D["platforms"]))
