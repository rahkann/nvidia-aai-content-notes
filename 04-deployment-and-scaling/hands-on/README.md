# Domain 04 — Hands-On Assessment Lab & Production Manifests

| Resource | Objectives | What You Build / Inspect |
| :--- | :---: | :--- |
| [manifests/k8s-nim-triton-hpa.yaml](./manifests/k8s-nim-triton-hpa.yaml) | `4.1`, `4.2`, `4.4`, `4.5` | Complete production Kubernetes manifest bundle: **NVIDIA NIM / Triton Deployment** (pinned image, `startupProbe`/`readinessProbe`, pre-built TRT-LLM engine PVC, multi-AZ `topologySpreadConstraints`), **`PodDisruptionBudget`**, **Prometheus `ServiceMonitor`**, and **Custom-Metrics `HPA`** (scaling on `nv_inference_queue_duration_us`). |
| [lab-01-k8s-gpu-autoscaler](./lab-01-k8s-gpu-autoscaler/CHALLENGE.md) | `4.2`–`4.5` | **Guided Assessment Kata:** Implement a Production K8s NIM Manifest Auditor, Kubernetes Custom-Metrics HPA Replica Calculator, and GPU Fleet Cost/FP8/Routing Capacity Planner. |

---

## Quick Verification Commands

```bash
# Grade your starter/ implementation:
python3 -m unittest discover -s 04-deployment-and-scaling/hands-on/lab-01-k8s-gpu-autoscaler/tests -v

# Verify reference solution passes 100%:
LAB_TARGET=solution python3 -m unittest discover -s 04-deployment-and-scaling/hands-on/lab-01-k8s-gpu-autoscaler/tests -v
```
