# Challenge 02: Multimodal Streaming Agent & Trajectory Evaluator

**Objectives Tested:** `2.1` (Dynamic Prompt Chains), `2.2` (Multimodal Integration: Text, Chart/DePlot, Vision/NeVA, Audio/Riva), `2.5` (Dynamic Slot-Filling, Real-Time Typed SSE Streaming & Inline Feedback), `2.6` (Trajectory Evaluation)

---

## Your Mission

Complete the **3 core engineering TODOs** in `starter/multimodal_agent.py`:

1. **`MultimodalDescriberPipeline.ingest` (`Obj 2.2`)**:
   - Implement the NVIDIA **"Describer" pattern**: inspect each `MultimodalAsset(kind, content)` (`"text"`, `"chart"`, `"image"`, `"audio"`), dispatch it to the right modality handler (`deplot_chart_to_table`, `vlm_describe_image`, `riva_asr_transcribe`, or passthrough for text), and return normalized `IndexedChunk` objects with modality tags.
2. **`StreamingConversationAgent.stream_turn` (`Obj 2.1`, `2.5`)**:
   - Implement **slot-filling validation**: if `required_slots` are missing from `slots`, yield a `StreamEvent("interrupt", ...)` asking for the missing slot(s) instead of hallucinating!
   - Otherwise, yield typed streaming events in strict order:
     1. `StreamEvent("status", ...)` while retrieving multimodal context
     2. Incremental `StreamEvent("token", ...)` chunks (from live NVIDIA NIM `stream=True` or `--demo` word-stream)
     3. Final `StreamEvent("done", {"trace_id": ..., "ttft_ms": ..., "modalities_used": ...})`
3. **`evaluate_trajectory` (`Obj 2.6`)**:
   - Given `expected_tools`, `actual_tools`, and `optimal_steps`:
     - Compute `tool_precision`, `tool_recall`, and `step_efficiency = min(1.0, optimal_steps / max(len(actual_tools), 1))`.

---

## How to Test

```bash
# Grade your starter/ implementation:
LAB_TARGET=starter python3 -m unittest discover -s 02-agent-development/hands-on/lab-02-multimodal-streaming-agent/tests -v

# Compare against reference solution:
LAB_TARGET=solution python3 -m unittest discover -s 02-agent-development/hands-on/lab-02-multimodal-streaming-agent/tests -v

# Run live streaming demo (offline or live NVIDIA NIM):
python3 02-agent-development/hands-on/lab-02-multimodal-streaming-agent/solution/multimodal_agent.py --demo
```
