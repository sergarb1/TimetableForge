from fastapi import APIRouter

from app.api.routes import ai, auth, centres, constraints, exports, groups, lessons, rooms, schedules, subjects, teachers, timeslots

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(teachers.router, prefix="/teachers", tags=["teachers"])
api_router.include_router(subjects.router, prefix="/subjects", tags=["subjects"])
api_router.include_router(groups.router, prefix="/groups", tags=["groups"])
api_router.include_router(rooms.router, prefix="/rooms", tags=["rooms"])
api_router.include_router(timeslots.router, prefix="/timeslots", tags=["timeslots"])
api_router.include_router(lessons.router, prefix="/lessons", tags=["lessons"])
api_router.include_router(constraints.router, prefix="/constraints", tags=["constraints"])
api_router.include_router(schedules.router, prefix="/schedules", tags=["schedules"])
api_router.include_router(ai.router, prefix="/ai", tags=["ai"])
api_router.include_router(centres.router, prefix="/centres", tags=["centres"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(exports.router, prefix="/export", tags=["export"])
