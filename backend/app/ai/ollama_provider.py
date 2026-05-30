import json
import logging
from typing import Any, Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class OllamaProvider:
    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None):
        self.base_url = base_url or settings.ollama_url
        self.model = model or settings.ollama_model

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.1) -> str:
        payload: dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "temperature": temperature,
        }
        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                response = await client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "")
            except Exception as e:
                logger.error(f"Ollama request failed: {e}")
                raise

    async def generate_structured(self, prompt: str, system_prompt: Optional[str] = None) -> dict:
        raw = await self.generate(prompt, system_prompt, temperature=0.05)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            logger.warning(f"Ollama returned non-JSON: {raw[:200]}")
            return {"raw": raw}

    async def parse_constraint(self, text: str) -> dict:
        system = """Eres un asistente experto en generar restricciones estructuradas para horarios escolares.
Responde SOLO con JSON válido. El JSON debe tener la forma:
{
  "type": "tipo_de_restriccion",
  "data": { ... },
  "is_hard": true/false,
  "weight": 1.0
}

Tipos disponibles:
- teacher_availability: {"teacher_id": int, "forbidden_slots": [int]}
- no_teacher_duplicate: {"teacher_id": int}
- no_group_duplicate: {"group_id": int}
- no_room_duplicate: {"room_id": int}
- room_capacity: {"room_id": int, "max_capacity": int}
- max_hours: {"teacher_id": int, "max_hours": int}
- consecutive_block: {"teacher_id": int, "max_block": int}
- no_gaps: {"teacher_id": int}
- preferred_hours: {"teacher_id": int, "preferred_slots": [int]}"""

        prompt = f"Convierte esta solicitud en lenguaje natural a una restricción estructurada:\n\n{text}"
        return await self.generate_structured(prompt, system)

    async def explain_conflicts(self, conflicts: list[str]) -> str:
        system = "Eres un asistente experto explicando conflictos en horarios escolares. Responde en español de forma clara y concisa."
        prompt = f"Explica los siguientes conflictos de horario y sugiere soluciones:\n\n" + "\n".join(f"- {c}" for c in conflicts)
        return await self.generate(prompt, system, temperature=0.3)

    async def suggest_relaxations(self, constraint_data: list[dict]) -> str:
        system = "Eres un asistente experto en optimización de horarios. Sugiere qué restricciones relajar para hacer factible el horario."
        prompt = f"El horario es infactible con estas restricciones. Sugiere qué relajar:\n\n{json.dumps(constraint_data, indent=2)}"
        return await self.generate(prompt, system, temperature=0.3)

    async def summarize_schedule(self, schedule_data: dict) -> str:
        system = "Eres un asistente experto resumiendo horarios escolares. Responde en español."
        prompt = f"Resume este horario escolar de forma clara:\n\n{json.dumps(schedule_data, indent=2)}"
        return await self.generate(prompt, system, temperature=0.2)

    async def compare_schedules(self, schedule_a: dict, schedule_b: dict) -> str:
        system = "Eres un asistente experto comparando horarios escolares. Responde en español."
        prompt = f"Compara estos dos horarios y destaca diferencias clave:\n\nHORARIO A:\n{json.dumps(schedule_a, indent=2)}\n\nHORARIO B:\n{json.dumps(schedule_b, indent=2)}"
        return await self.generate(prompt, system, temperature=0.2)
