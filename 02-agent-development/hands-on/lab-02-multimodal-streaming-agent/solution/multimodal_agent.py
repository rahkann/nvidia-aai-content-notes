"""
Lab 02 (SOLUTION): Multimodal Streaming Agent & Trajectory Evaluator
====================================================================
Covers NCP-AAI Objectives 2.1, 2.2, 2.5, 2.6.
"""

from __future__ import annotations

import argparse
import os
import time
import uuid
from dataclasses import dataclass
from typing import Any, Iterator


@dataclass
class MultimodalAsset:
    asset_id: str
    kind: str  # "text" | "chart" | "image" | "audio"
    payload: str


@dataclass
class IndexedChunk:
    asset_id: str
    modality: str
    normalized_text: str


@dataclass
class StreamEvent:
    event_type: str  # "status" | "token" | "interrupt" | "done"
    data: dict[str, Any]


@dataclass
class FeedbackRecord:
    trace_id: str
    rating: int
    reason: str


def deplot_chart_to_table(payload: str) -> str:
    return f"[DePlot Chart Table] {payload}"


def vlm_describe_image(payload: str) -> str:
    return f"[NeVA VLM Description] {payload}"


def riva_asr_transcribe(payload: str) -> str:
    return f"[Riva ASR Transcript] {payload}"


class MultimodalDescriberPipeline:
    """Converts heterogeneous enterprise assets into unified text chunks (Obj 2.2)."""

    def ingest(self, assets: list[MultimodalAsset]) -> list[IndexedChunk]:
        chunks: list[IndexedChunk] = []
        for asset in assets:
            if asset.kind == "text":
                text = asset.payload
            elif asset.kind == "chart":
                text = deplot_chart_to_table(asset.payload)
            elif asset.kind == "image":
                text = vlm_describe_image(asset.payload)
            elif asset.kind == "audio":
                text = riva_asr_transcribe(asset.payload)
            else:
                raise ValueError(f"Unsupported modality: {asset.kind}")
            chunks.append(IndexedChunk(asset_id=asset.asset_id, modality=asset.kind, normalized_text=text))
        return chunks


class StreamingConversationAgent:
    """Dynamic slot-filling + typed SSE streaming + trace-bound feedback (Obj 2.1, 2.5)."""

    def __init__(self, chunks: list[IndexedChunk], demo: bool = True) -> None:
        self.chunks = chunks
        self.demo = demo
        self.feedback_log: list[FeedbackRecord] = []
        self.client = None
        if not demo:
            from dotenv import load_dotenv
            from openai import OpenAI

            load_dotenv()
            api_key = os.getenv("NVIDIA_API_KEY")
            if not api_key or api_key == "nvapi-your-key-here":
                raise RuntimeError("Set NVIDIA_API_KEY in .env or run with `--demo`.")
            self.model = os.getenv("NVIDIA_LLM_MODEL", "nvidia/llama-3.1-nemotron-70b-instruct")
            self.client = OpenAI(
                base_url=os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"),
                api_key=api_key,
            )

    def stream_turn(
        self,
        user_query: str,
        slots: dict[str, Any],
        required_slots: list[str],
    ) -> Iterator[StreamEvent]:
        missing = [s for s in required_slots if not slots.get(s)]
        if missing:
            yield StreamEvent(
                "interrupt",
                {
                    "missing_slots": missing,
                    "prompt": f"Before I proceed, please provide: {', '.join(missing)}.",
                },
            )
            return

        trace_id = f"tr_{uuid.uuid4().hex[:8]}"
        t0 = time.perf_counter()
        yield StreamEvent("status", {"message": "Retrieving multimodal context..."})

        modalities_used = sorted({c.modality for c in self.chunks})
        context_block = "\n".join(c.normalized_text for c in self.chunks)
        ttft_ms: float | None = None

        if self.demo:
            answer = (
                f"Report for {slots.get('quarter', 'requested period')}: "
                f"Combined {len(self.chunks)} multimodal sources ({', '.join(modalities_used)}). "
                f"Key evidence: {self.chunks[0].normalized_text if self.chunks else 'none'}."
            )
            for word in answer.split():
                if ttft_ms is None:
                    ttft_ms = round((time.perf_counter() - t0) * 1000, 2)
                yield StreamEvent("token", {"text": word + " "})
        else:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Answer concisely grounded strictly in the provided multimodal context."},
                    {"role": "user", "content": f"Slots: {slots}\nContext:\n{context_block}\nQuestion: {user_query}"},
                ],
                temperature=0.1,
                max_tokens=300,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta.content if chunk.choices else None
                if delta:
                    if ttft_ms is None:
                        ttft_ms = round((time.perf_counter() - t0) * 1000, 2)
                    yield StreamEvent("token", {"text": delta})

        yield StreamEvent(
            "done",
            {
                "trace_id": trace_id,
                "ttft_ms": ttft_ms or 0.0,
                "modalities_used": modalities_used,
            },
        )

    def record_feedback(self, trace_id: str, rating: int, reason: str = "") -> FeedbackRecord:
        rec = FeedbackRecord(trace_id=trace_id, rating=rating, reason=reason)
        self.feedback_log.append(rec)
        return rec


def evaluate_trajectory(
    expected_tools: list[str],
    actual_tools: list[str],
    optimal_steps: int,
) -> dict[str, float]:
    exp_set = set(expected_tools)
    act_set = set(actual_tools)
    hits = len(exp_set & act_set)
    tool_precision = hits / len(act_set) if act_set else (1.0 if not exp_set else 0.0)
    tool_recall = hits / len(exp_set) if exp_set else 1.0
    step_efficiency = min(1.0, optimal_steps / max(len(actual_tools), 1))
    return {
        "tool_precision": round(tool_precision, 3),
        "tool_recall": round(tool_recall, 3),
        "step_efficiency": round(step_efficiency, 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 02: Multimodal Streaming Agent")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    pipeline = MultimodalDescriberPipeline()
    chunks = pipeline.ingest(
        [
            MultimodalAsset("A1", "chart", "Q3 GPU Revenue: $30.8B (+17% QoQ)"),
            MultimodalAsset("A2", "image", "Blackwell NVL72 rack topology diagram"),
            MultimodalAsset("A3", "audio", "CFO call excerpt: data center demand exceeds supply"),
        ]
    )
    agent = StreamingConversationAgent(chunks=chunks, demo=args.demo)
    for ev in agent.stream_turn("Summarize Q3 GPU performance", {"quarter": "Q3"}, ["quarter"]):
        if ev.event_type == "token":
            print(ev.data["text"], end="", flush=True)
        else:
            print(f"\n[{ev.event_type.upper()}] {ev.data}")


if __name__ == "__main__":
    main()
