from app.domain.entities import TimeSlot


class ScheduleEvaluator:
    @staticmethod
    def evaluate(assignments: list[dict], timeslots: list[TimeSlot]) -> dict:
        total = len(assignments)
        if total == 0:
            return {"score": 0, "issues": ["No hay clases asignadas"]}

        timeslot_map = {ts.slot_index: ts for ts in timeslots}
        day_counts = {}
        teacher_counts = {}
        teacher_days = {}
        room_counts = {}
        gaps_by_teacher = {}

        for a in assignments:
            ts = timeslot_map.get(a["slot_index"])
            if ts is None:
                continue
            day_counts[ts.day.name] = day_counts.get(ts.day.name, 0) + 1
            room_counts[a.get("room_id", 0)] = room_counts.get(a.get("room_id", 0), 0) + 1

        n_days = len(day_counts)
        issues = []

        if n_days < 3:
            issues.append(f"Distribución pobre: solo {n_days} días usados")

        max_day = max(day_counts.values()) if day_counts else 0
        min_day = min(day_counts.values()) if day_counts else 0
        if max_day > 2 * min_day and min_day > 0:
            issues.append(f"Desequilibrio: día máximo {max_day} clases vs mínimo {min_day}")

        efficiency = sum(day_counts.values()) / max(1, n_days * 30)
        if efficiency < 0.3:
            issues.append(f"Baja densidad: solo {efficiency:.0%} de capacidad usada")

        return {
            "total_classes": total,
            "days_used": n_days,
            "per_day": day_counts,
            "max_per_day": max_day,
            "efficiency": round(efficiency, 2),
            "issues": issues,
            "quality": "good" if len(issues) == 0 else "fair" if len(issues) <= 2 else "poor",
        }
