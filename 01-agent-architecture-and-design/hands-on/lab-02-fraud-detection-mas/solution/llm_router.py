"""
Lab 02 — Dynamic Model Router (NVIDIA AI-Q Pattern)
Covers Objective 1.8 (Adaptability & Scalability via Dynamic Model Routing).

Routes lightweight steps (extraction/formatting) to a fast 8B NIM and
complex reasoning steps (risk synthesis / compliance explanation) to Nemotron-70B NIM.
"""

from __future__ import annotations

import os


class DynamicNIMRouter:
    def __init__(self, demo: bool = False) -> None:
        self.demo = demo
        self.fast_model = os.getenv("NVIDIA_FAST_MODEL", "meta/llama-3.1-8b-instruct")
        self.deep_model = os.getenv("NVIDIA_LLM_MODEL", "nvidia/llama-3.1-nemotron-70b-instruct")
        self.client = None

        if not demo:
            from dotenv import load_dotenv
            from openai import OpenAI

            load_dotenv()
            api_key = os.getenv("NVIDIA_API_KEY")
            if not api_key or api_key == "nvapi-your-key-here":
                raise RuntimeError(
                    "Set NVIDIA_API_KEY in .env (from build.nvidia.com) or run with `--demo`."
                )
            self.client = OpenAI(
                base_url=os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"),
                api_key=api_key,
            )

    def complete(self, tier: str, system_prompt: str, user_prompt: str, demo_fallback: str) -> tuple[str, str]:
        """tier: 'fast' | 'deep' -> returns (model_used, response_text)."""
        model = self.fast_model if tier == "fast" else self.deep_model
        if self.demo:
            return f"{model} [demo]", demo_fallback

        resp = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.1,
            max_tokens=350,
        )
        return model, (resp.choices[0].message.content or "").strip()
