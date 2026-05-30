from typing import Any

from ortools.sat.python.cp_model import CpModel

from app.constraints.base import Constraint, register_constraint


def _int_weight(w: float) -> int:
    return max(1, int(w * 100))


@register_constraint
class MaxHoursConstraint(Constraint):
    type = "max_hours"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        teacher_id = self.data["teacher_id"]
        max_hours = self.data.get("max_hours", 8)
        slot_vars = variables.get("teacher_slot_vars", {}).get(teacher_id, {})
        penalties = []

        all_vars = []
        for var_list in slot_vars.values():
            all_vars.extend(var_list)

        if self.is_hard:
            model.Add(sum(all_vars) <= max_hours)
        else:
            penalty = model.NewIntVar(0, len(all_vars), f"penalty_max_hours_{teacher_id}")
            model.Add(sum(all_vars) <= max_hours + penalty)
            penalties.append(penalty * _int_weight(self.weight))

        return penalties

    def validate(self) -> list[str]:
        errors = []
        if "teacher_id" not in self.data:
            errors.append("teacher_id is required")
        if "max_hours" not in self.data:
            errors.append("max_hours is required")
        return errors

    def explain(self) -> str:
        teacher_id = self.data.get("teacher_id", "?")
        max_h = self.data.get("max_hours", "?")
        return f"El profesor {teacher_id} tiene un máximo de {max_h} horas"


@register_constraint
class ConsecutiveBlockConstraint(Constraint):
    type = "consecutive_block"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        teacher_id = self.data["teacher_id"]
        max_block = self.data.get("max_block", 3)
        slot_vars = variables.get("teacher_slot_vars", {}).get(teacher_id, {})
        sorted_slots = sorted(slot_vars.keys())
        penalties = []

        for i in range(len(sorted_slots) - max_block):
            block_keys = sorted_slots[i: i + max_block + 1]
            block_vars = []
            for k in block_keys:
                block_vars.extend(slot_vars[k])

            if self.is_hard:
                model.Add(sum(block_vars) <= max_block)
            else:
                overflow = model.NewIntVar(0, max_block, f"overflow_block_{teacher_id}_{i}")
                model.Add(sum(block_vars) <= max_block + overflow)
                penalties.append(overflow * _int_weight(self.weight))

        return penalties

    def validate(self) -> list[str]:
        errors = []
        if "teacher_id" not in self.data:
            errors.append("teacher_id is required")
        if "max_block" not in self.data:
            errors.append("max_block is required")
        return errors

    def explain(self) -> str:
        return f"El profesor {self.data.get('teacher_id', '?')} no puede tener más de {self.data.get('max_block', '?')} horas consecutivas"


@register_constraint
class NoGapsConstraint(Constraint):
    type = "no_gaps"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        teacher_id = self.data["teacher_id"]
        slot_vars = variables.get("teacher_slot_vars", {}).get(teacher_id, {})
        sorted_slots = sorted(slot_vars.keys())
        penalties = []

        for i in range(len(sorted_slots) - 2):
            k0, k1, k2 = sorted_slots[i], sorted_slots[i + 1], sorted_slots[i + 2]
            v0 = sum(slot_vars[k0]) if slot_vars[k0] else self._zero()
            v1 = sum(slot_vars[k1]) if slot_vars[k1] else self._zero()
            v2 = sum(slot_vars[k2]) if slot_vars[k2] else self._zero()

            if self.is_hard:
                model.Add(v0 + v2 <= 1 + v1)
            else:
                gap = model.NewBoolVar(f"gap_{teacher_id}_{i}")
                model.Add(v0 + v2 > 1 + v1).OnlyEnforceIf(gap)
                penalties.append(gap * _int_weight(self.weight))

        return penalties

    def _zero(self):
        return 0

    def validate(self) -> list[str]:
        if "teacher_id" not in self.data:
            return ["teacher_id is required"]
        return []

    def explain(self) -> str:
        return f"El profesor {self.data.get('teacher_id', '?')} no debe tener huecos entre clases"


@register_constraint
class PreferredHoursConstraint(Constraint):
    type = "preferred_hours"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        teacher_id = self.data["teacher_id"]
        preferred_slots = self.data.get("preferred_slots", [])
        slot_vars = variables.get("teacher_slot_vars", {}).get(teacher_id, {})
        penalties = []

        all_vars = []
        for var_list in slot_vars.values():
            all_vars.extend(var_list)

        preferred_vars = []
        for sk in preferred_slots:
            if sk in slot_vars:
                preferred_vars.extend(slot_vars[sk])

        if self.is_hard:
            model.Add(sum(all_vars) == sum(preferred_vars))
        else:
            not_preferred = model.NewIntVar(0, len(all_vars), f"not_pref_{teacher_id}")
            model.Add(sum(all_vars) <= sum(preferred_vars) + not_preferred)
            penalties.append(not_preferred * _int_weight(self.weight))

        return penalties

    def validate(self) -> list[str]:
        errors = []
        if "teacher_id" not in self.data:
            errors.append("teacher_id is required")
        if "preferred_slots" not in self.data:
            errors.append("preferred_slots is required")
        return errors

    def explain(self) -> str:
        return f"El profesor {self.data.get('teacher_id', '?')} prefiere los slots {self.data.get('preferred_slots', [])}"


@register_constraint
class MinFreeDaysConstraint(Constraint):
    type = "min_free_days"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        teacher_id = self.data["teacher_id"]
        min_free = self.data.get("min_free_days", 2)
        slot_vars = variables.get("teacher_slot_vars", {}).get(teacher_id, {})
        penalties = []

        days: dict[int, list] = {}
        for sk, var_list in slot_vars.items():
            day = _slot_to_day(sk)
            days.setdefault(day, []).extend(var_list)

        day_active_vars = []
        for day, vars_list in days.items():
            day_active = model.NewBoolVar(f"day_active_{teacher_id}_{day}")
            total = sum(vars_list)
            model.Add(total <= 6 * day_active)
            model.Add(total >= day_active)
            day_active_vars.append(day_active)

        total_active = sum(day_active_vars)
        max_allowed = 5 - min_free

        if self.is_hard:
            model.Add(total_active <= max_allowed)
        else:
            overflow = model.NewIntVar(0, 5, f"free_day_overflow_{teacher_id}")
            model.Add(total_active <= max_allowed + overflow)
            penalties.append(overflow * _int_weight(self.weight))

        return penalties

    def validate(self) -> list[str]:
        errors = []
        if "teacher_id" not in self.data:
            errors.append("teacher_id is required")
        return errors

    def explain(self) -> str:
        return f"El profesor {self.data.get('teacher_id', '?')} debe tener al menos {self.data.get('min_free_days', 2)} días libres"


def _slot_to_day(slot_key: int) -> int:
    return (slot_key - 1) // 12


@register_constraint
class DailyBalanceConstraint(Constraint):
    type = "daily_balance"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        teacher_id = self.data["teacher_id"]
        max_per_day = self.data.get("max_per_day", 5)
        slot_vars = variables.get("teacher_slot_vars", {}).get(teacher_id, {})
        penalties = []

        day_groups: dict[int, list] = {}
        for sk, var_list in slot_vars.items():
            day = _slot_to_day(sk)
            day_groups.setdefault(day, []).extend(var_list)

        for day, vars_list in day_groups.items():
            if self.is_hard:
                model.Add(sum(vars_list) <= max_per_day)
            else:
                overflow = model.NewIntVar(0, max_per_day * 2, f"overflow_day_{teacher_id}_{day}")
                model.Add(sum(vars_list) <= max_per_day + overflow)
                penalties.append(overflow * _int_weight(self.weight))

        return penalties

    def validate(self) -> list[str]:
        errors = []
        if "teacher_id" not in self.data:
            errors.append("teacher_id is required")
        if "max_per_day" not in self.data:
            errors.append("max_per_day is required")
        return errors

    def explain(self) -> str:
        return f"El profesor {self.data.get('teacher_id', '?')} debe tener máximo {self.data.get('max_per_day', '?')} horas al día"
