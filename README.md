# TimetableForge ⚡

**Generador inteligente de horarios escolares mediante optimización CP-SAT.**

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-14-000000?logo=next.js&logoColor=white)](https://nextjs.org)
[![OR-Tools](https://img.shields.io/badge/OR--Tools-CP--SAT-EA4335?logo=google&logoColor=white)](https://developers.google.com/optimization)

TimetableForge es un planificador de horarios académicos completo que utiliza **Google OR-Tools CP-SAT** para generar horarios óptimos respetando restricciones complejas. Diseñado para institutos españoles (ESO, Bachillerato, Ciclos Formativos), pero adaptable a cualquier centro educativo.

---

## ✨ Características

- **🧠 Solver CP-SAT** — Motor de optimización basado en restricciones con Google OR-Tools. Soporta restricciones *hard* (obligatorias) y *soft* (preferencias ponderadas). Escala a cientos de profesores y miles de horas lectivas.
- **📊 Dashboard web** — Interfaz moderna con Next.js 14, Tailwind CSS y ag-Grid. Gestiona profesores, grupos, asignaturas, aulas y horarios sin escribir código.
- **🤖 Asistente IA** — Integración con Ollama (LLM local) para crear restricciones en lenguaje natural y analizar conflictos. Sin depender de APIs externas.
- **📄 Exportación profesional** — Genera horarios en PDF (con colores institucionales, cabeceras, diseño A3 apaisado) y XLSX para edición en Excel.
- **🔐 Autenticación JWT** — Sistema de login seguro con tokens JWT y contraseñas hasheadas con bcrypt.
- **🐳 Docker Compose** — Entorno completo listo para desplegar con un solo comando: PostgreSQL, backend, frontend y Ollama.

---

## 🚀 Quick Start

```bash
# 1. Clonar el repositorio
git clone https://github.com/tuusuario/timetableforge.git
cd timetableforge

# 2. Iniciar PostgreSQL (solo la base de datos)
docker compose up -d db

# 3. Preparar el backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 4. Sembrar datos de prueba y generar horario
python -m app.seed_ficticio
python -m app.generate_and_export
```

Los PDFs generados aparecerán en la raíz del proyecto.

### Con Docker completo

```bash
docker compose up -d
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# Docs API: http://localhost:8000/docs
```

---

## 🏗️ Arquitectura

```
timetableforge/
├── backend/                    # API Python / FastAPI
│   ├── app/
│   │   ├── api/               # Rutas REST (CRUD + generación + exportación)
│   │   ├── auth/              # JWT, dependencias de autenticación
│   │   ├── constraints/       # Sistema de restricciones hard/soft
│   │   ├── core/              # Configuración, base de datos
│   │   ├── domain/            # Entidades de dominio (dataclasses)
│   │   ├── models/            # Modelos SQLAlchemy (ORM)
│   │   ├── repositories/      # Capa de acceso a datos
│   │   ├── schemas/           # Schemas Pydantic (validación)
│   │   ├── services/          # Lógica de negocio, exportación PDF/XLSX
│   │   ├── solver/            # Integración con OR-Tools CP-SAT
│   │   └── ai/                # Cliente Ollama (asistente IA)
│   └── alembic/               # Migraciones de base de datos
├── frontend/                   # Aplicación Next.js 14
│   └── src/
│       ├── app/               # Páginas y layout
│       ├── components/        # Componentes React reutilizables
│       ├── lib/               # Cliente API
│       └── types/             # Tipos TypeScript
├── docker-compose.yml         # Orquestación completa
└── README.md
```

---

## 🧠 Sistema de Restricciones

### Hard Constraints (obligatorias)
- Un profesor no puede estar en dos sitios a la vez
- Un aula no puede albergar dos clases simultáneas
- Cada lección debe tener un profesor, aula y franja asignados
- La capacidad del aula debe ser suficiente para el grupo

### Soft Constraints (optimizables con pesos)
| Restricción | Peso | Descripción |
|---|---|---|
| `NoGaps` | 3.0 | Evita horas libres entre clases para profesores |
| `MaxHours` | 10.0 | Límite semanal de horas por profesor (30h) |
| `MinFreeDays` | 5.0 | Mínimo 2 días libres por profesor |
| `DailyBalance` | 3.0 | Reparto equilibrado de horas entre días |
| `TeacherPreference` | 2.0 | Preferencias de franja horaria del profesor |

---

## 🔧 API REST

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/v1/auth/login` | Iniciar sesión |
| `GET` | `/api/v1/teachers` | Listar profesores |
| `POST` | `/api/v1/teachers` | Crear profesor |
| `GET` | `/api/v1/groups` | Listar grupos |
| `POST` | `/api/v1/schedules/generate` | Generar horario |
| `GET` | `/api/v1/schedules/{id}/export/pdf` | Exportar PDF |
| `GET` | `/api/v1/schedules/{id}/export/xlsx` | Exportar XLSX |

Documentación interactiva en `/docs` (Swagger UI).

---

## 🧪 Datos de Ejemplo

El script `seed_ficticio.py` genera datos ficticios realistas:

| Tipo | Cantidad |
|---|---|
| Profesores | 31 (16 turno mañana, 15 tarde) |
| Grupos | 22 (4 Bach + 14 FP + 4 ESO) |
| Asignaturas | 73 |
| Aulas | 30 |
| Lecciones | 583 horas lectivas |

---

## 🛠️ Stack Tecnológico

### Backend
- **Python 3.12+** / **FastAPI** — API asíncrona de alto rendimiento
- **SQLAlchemy 2.0** + **asyncpg** — ORM asíncrono con PostgreSQL
- **Google OR-Tools** — Solver CP-SAT para optimización combinatoria
- **ReportLab** / **openpyxl** — Generación de PDF y Excel
- **Alembic** — Migraciones de base de datos
- **Ollama** — LLM local para asistencia IA

### Frontend
- **Next.js 14** (App Router) — Framework React con renderizado híbrido
- **TypeScript** — Tipado estático
- **Tailwind CSS 3** — Estilos utilitarios
- **ag-Grid** — Tablas de datos interactivas
- **Lucide React** — Iconos

---

## 🤝 Contribuir

Las contribuciones son bienvenidas. Por favor, lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de empezar.

1. Fork del repositorio
2. Crea una rama: `git checkout -b feature/mi-feature`
3. Haz tus cambios
4. Ejecuta los tests: `pytest`
5. Envía un PR

---

## 📄 Licencia

TimetableForge es software libre bajo licencia **GNU General Public License v3.0**.  
Consulta el archivo [LICENSE](LICENSE) para más detalles.

---

<p align="center">
  Hecho con ❤️ para la comunidad educativa · 
  <a href="https://github.com/tuusuario/timetableforge">GitHub</a>
</p>
