import asyncio
import json
from app.auth.jwt import hash_password
from app.core.database import async_session
from app.models.orm_models import CentreModel, UserModel
from app.repositories.repositories import (
    TeacherRepository, SubjectRepository, GroupRepository,
    RoomRepository, TimeSlotRepository, LessonRepository,
    ConstraintRepository,
)


async def seed():
    async with async_session() as session:
        teacher_repo = TeacherRepository(session)
        subject_repo = SubjectRepository(session)
        group_repo = GroupRepository(session)
        room_repo = RoomRepository(session)
        timeslot_repo = TimeSlotRepository(session)
        lesson_repo = LessonRepository(session)
        constraint_repo = ConstraintRepository(session)

        # ========== CENTRO POR DEFECTO ==========
        centre = CentreModel(name="IES Centro", code="IES001", address="Calle Principal 1")
        session.add(centre)
        await session.flush()
        centre_id = centre.id
        print(f"Creado centro #{centre_id}")

        # ========== USUARIO ADMIN ==========
        admin = UserModel(
            username="admin",
            email="admin@ies.local",
            hashed_password=hash_password("admin"),
            full_name="Administrador",
            role="admin",
        )
        session.add(admin)
        await session.flush()
        print(f"Creado usuario admin (password: admin)")

        # ========== PROFESORES (130) ==========
        teachers = []
        for i in range(1, 131):
            t = await teacher_repo.create({
                "name": f"Profesor {i}",
                "code": f"PROF{i:03d}",
                "max_hours_per_week": 21,
                "max_hours_per_day": 7,
                "centre_id": centre_id,
            })
            teachers.append(t)
        print(f"Creados {len(teachers)} profesores")

        # ========== ASIGNATURAS ==========
        subjects_data = [
            # Bachillerato
            {"name": "Matemáticas I", "code": "MAT1", "hours_per_week": 4},
            {"name": "Matemáticas II", "code": "MAT2", "hours_per_week": 4},
            {"name": "Física", "code": "FIS", "hours_per_week": 3, "requires_lab": True},
            {"name": "Química", "code": "QUI", "hours_per_week": 3, "requires_lab": True},
            {"name": "Biología", "code": "BIO", "hours_per_week": 3, "requires_lab": True},
            {"name": "Dibujo Técnico", "code": "DIB", "hours_per_week": 3},
            {"name": "Latín", "code": "LAT", "hours_per_week": 4},
            {"name": "Griego", "code": "GRI", "hours_per_week": 4},
            {"name": "Historia del Arte", "code": "HART", "hours_per_week": 3},
            {"name": "Literatura Universal", "code": "LITU", "hours_per_week": 3},
            {"name": "Lengua y Literatura", "code": "LEN", "hours_per_week": 4},
            {"name": "Inglés", "code": "ING", "hours_per_week": 3},
            {"name": "Historia de España", "code": "HES", "hours_per_week": 3},
            {"name": "Historia de la Filosofía", "code": "HFIL", "hours_per_week": 3},
            {"name": "Educación Física", "code": "EF", "hours_per_week": 2},
            {"name": "Tutoría", "code": "TUT", "hours_per_week": 1},
            {"name": "Religión", "code": "REL", "hours_per_week": 1},
            # FP Informática
            {"name": "Montaje y Mantenimiento", "code": "MME", "hours_per_week": 5, "requires_lab": True},
            {"name": "Sistemas Operativos", "code": "SO", "hours_per_week": 5, "requires_lab": True},
            {"name": "Redes Locales", "code": "RL", "hours_per_week": 5, "requires_lab": True},
            {"name": "Aplicaciones Ofimáticas", "code": "AOF", "hours_per_week": 5, "requires_lab": True},
            {"name": "Programación", "code": "PRO", "hours_per_week": 6, "requires_lab": True},
            {"name": "Lenguajes de Marcas", "code": "LM", "hours_per_week": 4, "requires_lab": True},
            {"name": "Bases de Datos", "code": "BD", "hours_per_week": 6, "requires_lab": True},
            {"name": "Entornos de Desarrollo", "code": "ED", "hours_per_week": 4, "requires_lab": True},
            {"name": "Desarrollo Web", "code": "DW", "hours_per_week": 6, "requires_lab": True},
            {"name": "Desarrollo Web Cliente", "code": "DWC", "hours_per_week": 6, "requires_lab": True},
            {"name": "Despliegue Apps", "code": "DA", "hours_per_week": 4, "requires_lab": True},
            # FP Administración
            {"name": "Contabilidad", "code": "CON", "hours_per_week": 6, "requires_lab": True},
            {"name": "RRHH", "code": "RRHH", "hours_per_week": 5},
            {"name": "Financiera", "code": "FIN", "hours_per_week": 5, "requires_lab": True},
            {"name": "Derecho Empresarial", "code": "DER", "hours_per_week": 4},
            {"name": "Ofimática Avanzada", "code": "OFA", "hours_per_week": 5, "requires_lab": True},
            {"name": "FOL", "code": "FOL", "hours_per_week": 3},
            {"name": "Empresa", "code": "EMP", "hours_per_week": 3},
            {"name": "Inglés Técnico", "code": "INGT", "hours_per_week": 2},
        ]
        subjects = []
        for s in subjects_data:
            subjects.append(await subject_repo.create(s))
        print(f"Creados {len(subjects)} asignaturas")

        # ========== GRUPOS ==========
        groups_data = [
            ("1º Bach Ciencias", "1BAC", 30, 1),
            ("1º Bach Humanidades", "1BAH", 25, 1),
            ("2º Bach Ciencias", "2BAC", 28, 2),
            ("2º Bach Humanidades", "2BAH", 22, 2),
            ("1º SMR", "1SMR", 25, 1),
            ("2º SMR", "2SMR", 20, 2),
            ("1º DAW", "1DAW", 25, 1),
            ("2º DAW", "2DAW", 20, 2),
            ("1º DAM", "1DAM", 25, 1),
            ("2º DAM", "2DAM", 20, 2),
            ("1º Administración", "1ADM", 28, 1),
            ("2º Administración", "2ADM", 24, 2),
        ]
        groups = []
        for name, code, size, year in groups_data:
            groups.append(await group_repo.create({"name": name, "code": code, "size": size, "year": year, "centre_id": centre_id}))
        print(f"Creados {len(groups)} grupos")

        # ========== AULAS ==========
        rooms = []
        for i in range(1, 21):
            rooms.append(await room_repo.create({"name": f"Aula {i}", "code": f"A{i:02d}", "capacity": 30, "centre_id": centre_id}))
        for i in range(1, 9):
            rooms.append(await room_repo.create({"name": f"Lab {i}", "code": f"L{i:02d}", "capacity": 25, "is_lab": True, "centre_id": centre_id}))
        rooms.append(await room_repo.create({"name": "Salón Actos", "code": "SALON", "capacity": 200, "centre_id": centre_id}))
        rooms.append(await room_repo.create({"name": "Biblioteca", "code": "BIBLIO", "capacity": 50, "centre_id": centre_id}))
        print(f"Creados {len(rooms)} aulas")

        # ========== FRANJAS (IDs 1-30 mañana, 31-60 tarde) ==========
        days = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
        morning_ids = []
        afternoon_ids = []
        slot_idx = 1
        for day in days:
            for hour in range(8, 14):
                ts = await timeslot_repo.create({
                    "day": day, "start_hour": hour, "start_minute": 0,
                    "end_hour": hour + 1, "end_minute": 0,
                    "slot_index": slot_idx,
                })
                morning_ids.append(ts.id)
                slot_idx += 1
            for hour in range(15, 21):
                ts = await timeslot_repo.create({
                    "day": day, "start_hour": hour, "start_minute": 0,
                    "end_hour": hour + 1, "end_minute": 0,
                    "slot_index": slot_idx,
                })
                afternoon_ids.append(ts.id)
                slot_idx += 1
        print(f"Creadas 60 franjas (mañana IDs {morning_ids[0]}-{morning_ids[-1]}, tarde IDs {afternoon_ids[0]}-{afternoon_ids[-1]})")

        # ========== LECCIONES ==========
        lessons = []
        lecciones = [
            # Bachillerato (grupos 1-4)
            # subj_idx is 0-based index into subjects list
            # 1BAC: MAT1(0), LEN(10), ING(11), FIS(2), EF(14), TUT(15), REL(16)
            (0, 1, 4), (10, 1, 4), (11, 1, 3), (2, 1, 3), (14, 1, 2), (15, 1, 1), (16, 1, 1),
            # 1BAH: MAT1(0), LEN(10), ING(11), LAT(6), HART(8), EF(14), TUT(15), REL(16)
            (0, 2, 4), (10, 2, 4), (11, 2, 3), (6, 2, 4), (8, 2, 3), (14, 2, 2), (15, 2, 1), (16, 2, 1),
            # 2BAC: MAT2(1), LEN(10), ING(11), HFIL(13), QUI(3), EF(14), TUT(15), REL(16)
            (1, 3, 4), (10, 3, 4), (11, 3, 3), (13, 3, 3), (3, 3, 3), (14, 3, 2), (15, 3, 1), (16, 3, 1),
            # 2BAH: MAT2(1), LEN(10), ING(11), HFIL(13), GRI(7), LITU(9), EF(14), TUT(15), REL(16)
            (1, 4, 4), (10, 4, 4), (11, 4, 3), (13, 4, 3), (7, 4, 4), (9, 4, 3), (14, 4, 2), (15, 4, 1), (16, 4, 1),
            # SMR (grupos 5-6)
            (17, 5, 5), (18, 5, 5), (20, 5, 3), (33, 5, 3),
            (18, 6, 5), (19, 6, 5), (20, 6, 3), (33, 6, 3),
            # DAW (grupos 7-8)
            (21, 7, 6), (22, 7, 4), (23, 7, 6), (24, 7, 4), (33, 7, 3), (34, 7, 3), (35, 7, 2),
            (25, 8, 6), (26, 8, 6), (27, 8, 4), (33, 8, 3), (34, 8, 3), (35, 8, 2),
            # DAM (grupos 9-10)
            (21, 9, 6), (22, 9, 4), (23, 9, 6), (24, 9, 4), (33, 9, 3), (34, 9, 3), (35, 9, 2),
            (21, 10, 4), (22, 10, 4), (23, 10, 4), (25, 10, 6), (33, 10, 3), (34, 10, 3), (35, 10, 2),
            # ADM (grupos 11-12)
            (28, 11, 6), (29, 11, 5), (30, 11, 5), (31, 11, 4), (32, 11, 5), (33, 11, 3),
            (28, 12, 6), (30, 12, 5), (31, 12, 4), (32, 12, 5), (33, 12, 3),
        ]

        teacher_pool = {
            "bach": teachers[0:40],
            "smr": teachers[40:60],
            "daw": teachers[60:90],
            "adm": teachers[90:130],
        }

        for subj_idx, group_idx, hours in lecciones:
            group = groups[group_idx - 1]
            if group_idx <= 4:
                prof = teacher_pool["bach"][subj_idx % 40]
            elif group_idx <= 6:
                prof = teacher_pool["smr"][subj_idx % 20]
            elif group_idx <= 10:
                prof = teacher_pool["daw"][subj_idx % 30]
            else:
                prof = teacher_pool["adm"][subj_idx % 40]
            lesson = await lesson_repo.create({
                "subject_id": subjects[subj_idx].id,
                "teacher_id": prof.id,
                "group_id": group.id,
                "hours_per_week": hours,
            })
            lessons.append(lesson)
        print(f"Creadas {len(lessons)} lecciones")

        # ========== RESTRICCIONES ==========
        for t in teachers:
            await constraint_repo.create({
                "type": "no_teacher_duplicate",
                "data": json.dumps({"teacher_id": t.id}),
                "is_hard": True, "weight": 1.0,
            })
        for g in groups:
            await constraint_repo.create({
                "type": "no_group_duplicate",
                "data": json.dumps({"group_id": g.id}),
                "is_hard": True, "weight": 1.0,
            })
        for r in rooms:
            await constraint_repo.create({
                "type": "no_room_duplicate",
                "data": json.dumps({"room_id": r.id}),
                "is_hard": True, "weight": 1.0,
            })

        # Max horas soft constraints
        for t in teachers:
            await constraint_repo.create({
                "type": "max_hours",
                "data": json.dumps({"teacher_id": t.id, "max_hours": 6}),
                "is_hard": False, "weight": 3.0,
            })

        # Balance diario
        for t in teachers:
            await constraint_repo.create({
                "type": "daily_balance",
                "data": json.dumps({"teacher_id": t.id, "max_per_day": 5}),
                "is_hard": False, "weight": 2.0,
            })

        # Disponibilidad: Bachillerato mañana, FP tarde
        for t in teachers[:40]:
            await constraint_repo.create({
                "type": "teacher_availability",
                "data": json.dumps({"teacher_id": t.id, "forbidden_slots": afternoon_ids}),
                "is_hard": True, "weight": 1.0,
            })
        for t in teachers[40:]:
            await constraint_repo.create({
                "type": "teacher_availability",
                "data": json.dumps({"teacher_id": t.id, "forbidden_slots": morning_ids}),
                "is_hard": True, "weight": 1.0,
            })

        await session.commit()
        print("Seed completado!")


if __name__ == "__main__":
    asyncio.run(seed())
