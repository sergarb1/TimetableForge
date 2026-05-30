import logging
from dataclasses import dataclass
from typing import Any, Optional

from ortools.sat.python.cp_model import CpModel, CpSolver, OPTIMAL, FEASIBLE, INFEASIBLE

from app.constraints.base import Constraint, create_constraint
from app.domain.entities import Group, Lesson, Room, Teacher, TimeSlot

logger = logging.getLogger(__name__)


@dataclass
class SolverConfig:
    time_limit_seconds: int = 300
    num_search_workers: int = 4
    log_search_progress: bool = True


class ScheduleSolver:
    def __init__(self, config: Optional[SolverConfig] = None):
        self.config = config or SolverConfig()
        self.model = CpModel()
        self.constraints: list[Constraint] = []
        self.lessons: list[Lesson] = []
        self.teachers: list[Teacher] = []
        self.groups: list[Group] = []
        self.rooms: list[Room] = []
        self.timeslots: list[TimeSlot] = []
        self.variables: dict[str, Any] = {}
        self._fixed_assignments: Optional[list[dict]] = None

    def load_data(
        self,
        lessons: list[Lesson],
        teachers: list[Teacher],
        groups: list[Group],
        rooms: list[Room],
        timeslots: list[TimeSlot],
    ):
        self.lessons = lessons
        self.teachers = teachers
        self.groups = groups
        self.rooms = rooms
        self.timeslots = timeslots

    def set_fixed_assignments(self, fixed: list[dict]):
        self._fixed_assignments = fixed

    def add_constraint(self, constraint: Constraint):
        self.constraints.append(constraint)

    def add_constraint_from_dict(self, constraint_type: str, data: dict, is_hard: bool = True, weight: float = 1.0):
        constraint = create_constraint(constraint_type, data, is_hard, weight)
        self.constraints.append(constraint)

    def clear_constraints(self):
        self.constraints = []

    def _build_variables(self):
        self.model = CpModel()
        n_lessons = len(self.lessons)
        n_slots = len(self.timeslots)
        n_rooms = len(self.rooms)

        slot_keys = [ts.slot_index for ts in self.timeslots]

        assign = {}
        for l in range(n_lessons):
            for s in range(n_slots):
                for r in range(n_rooms):
                    var = self.model.NewBoolVar(f"x_l{l}_s{s}_r{r}")
                    assign[(l, s, r)] = var

        teacher_slot_vars: dict[int, dict[int, list]] = {t.id: {sk: [] for sk in slot_keys} for t in self.teachers}
        group_slot_vars: dict[int, dict[int, list]] = {g.id: {sk: [] for sk in slot_keys} for g in self.groups}
        room_slot_vars: dict[int, dict[int, list]] = {r.id: {sk: [] for sk in slot_keys} for r in self.rooms}

        for l in range(n_lessons):
            lesson = self.lessons[l]
            tid = lesson.teacher.id
            gid = lesson.group.id
            for s in range(n_slots):
                sk = slot_keys[s]
                for r in range(n_rooms):
                    rid = self.rooms[r].id
                    var = assign[(l, s, r)]
                    teacher_slot_vars[tid][sk].append(var)
                    group_slot_vars[gid][sk].append(var)
                    room_slot_vars[rid][sk].append(var)

        self.variables = {
            "assign": assign,
            "n_lessons": n_lessons,
            "n_slots": n_slots,
            "n_rooms": n_rooms,
            "slot_keys": slot_keys,
            "lessons": self.lessons,
            "teachers": self.teachers,
            "groups": self.groups,
            "rooms": self.rooms,
            "timeslots": self.timeslots,
            "teacher_slot_vars": teacher_slot_vars,
            "group_slot_vars": group_slot_vars,
            "room_slot_vars": room_slot_vars,
            "group_sizes": {g.id: g.size for g in self.groups},
        }

    def _add_base_constraints(self):
        n_lessons = self.variables["n_lessons"]
        n_slots = self.variables["n_slots"]
        n_rooms = self.variables["n_rooms"]
        assign = self.variables["assign"]
        slot_keys = self.variables["slot_keys"]

        for l_idx in range(n_lessons):
            self.model.Add(
                sum(assign[(l_idx, s, r)] for s in range(n_slots) for r in range(n_rooms)) == 1
            )

            lesson = self.lessons[l_idx]
            if lesson.fixed_slot is not None:
                for s_idx in range(n_slots):
                    if slot_keys[s_idx] != lesson.fixed_slot:
                        for r_idx in range(n_rooms):
                            self.model.Add(assign[(l_idx, s_idx, r_idx)] == 0)

        for s_idx in range(n_slots):
            for r_idx in range(n_rooms):
                self.model.Add(
                    sum(assign[(l, s_idx, r_idx)] for l in range(n_lessons)) <= 1
                )

    def _add_fixed_assignments(self):
        if not self._fixed_assignments:
            return
        assign = self.variables["assign"]
        n_slots = self.variables["n_slots"]
        n_rooms = self.variables["n_rooms"]
        slot_keys = self.variables["slot_keys"]
        lesson_id_to_idx = {l.id: idx for idx, l in enumerate(self.lessons)}
        room_id_to_idx = {r.id: idx for idx, r in enumerate(self.rooms)}

        for fa in self._fixed_assignments:
            lid = fa["lesson_id"]
            sk = fa["slot_index"]
            rid = fa["room_id"]
            l_idx = lesson_id_to_idx.get(lid)
            r_idx = room_id_to_idx.get(rid)
            if l_idx is None or r_idx is None:
                continue
            s_idx = None
            for i, ssk in enumerate(slot_keys):
                if ssk == sk:
                    s_idx = i
                    break
            if s_idx is None:
                continue
            for s in range(n_slots):
                for r in range(n_rooms):
                    if s == s_idx and r == r_idx:
                        self.model.Add(assign[(l_idx, s, r)] == 1)
                    else:
                        self.model.Add(assign[(l_idx, s, r)] == 0)

    def build_model(self):
        self._build_variables()
        self._add_base_constraints()
        self._add_fixed_assignments()

        all_penalties = []
        for constraint in self.constraints:
            errors = constraint.validate()
            if errors:
                logger.warning(f"Constraint {constraint.type} validation errors: {errors}")
                raise ValueError(f"Invalid constraint {constraint.type}: {errors}")
            penalties = constraint.add_to_solver(self.model, self.variables)
            if penalties:
                all_penalties.extend(penalties)

        if all_penalties:
            self.model.Minimize(sum(all_penalties))

    def solve(self) -> Optional[dict]:
        self.build_model()
        solver = CpSolver()
        solver.parameters.max_time_in_seconds = self.config.time_limit_seconds
        solver.parameters.num_search_workers = self.config.num_search_workers
        solver.parameters.log_search_progress = self.config.log_search_progress

        status = solver.Solve(self.model)

        if status == INFEASIBLE:
            logger.warning("Model is infeasible")
            return None

        if status in (OPTIMAL, FEASIBLE):
            assignments = []
            n_lessons = self.variables["n_lessons"]
            n_slots = self.variables["n_slots"]
            n_rooms = self.variables["n_rooms"]
            assign = self.variables["assign"]

            for l in range(n_lessons):
                for s in range(n_slots):
                    for r in range(n_rooms):
                        if solver.Value(assign[(l, s, r)]) == 1:
                            assignments.append({
                                "lesson_id": self.lessons[l].id,
                                "slot_index": self.timeslots[s].slot_index,
                                "room_id": self.rooms[r].id,
                            })

            score = solver.ObjectiveValue() if hasattr(solver, "ObjectiveValue") else 0.0
            return {"assignments": assignments, "score": score, "status": status}

        logger.warning(f"Solver returned status {status}")
        return None


def solve_schedule(
    lessons: list[Lesson],
    teachers: list[Teacher],
    groups: list[Group],
    rooms: list[Room],
    timeslots: list[TimeSlot],
    constraint_configs: Optional[list[dict]] = None,
    time_limit: int = 30,
) -> Optional[dict]:
    solver = ScheduleSolver(config=SolverConfig(time_limit_seconds=time_limit))
    solver.load_data(lessons, teachers, groups, rooms, timeslots)

    if constraint_configs:
        for cc in constraint_configs:
            solver.add_constraint_from_dict(
                constraint_type=cc["type"],
                data=cc.get("data", {}),
                is_hard=cc.get("is_hard", True),
                weight=cc.get("weight", 1.0),
            )

    return solver.solve()
