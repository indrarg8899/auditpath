"""Reasoner agent — long-chain CoT via Xiaomi MiMo V2.5 Pro."""
import json
import logging
import os
from typing import Dict, Any, Optional
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


REASONING_PROMPT = """You are the smart-contract audit reasoner for AuditPath.
Given the static-analyzer finding below, perform LONG-CHAIN reasoning in this exact order:

1. RESTATE the finding (file, function, vulnerability class, code slice).
2. CHECK reachability — is the flagged path reachable from a public entry point given access controls?
3. ESTIMATE economic feasibility — attacker capital + gas vs reward.
4. SEARCH for compensating controls (reentrancy guard, pausable, timelock, rate limit).
5. CLASSIFY (true_positive / false_positive / informational) with severity 0-10.
6. PROPOSE a concrete code-level fix tied to the vulnerability class.
7. RETURN JSON keys: classification, severity, exploitable, fix_summary, reasoning_summary.

Be ruthless about returning a low-confidence verdict when evidence is thin.

Event:
{event}

Respond with ONLY the JSON object, no prose."""


class Reasoner:
    """Wraps Xiaomi MiMo V2.5 Pro for long-chain reasoning."""

    def __init__(self, bus, model: Optional[str] = None,
                 input_topic: str = "anomalies", output_topic: str = "verdicts"):
        self.bus = bus
        self.model = model or os.getenv("MIMO_MODEL", "mimo-v2.5-pro")
        self.input_topic = input_topic
        self.output_topic = output_topic
        self._client = AsyncOpenAI(
            api_key=os.getenv("MIMO_API_KEY", ""),
            base_url=os.getenv("MIMO_BASE_URL", "https://api.moonshot.cn/v1"),
        )

    async def reason(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            resp = await self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You output strict JSON only."},
                    {"role": "user", "content": REASONING_PROMPT.format(event=json.dumps(event, indent=2))},
                ],
                temperature=0.2,
                max_tokens=1500,
            )
            text = resp.choices[0].message.content.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text)
        except Exception as e:
            logger.error(f"Reasoner failed: {e}")
            return None

    async def run(self):
        logger.info(f"Reasoner started — model={self.model}")
        while True:
            event = await self.bus.subscribe(self.input_topic)
            verdict = await self.reason(event)
            if verdict:
                payload = {**event, "verdict": verdict}
                await self.bus.publish(self.output_topic, payload)
