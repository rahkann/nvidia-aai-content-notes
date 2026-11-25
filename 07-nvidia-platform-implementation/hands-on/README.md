# Domain 07 — Hands-On Assessment Lab & NVIDIA Platform Configs

| Resource | Objectives | What You Build / Inspect |
| :--- | :---: | :--- |
| [configs/nemo-guardrails/](./configs/nemo-guardrails/config.yml) | `7.1`, `7.2` | Authentic **NVIDIA NeMo Guardrails** `config.yml` + Colang `rails.co` wired to `nvidia_ai_endpoints` NIMs. |
| [configs/triton/config.pbtxt](./configs/triton/config.pbtxt) | `7.4`, `7.5` | Authentic **Triton Inference Server** `config.pbtxt` with `dynamic_batching` and GPU `instance_group`. |
| [configs/nat/workflow.yml](./configs/nat/workflow.yml) | `7.2`, `7.3` | Declarative **NVIDIA NeMo Agent Toolkit (NAT)** `workflow.yml` with NIM LLM, MCP tools, profiler, and `nat eval`. |
| [lab-01-nemo-guardrails-engine](./lab-01-nemo-guardrails-engine/CHALLENGE.md) | `7.1` | **Guided Assessment Kata:** Implement all **5 NeMo Guardrails rail types** (Input, Dialog, Retrieval, Execution, Output) with indirect prompt-injection defense and tool execution gating. |

---

## Quick Verification Commands

```bash
# Grade your starter/ implementation:
python3 -m unittest discover -s 07-nvidia-platform-implementation/hands-on/lab-01-nemo-guardrails-engine/tests -v

# Verify reference solution passes 100%:
LAB_TARGET=solution python3 -m unittest discover -s 07-nvidia-platform-implementation/hands-on/lab-01-nemo-guardrails-engine/tests -v
```
