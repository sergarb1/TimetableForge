import asyncio
import json
from itertools import cycle

from app.auth.jwt import hash_password
from app.core.database import async_session
from app.models.orm_models import CentreModel, UserModel
from app.repositories.repositories import (
    TeacherRepository, SubjectRepository, GroupRepository,
    RoomRepository, TimeSlotRepository, LessonRepository,
    ConstraintRepository,
)


def _make_cyclers(teachers, pool_map: dict[str, list[int]]):
    return {name: cycle(teachers[i] for i in indices) for name, indices in pool_map.items()}


async def seed():
    async with async_session() as session:
        teacher_repo = TeacherRepository(session)
        subject_repo = SubjectRepository(session)
        group_repo = GroupRepository(session)
        room_repo = RoomRepository(session)
        timeslot_repo = TimeSlotRepository(session)
        lesson_repo = LessonRepository(session)
        constraint_repo = ConstraintRepository(session)

        # ========== CENTRO ==========
        centre = CentreModel(name="IES Politécnico", code="IES002", address="Avda. de la Innovación, s/n")
        session.add(centre)
        await session.flush()
        centre_id = centre.id
        print(f"Creado centro #{centre_id}")

        # ========== USUARIO ADMIN ==========
        admin = UserModel(
            username="admin",
            email="admin@iespolitecnico.local",
            hashed_password=hash_password("admin"),
            full_name="Administrador",
            role="admin",
        )
        session.add(admin)
        await session.flush()
        print("Creado usuario admin (password: admin)")

        # ========== PROFESORES (31) ==========
        # Each teacher belongs to one subject-specialty pool.
        # Pool sizes chosen so that each pool's total hours ≤ pool_size × 30 slots
        teacher_names = [
            # Lengua (2)
            "Manuel Gómez Navarro", "Rosa Díaz Fernández",
            # Matemáticas (2)
            "Antonio García López", "María Fernández Ruiz",
            # Inglés (2)
            "Michael Brown Torres", "Patricia King García",
            # Valenciano (1)
            "Vicent Marí i Ferrer",
            # Ciencias (2)
            "Alberto Molina Vargas", "Silvia Castillo Flores",
            # Geografía e Historia (2)
            "Miguel Ángel Castro Blanco", "Paula Santamaría Peña",
            # Dibujo Técnico (1)
            "Víctor Palacios Romero",
            # Latín y Griego (1)
            "Cristina Pastor Vega",
            # Educación Física (1)
            "Óscar Montero Salgado",
            # Religión (1)
            "Monserrat Capilla Ruiz",
            # Tutoría mañana (1)
            "Aitor Méndez Plaza",
            # Informática (6)
            "Samuel Navarro Pardo", "Alba Guillén Campos", "Hugo Mateo Sánchez",
            "Irene Pastor Giménez", "Adrián Sanz Ferrer", "Javier Soler Montoro",
            # Administrativo (5)  ← was 4, causing infeasibility (140h > 4×30=120)
            "Tomás Aguilar Reyes", "Esther Caballero Martínez", "Alejandro Pons Ferrer",
            "Verónica Méndez Lara", "Rafael Vega Navarro",
            # FOL (2)
            "Enrique Marroquín Cardona", "Tania Sardà Valls",
            # Inglés Técnico (1)
            "Sarah Connor Walsh",
            # Tutoría tarde (1)
            "Olga Barrios Soria",
        ]
        assert len(teacher_names) == 31, f"Expected 31 teachers, got {len(teacher_names)}"
        teachers = []
        for name in teacher_names:
            code = "PROF" + str(len(teachers) + 1).zfill(3)
            t = await teacher_repo.create({
                "name": name,
                "code": code,
                "max_hours_per_week": 22,
                "max_hours_per_day": 7,
                "centre_id": centre_id,
            })
            teachers.append(t)
        print(f"Creados {len(teachers)} profesores")

        # Teacher indices by pool (0-based)
        pool_map = {
            "lengua":      [0, 1],
            "matematicas": [2, 3],
            "ingles":      [4, 5],
            "valenciano":  [6],
            "ciencias":    [7, 8],
            "geografia_historia": [9, 10],
            "dibujo":      [11],
            "latin_griego":[12],
            "educacion_fisica": [13],
            "religion":    [14],
            "tutoria":     [15],
            "informatica": [16, 17, 18, 19, 20, 21],
            "administrativo": [22, 23, 24, 25, 26],
            "fol":         [27, 28],
            "ingles_tecnico": [29],
            "tutoria_fp":  [30],
        }
        cyclers = _make_cyclers(teachers, pool_map)

        morning_indices = {i for pool in ["lengua", "matematicas", "ingles", "valenciano",
                                          "ciencias", "geografia_historia", "dibujo",
                                          "latin_griego", "educacion_fisica", "religion",
                                          "tutoria"]
                          for i in pool_map[pool]}
        afternoon_indices = {i for pool in ["informatica", "administrativo", "fol",
                                            "ingles_tecnico", "tutoria_fp"]
                           for i in pool_map[pool]}
        assert len(morning_indices) + len(afternoon_indices) == 31

        def pick(pool_name: str):
            return next(cyclers[pool_name])

        # Map subject index → pool name
        subject_pool = {
            # Bachillerato
            0: "lengua", 1: "lengua", 2: "ingles", 3: "ingles",
            4: "matematicas", 5: "matematicas",
            6: "ciencias", 7: "ciencias", 8: "ciencias",
            9: "dibujo",
            10: "geografia_historia", 11: "geografia_historia",
            12: "matematicas", 13: "matematicas",
            14: "latin_griego", 15: "latin_griego", 16: "latin_griego",
            17: "geografia_historia",
            18: "lengua",
            19: "educacion_fisica", 20: "religion",
            21: "tutoria", 22: "tutoria_fp",
            # FPB Informática
            23: "informatica", 24: "informatica", 25: "informatica",
            26: "informatica", 27: "informatica",
            # SMR
            28: "informatica", 29: "informatica", 30: "informatica",
            31: "informatica", 32: "informatica",
            # DAM / DAW comunes
            33: "informatica", 34: "informatica", 35: "informatica",
            36: "informatica", 37: "informatica",
            # DAW específicas
            38: "informatica", 39: "informatica", 40: "informatica", 41: "informatica",
            # DAM específicas
            42: "informatica", 43: "informatica", 44: "informatica", 45: "informatica",
            # FPB Administrativo
            46: "administrativo", 47: "administrativo", 48: "administrativo",
            49: "administrativo", 50: "administrativo",
            # ADF
            51: "administrativo", 52: "administrativo", 53: "administrativo",
            54: "administrativo", 55: "administrativo", 56: "administrativo", 57: "administrativo",
            # Transversales FP
            58: "fol", 59: "ingles_tecnico",
            # GM Administrativo
            60: "administrativo", 61: "administrativo", 62: "administrativo",
            63: "administrativo", 64: "administrativo",
            # ESO
            65: "lengua", 66: "matematicas", 67: "ingles", 68: "valenciano",
            69: "ciencias",   # Biología/Geología
            70: "ciencias",   # Física/Química
            71: "geografia_historia",
            72: "tutoria",
        }

        # ========== ASIGNATURAS ==========
        subjects_data = [
            # 0-3: Bachillerato general
            {"name": "Lengua y Literatura I", "code": "LEN1", "hours_per_week": 4},
            {"name": "Lengua y Literatura II", "code": "LEN2", "hours_per_week": 4},
            {"name": "Inglés I", "code": "ING1", "hours_per_week": 3},
            {"name": "Inglés II", "code": "ING2", "hours_per_week": 3},
            # 4-7: Ciencias
            {"name": "Matemáticas I", "code": "MAT1", "hours_per_week": 4},
            {"name": "Matemáticas II", "code": "MAT2", "hours_per_week": 4},
            {"name": "Física", "code": "FIS", "hours_per_week": 4},
            {"name": "Química", "code": "QUI", "hours_per_week": 4},
            # 8-11: Ciencias (continuación)
            {"name": "Biología", "code": "BIO", "hours_per_week": 3},
            {"name": "Dibujo Técnico", "code": "DIB", "hours_per_week": 3},
            {"name": "Historia de España", "code": "HES", "hours_per_week": 3},
            {"name": "Historia de la Filosofía", "code": "HFIL", "hours_per_week": 3},
            # 12-16: Humanidades
            {"name": "Matemáticas CCSS I", "code": "MCS1", "hours_per_week": 4},
            {"name": "Matemáticas CCSS II", "code": "MCS2", "hours_per_week": 4},
            {"name": "Latín I", "code": "LAT1", "hours_per_week": 4},
            {"name": "Latín II", "code": "LAT2", "hours_per_week": 4},
            {"name": "Griego I", "code": "GRI1", "hours_per_week": 4},
            # 17-20: Humanidades (continuación)
            {"name": "Historia del Arte", "code": "HART", "hours_per_week": 3},
            {"name": "Literatura Universal", "code": "LITU", "hours_per_week": 3},
            {"name": "Educación Física", "code": "EF", "hours_per_week": 2},
            {"name": "Religión", "code": "REL", "hours_per_week": 1},
            # 21-22: Tutorías
            {"name": "Tutoría Bachillerato", "code": "TUTB", "hours_per_week": 1},
            {"name": "Tutoría FP", "code": "TUTF", "hours_per_week": 1},
            # 23-27: FPB Informática
            {"name": "Montaje y Mantenimiento", "code": "MME", "hours_per_week": 6, "requires_lab": True},
            {"name": "Redes Básicas", "code": "RB", "hours_per_week": 5, "requires_lab": True},
            {"name": "Aplicaciones Ofimáticas Básicas", "code": "AOFB", "hours_per_week": 5, "requires_lab": True},
            {"name": "Instalaciones", "code": "INS", "hours_per_week": 5, "requires_lab": True},
            {"name": "Equipos Eléctricos", "code": "EEL", "hours_per_week": 3, "requires_lab": True},
            # 28-32: SMR
            {"name": "Montaje y Mantenimiento de Equipos", "code": "MMEQ", "hours_per_week": 5, "requires_lab": True},
            {"name": "Sistemas Operativos Monopuesto", "code": "SOM", "hours_per_week": 5, "requires_lab": True},
            {"name": "Redes Locales", "code": "RL", "hours_per_week": 5, "requires_lab": True},
            {"name": "Aplicaciones Ofimáticas", "code": "AOF", "hours_per_week": 5, "requires_lab": True},
            {"name": "Sistemas Operativos en Red", "code": "SOR", "hours_per_week": 5, "requires_lab": True},
            # 33-37: DAM / DAW comunes
            {"name": "Programación", "code": "PRO", "hours_per_week": 6, "requires_lab": True},
            {"name": "Lenguajes de Marcas", "code": "LM", "hours_per_week": 4, "requires_lab": True},
            {"name": "Bases de Datos", "code": "BD", "hours_per_week": 6, "requires_lab": True},
            {"name": "Entornos de Desarrollo", "code": "ED", "hours_per_week": 4, "requires_lab": True},
            {"name": "Desarrollo Web", "code": "DW", "hours_per_week": 6, "requires_lab": True},
            # 38-41: DAW específicas
            {"name": "Desarrollo Web Cliente", "code": "DWC", "hours_per_week": 6, "requires_lab": True},
            {"name": "Despliegue de Apps", "code": "DA", "hours_per_week": 4, "requires_lab": True},
            {"name": "Diseño de Interfaces", "code": "DI", "hours_per_week": 4, "requires_lab": True},
            {"name": "Proyecto DAW", "code": "PDAW", "hours_per_week": 3, "requires_lab": True},
            # 42-45: DAM específicas
            {"name": "Desarrollo Multiplataforma", "code": "DM", "hours_per_week": 6, "requires_lab": True},
            {"name": "Acceso a Datos", "code": "AD", "hours_per_week": 5, "requires_lab": True},
            {"name": "Programación de Servicios", "code": "PS", "hours_per_week": 4, "requires_lab": True},
            {"name": "Proyecto DAM", "code": "PDAM", "hours_per_week": 3, "requires_lab": True},
            # 46-50: FPB Administrativo
            {"name": "Técnicas Administrativas Básicas", "code": "TAB", "hours_per_week": 6},
            {"name": "Archivo y Documentación", "code": "AYD", "hours_per_week": 4},
            {"name": "Ofimática Administrativa", "code": "OFA", "hours_per_week": 5, "requires_lab": True},
            {"name": "Matemáticas Aplicadas", "code": "MATA", "hours_per_week": 3},
            {"name": "Comunicación Empresarial", "code": "COM", "hours_per_week": 4},
            # 51-55: ADF (GS Admin)
            {"name": "Contabilidad", "code": "CON", "hours_per_week": 6, "requires_lab": True},
            {"name": "RRHH", "code": "RRHH", "hours_per_week": 5},
            {"name": "Gestión Financiera", "code": "GF", "hours_per_week": 5, "requires_lab": True},
            {"name": "Derecho Empresarial", "code": "DER", "hours_per_week": 4},
            {"name": "Ofimática Avanzada", "code": "OFAV", "hours_per_week": 5, "requires_lab": True},
            # 56-57: más ADF
            {"name": "Empresa", "code": "EMP", "hours_per_week": 3},
            {"name": "Proyecto ADF", "code": "PADF", "hours_per_week": 3},
            # 58-59: Transversales FP
            {"name": "FOL", "code": "FOL", "hours_per_week": 3},
            {"name": "Inglés Técnico", "code": "INGT", "hours_per_week": 2},
            # 60-64: GM Gestión Administrativa
            {"name": "Gestión Adm. Compra-Venta", "code": "GACV", "hours_per_week": 6, "requires_lab": True},
            {"name": "Contabilidad y Tesorería", "code": "CGT", "hours_per_week": 5, "requires_lab": True},
            {"name": "Comunicación Empresarial", "code": "COEM", "hours_per_week": 4},
            {"name": "Ofimática Administrativa", "code": "OFAAD", "hours_per_week": 5, "requires_lab": True},
            {"name": "Tratamiento Documental", "code": "TDOC", "hours_per_week": 4},
            # 65-72: ESO
            {"name": "Lengua Castellana", "code": "LENES", "hours_per_week": 5},
            {"name": "Matemáticas", "code": "MATES", "hours_per_week": 4},
            {"name": "Inglés", "code": "INGES", "hours_per_week": 3},
            {"name": "Valenciano", "code": "VAL", "hours_per_week": 3},
            {"name": "Biología y Geología", "code": "BG", "hours_per_week": 3},
            {"name": "Física y Química", "code": "FQ", "hours_per_week": 3},
            {"name": "Geografía e Historia", "code": "GH", "hours_per_week": 3},
            {"name": "Tutoría ESO", "code": "TUTES", "hours_per_week": 1},
        ]
        subjects = []
        for s in subjects_data:
            subjects.append(await subject_repo.create(s))
        print(f"Creados {len(subjects)} asignaturas (indices 0-{len(subjects)-1})")

        # ========== GRUPOS (22) ==========
        groups_data = [
            ("1º Bach Ciencias", "1BAC", 30, 1),
            ("2º Bach Ciencias", "2BAC", 28, 2),
            ("1º Bach Humanidades", "1BAH", 25, 1),
            ("2º Bach Humanidades", "2BAH", 22, 2),
            ("1º FPB Informática", "1FPBI", 18, 1),
            ("2º FPB Informática", "2FPBI", 15, 2),
            ("1º FPB Administrativo", "1FPBA", 18, 1),
            ("2º FPB Administrativo", "2FPBA", 15, 2),
            ("1º SMR", "1SMR", 22, 1),
            ("2º SMR", "2SMR", 20, 2),
            ("1º ADF", "1ADF", 22, 1),
            ("2º ADF", "2ADF", 20, 2),
            ("1º DAM", "1DAM", 24, 1),
            ("2º DAM", "2DAM", 22, 2),
            ("1º DAW", "1DAW", 24, 1),
            ("2º DAW", "2DAW", 22, 2),
            ("1º GM Administrativo", "1GAD", 22, 1),
            ("2º GM Administrativo", "2GAD", 20, 2),
            # ESO (morning)
            ("1º ESO", "1ESO", 30, 1),
            ("2º ESO", "2ESO", 30, 2),
            ("3º ESO", "3ESO", 30, 3),
            ("4º ESO", "4ESO", 30, 4),
        ]
        groups = []
        for name, code, size, year in groups_data:
            groups.append(await group_repo.create({
                "name": name, "code": code, "size": size, "year": year,
                "centre_id": centre_id,
            }))
        print(f"Creados {len(groups)} grupos (0-3 Bach, 4-17 FP, 18-21 ESO)")

        # ========== AULAS ==========
        rooms = []
        for i in range(1, 21):
            rooms.append(await room_repo.create({
                "name": f"Aula {i}", "code": f"A{i:02d}", "capacity": 30,
                "centre_id": centre_id,
            }))
        for i in range(1, 9):
            rooms.append(await room_repo.create({
                "name": f"Lab {i}", "code": f"L{i:02d}", "capacity": 25,
                "is_lab": True, "centre_id": centre_id,
            }))
        rooms.append(await room_repo.create({
            "name": "Salón Actos", "code": "SALON", "capacity": 200,
            "centre_id": centre_id,
        }))
        rooms.append(await room_repo.create({
            "name": "Biblioteca", "code": "BIBLIO", "capacity": 50,
            "centre_id": centre_id,
        }))
        print(f"Creados {len(rooms)} aulas")

        # ========== FRANJAS ==========
        days = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
        slot_idx = 1
        for day in days:
            for hour in range(8, 14):
                await timeslot_repo.create({
                    "day": day, "start_hour": hour, "start_minute": 0,
                    "end_hour": hour + 1, "end_minute": 0,
                    "slot_index": slot_idx,
                })
                slot_idx += 1
            for hour in range(15, 21):
                await timeslot_repo.create({
                    "day": day, "start_hour": hour, "start_minute": 0,
                    "end_hour": hour + 1, "end_minute": 0,
                    "slot_index": slot_idx,
                })
                slot_idx += 1
        print("Creadas 60 franjas (mañana ids 1-30, tarde ids 31-60)")

        # ========== LECCIONES (expandidas: cada hora = 1 lección) ==========
        lesson_specs = []  # (subject_idx, group_idx, hours_per_week, pool_name)

        def add(si, gi, hrs, pool=None):
            lesson_specs.append((si, gi, hrs, pool or subject_pool[si]))

        # ---- BACHILLERATO (grupos 0-3, mañana) ----
        # 1º Bach Ciencias (g0)
        for si, hrs in [(0, 4), (2, 3), (4, 4), (6, 4), (7, 4), (8, 3), (9, 3), (19, 2), (21, 1), (20, 1)]:
            add(si, 0, hrs)
        # 2º Bach Ciencias (g1)
        for si, hrs in [(1, 4), (3, 3), (5, 4), (6, 4), (7, 4), (10, 3), (11, 3), (21, 1), (20, 1)]:
            add(si, 1, hrs)
        # 1º Bach Humanidades (g2)
        for si, hrs in [(0, 4), (2, 3), (12, 4), (14, 4), (16, 4), (18, 3), (19, 2), (21, 1), (20, 1)]:
            add(si, 2, hrs)
        # 2º Bach Humanidades (g3)
        for si, hrs in [(1, 4), (3, 3), (13, 4), (15, 4), (17, 3), (10, 3), (11, 3), (21, 1), (20, 1)]:
            add(si, 3, hrs)

        # ---- FPB INFORMÁTICA (grupos 4-5, tarde) ----
        # 1º FPB Informática (g4)
        for si, hrs in [(23, 6), (24, 5), (25, 5), (27, 3), (58, 3), (22, 1)]:
            add(si, 4, hrs)
        # 2º FPB Informática (g5)
        for si, hrs in [(23, 6), (26, 5), (25, 5), (27, 3), (58, 3), (22, 1)]:
            add(si, 5, hrs)

        # ---- FPB ADMINISTRATIVO (grupos 6-7, tarde) ----
        # 1º FPB Administrativo (g6)
        for si, hrs in [(46, 6), (47, 4), (48, 5), (49, 3), (50, 4), (58, 3), (22, 1)]:
            add(si, 6, hrs)
        # 2º FPB Administrativo (g7)
        for si, hrs in [(46, 6), (47, 4), (48, 5), (49, 3), (50, 4), (58, 3)]:
            add(si, 7, hrs)

        # ---- SMR (grupos 8-9, tarde) ----
        # 1º SMR (g8)
        for si, hrs in [(28, 5), (29, 5), (30, 5), (31, 5), (58, 3), (59, 2), (22, 1)]:
            add(si, 8, hrs)
        # 2º SMR (g9)
        for si, hrs in [(28, 5), (30, 5), (32, 5), (31, 5), (58, 3), (59, 2)]:
            add(si, 9, hrs)

        # ---- ADF (grupos 10-11, tarde) ----
        # 1º ADF (g10)
        for si, hrs in [(51, 6), (52, 5), (53, 5), (54, 3), (55, 5), (58, 3), (59, 2), (22, 1)]:
            add(si, 10, hrs)
        # 2º ADF (g11)
        for si, hrs in [(51, 6), (52, 5), (53, 5), (55, 3), (56, 3), (57, 3), (58, 3), (59, 2)]:
            add(si, 11, hrs)

        # ---- DAM (grupos 12-13, tarde) ----
        # 1º DAM (g12)
        for si, hrs in [(33, 6), (34, 4), (35, 6), (36, 4), (58, 3), (59, 2), (22, 1)]:
            add(si, 12, hrs)
        # 2º DAM (g13)
        for si, hrs in [(42, 6), (43, 5), (44, 4), (45, 3), (35, 6), (58, 3), (59, 2)]:
            add(si, 13, hrs)

        # ---- DAW (grupos 14-15, tarde) ----
        # 1º DAW (g14)
        for si, hrs in [(33, 6), (34, 4), (35, 6), (37, 6), (58, 3), (59, 2), (22, 1)]:
            add(si, 14, hrs)
        # 2º DAW (g15)
        for si, hrs in [(38, 6), (39, 4), (40, 4), (41, 3), (37, 6), (58, 3), (59, 2)]:
            add(si, 15, hrs)

        # ---- GM ADMINISTRATIVO (grupos 16-17, tarde) ----
        # 1º GM Administrativo (g16)
        for si, hrs in [(60, 6), (61, 5), (62, 4), (63, 5), (64, 4), (58, 3), (59, 2), (22, 1)]:
            add(si, 16, hrs)
        # 2º GM Administrativo (g17)
        for si, hrs in [(60, 6), (61, 5), (62, 4), (63, 4), (64, 4), (58, 3)]:
            add(si, 17, hrs)

        # ---- ESO (grupos 18-21, mañana) ----
        # 1º ESO (g18): Lengua, Matemáticas, Inglés, Valenciano, Biología/Geol, Geografía/Hist, EF, Religión, Tutoría
        for si, hrs in [(65, 5), (66, 4), (67, 3), (68, 3), (69, 3), (71, 3), (19, 2), (20, 1), (72, 1)]:
            add(si, 18, hrs)
        # 2º ESO (g19): Lengua, Matemáticas, Inglés, Valenciano, Física/Química, Geografía/Hist, EF, Religión, Tutoría
        for si, hrs in [(65, 5), (66, 4), (67, 3), (68, 3), (70, 3), (71, 3), (19, 2), (20, 1), (72, 1)]:
            add(si, 19, hrs)
        # 3º ESO (g20): same as 1º
        for si, hrs in [(65, 5), (66, 4), (67, 3), (68, 3), (69, 3), (71, 3), (19, 2), (20, 1), (72, 1)]:
            add(si, 20, hrs)
        # 4º ESO (g21): same as 2º
        for si, hrs in [(65, 5), (66, 4), (67, 3), (68, 3), (70, 3), (71, 3), (19, 2), (20, 1), (72, 1)]:
            add(si, 21, hrs)

        # Create expanded lessons: each hour = one lesson row
        # Pick a teacher per hour, not per tuple, to avoid overloading any teacher
        lessons = []
        total_hours = 0
        for si, gi, hrs, pool_name in lesson_specs:
            total_hours += hrs
            for _ in range(hrs):
                prof = pick(pool_name)
                lessons.append(await lesson_repo.create({
                    "subject_id": subjects[si].id,
                    "teacher_id": prof.id,
                    "group_id": groups[gi].id,
                    "hours_per_week": 1,
                }))
        print(f"Creadas {len(lessons)} lecciones ({total_hours} horas lectivas totales)")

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

        # Soft: max hours per week (30 = max possible with 6 slots/day × 5 days)
        for t in teachers:
            await constraint_repo.create({
                "type": "max_hours",
                "data": json.dumps({"teacher_id": t.id, "max_hours": 30}),
                "is_hard": False, "weight": 1.0,
            })

        # Soft: daily balance (avoid too many hours on a single day)
        for t in teachers:
            await constraint_repo.create({
                "type": "daily_balance",
                "data": json.dumps({"teacher_id": t.id, "max_per_day": 5}),
                "is_hard": False, "weight": 2.0,
            })

        # Soft: at least 2 free days per teacher
        for t in teachers:
            await constraint_repo.create({
                "type": "min_free_days",
                "data": json.dumps({"teacher_id": t.id, "min_free_days": 2}),
                "is_hard": False, "weight": 5.0,
            })

        # Soft: no gaps between lessons for teachers
        for t in teachers:
            await constraint_repo.create({
                "type": "no_gaps",
                "data": json.dumps({"teacher_id": t.id}),
                "is_hard": False, "weight": 3.0,
            })

        # Availability: morning teachers (indices in morning_indices) → afternoon slots forbidden
        #               afternoon teachers → morning slots forbidden
        morning_slots = [d * 12 + i + 1 for d in range(5) for i in range(6)]
        afternoon_slots = [d * 12 + i + 7 for d in range(5) for i in range(6)]

        for i, t in enumerate(teachers):
            if i in morning_indices:
                forbidden = afternoon_slots
            else:
                forbidden = morning_slots
            await constraint_repo.create({
                "type": "teacher_availability",
                "data": json.dumps({"teacher_id": t.id, "forbidden_slots": forbidden}),
                "is_hard": True, "weight": 1.0,
            })

        await session.commit()
        print("=" * 60)
        print("SEED FICTICIO COMPLETADO!")
        print(f"  Profesores: {len(teachers)} ({len(morning_indices)} mañana, {len(afternoon_indices)} tarde)")
        print(f"  Asignaturas: {len(subjects)}")
        print(f"  Grupos: {len(groups)} (4 Bach, 14 FP, 4 ESO)")
        print(f"  Aulas: {len(rooms)}")
        print(f"  Franjas: 60 (30 mañana + 30 tarde)")
        print(f"  Lecciones: {len(lessons)} ({total_hours}h lectivas)")
        print("=" * 60)


if __name__ == "__main__":
    asyncio.run(seed())
