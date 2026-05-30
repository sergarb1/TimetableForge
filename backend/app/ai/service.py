import json
import logging
from typing import Optional

from app.ai.ollama_provider import OllamaProvider
from app.constraints.base import create_constraint, list_constraint_types
from app.solver.solver import ScheduleSolver

logger = logging.getLogger(__name__)


class AIService:
    def __init__(self, provider: Optional[OllamaProvider] = None):
        self.provider = provider or OllamaProvider()

    async def parse_natural_language_constraint(self, text: str) -> dict:
        result = await self.provider.parse_constraint(text)
        if "type" not in result:
            raise ValueError(f"Could not parse constraint from: {text}")
        try:
            constraint = create_constraint(
                constraint_type=result["type"],
                data=result.get("data", {}),
                is_hard=result.get("is_hard", True),
                weight=result.get("weight", 1.0),
            )
            errors = constraint.validate()
            if errors:
                raise ValueError(f"Generated constraint is invalid: {errors}")
        except Exception as e:
            logger.error(f"Constraint creation failed: {e}")
            raise
        return result

    async def explain_schedule_conflicts(self, solver: ScheduleSolver, infeasible_constraints: list[str]) -> str:
        return await self.provider.explain_conflicts(infeasible_constraints)

    async def suggest_relaxations(self, constraint_configs: list[dict]) -> str:
        return await self.provider.suggest_relaxations(constraint_configs)

    async def summarize_schedule(self, assignments: list[dict], score: float) -> str:
        data = {
            "total_assignments": len(assignments),
            "score": score,
            "assignments": assignments[:20],
        }
        return await self.provider.summarize_schedule(data)

    def list_available_constraint_types(self) -> list[str]:
        return list_constraint_types()
