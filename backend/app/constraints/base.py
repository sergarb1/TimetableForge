from abc import ABC, abstractmethod
from typing import Any

from ortools.sat.python.cp_model import CpModel


class Constraint(ABC):
    type: str = "base"

    def __init__(self, data: dict[str, Any], is_hard: bool = True, weight: float = 1.0):
        self.data = data
        self.is_hard = is_hard
        self.weight = weight

    @abstractmethod
    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        ...

    @abstractmethod
    def validate(self) -> list[str]:
        ...

    @abstractmethod
    def explain(self) -> str:
        ...

    def serialize(self) -> dict:
        return {
            "type": self.type,
            "data": self.data,
            "is_hard": self.is_hard,
            "weight": self.weight,
        }

    @classmethod
    def deserialize(cls, data: dict) -> "Constraint":
        return cls(
            data=data.get("data", {}),
            is_hard=data.get("is_hard", True),
            weight=data.get("weight", 1.0),
        )


_registry: dict[str, type[Constraint]] = {}


def register_constraint(cls: type[Constraint]) -> type[Constraint]:
    _registry[cls.type] = cls
    return cls


def get_constraint_class(constraint_type: str) -> type[Constraint]:
    if constraint_type not in _registry:
        raise ValueError(f"Unknown constraint type: {constraint_type}")
    return _registry[constraint_type]


def create_constraint(constraint_type: str, data: dict, is_hard: bool = True, weight: float = 1.0) -> Constraint:
    cls = get_constraint_class(constraint_type)
    return cls(data=data, is_hard=is_hard, weight=weight)


def list_constraint_types() -> list[str]:
    return list(_registry.keys())
