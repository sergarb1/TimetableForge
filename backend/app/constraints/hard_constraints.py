from typing import Any

from ortools.sat.python.cp_model import CpModel

from app.constraints.base import Constraint, register_constraint


@register_constraint
class TeacherAvailabilityConstraint(Constraint):
    type = "teacher_availability"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        teacher_id = self.data["teacher_id"]
        forbidden_slots = self.data.get("forbidden_slots", [])
        slot_vars = variables.get("teacher_slot_vars", {}).get(teacher_id, {})
        for slot in forbidden_slots:
            if slot in slot_vars:
                for var in slot_vars[slot]:
                    model.Add(var == 0)
        return []

    def validate(self) -> list[str]:
        errors = []
        if "teacher_id" not in self.data:
            errors.append("teacher_id is required")
        if "forbidden_slots" not in self.data:
            errors.append("forbidden_slots is required")
        return errors

    def explain(self) -> str:
        teacher_id = self.data.get("teacher_id", "?")
        slots = self.data.get("forbidden_slots", [])
        return f"El profesor {teacher_id} no está disponible en los slots {slots}"


@register_constraint
class NoTeacherDuplicateConstraint(Constraint):
    type = "no_teacher_duplicate"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        teacher_id = self.data["teacher_id"]
        slot_vars = variables.get("teacher_slot_vars", {}).get(teacher_id, {})
        for slot, var_list in slot_vars.items():
            if len(var_list) > 1:
                model.Add(sum(var_list) <= 1)
        return []

    def validate(self) -> list[str]:
        if "teacher_id" not in self.data:
            return ["teacher_id is required"]
        return []

    def explain(self) -> str:
        return f"El profesor {self.data.get('teacher_id', '?')} no puede impartir dos clases simultáneamente"


@register_constraint
class NoGroupDuplicateConstraint(Constraint):
    type = "no_group_duplicate"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        group_id = self.data["group_id"]
        slot_vars = variables.get("group_slot_vars", {}).get(group_id, {})
        for slot, var_list in slot_vars.items():
            if len(var_list) > 1:
                model.Add(sum(var_list) <= 1)
        return []

    def validate(self) -> list[str]:
        if "group_id" not in self.data:
            return ["group_id is required"]
        return []

    def explain(self) -> str:
        return f"El grupo {self.data.get('group_id', '?')} no puede tener dos clases simultáneamente"


@register_constraint
class NoRoomDuplicateConstraint(Constraint):
    type = "no_room_duplicate"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        room_id = self.data["room_id"]
        slot_vars = variables.get("room_slot_vars", {}).get(room_id, {})
        for slot, var_list in slot_vars.items():
            if len(var_list) > 1:
                model.Add(sum(var_list) <= 1)
        return []

    def validate(self) -> list[str]:
        if "room_id" not in self.data:
            return ["room_id is required"]
        return []

    def explain(self) -> str:
        return f"El aula {self.data.get('room_id', '?')} no puede tener dos clases simultáneamente"


@register_constraint
class RoomCapacityConstraint(Constraint):
    type = "room_capacity"

    def add_to_solver(self, model: CpModel, variables: dict) -> list:
        group_sizes = variables.get("group_sizes", {})
        lessons = variables.get("lessons", [])
        rooms = variables.get("rooms", [])
        n_slots = variables["n_slots"]
        assign = variables["assign"]

        room_id = self.data["room_id"]
        max_capacity = self.data.get("max_capacity", 30)

        for l_idx, lesson in enumerate(lessons):
            gid = lesson.group.id
            if group_sizes.get(gid, 0) > max_capacity:
                for s_idx in range(n_slots):
                    for r_idx, room in enumerate(rooms):
                        if room.id == room_id:
                            model.Add(assign[(l_idx, s_idx, r_idx)] == 0)
        return []

    def validate(self) -> list[str]:
        errors = []
        if "room_id" not in self.data:
            errors.append("room_id is required")
        if "max_capacity" not in self.data:
            errors.append("max_capacity is required")
        return errors

    def explain(self) -> str:
        return f"El aula {self.data.get('room_id', '?')} tiene capacidad máxima de {self.data.get('max_capacity', '?')} estudiantes"
