from __future__ import annotations

from typing import Any

from sqlalchemy import or_
from sqlalchemy.orm import selectinload

from app.models import Course, CourseVersion, Department, Lecturer


def get_courses(
    *,
    q: str = "",
    department_code: str = "",
    credits: int | None = None,
    lecturer_id: int | None = None,
) -> list[Course]:
    query = Course.query.options(
        selectinload(Course.versions),
        selectinload(Course.department),
    )

    if department_code:
        query = query.join(Department).filter(Department.code == department_code)

    if credits is not None:
        query = query.filter(Course.credits == credits)

    if lecturer_id is not None:
        query = query.join(Course.versions).join("lecturers").filter(Lecturer.id == lecturer_id)

    if q:
        like_term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Course.course_code.ilike(like_term),
                Course.name_vi.ilike(like_term),
                Course.name_en.ilike(like_term),
            )
        )

    return query.order_by(Course.course_code.asc()).distinct().all()


def get_course_shell_by_code(course_code: str) -> Course | None:
    return (
        Course.query.options(
            selectinload(Course.department),
            selectinload(Course.versions),
            selectinload(Course.prerequisites),
        )
        .filter_by(course_code=course_code)
        .first()
    )


def get_course_by_code(course_code: str) -> Course | None:
    return (
        Course.query.options(
            selectinload(Course.department),
            selectinload(Course.prerequisites),
            selectinload(Course.versions).selectinload(CourseVersion.lecturers),
            selectinload(Course.versions).selectinload(CourseVersion.resources),
            selectinload(Course.versions).selectinload(CourseVersion.goals),
            selectinload(Course.versions).selectinload(CourseVersion.outcomes),
            selectinload(Course.versions).selectinload(CourseVersion.assessments),
            selectinload(Course.versions).selectinload(CourseVersion.lesson_plans),
        )
        .filter_by(course_code=course_code)
        .first()
    )


def get_course_for_admin(course_id: int) -> Course | None:
    return (
        Course.query.options(
            selectinload(Course.department),
            selectinload(Course.versions),
        )
        .filter_by(id=course_id)
        .first()
    )


def get_current_version(course: Course | None):
    if course is None:
        return None
    return course.current_version


def get_course_filters(
    *, q: str = "", department: str = "", credits: int | None = None, lecturer: int | None = None
) -> dict[str, Any]:
    return {
        "q": q.strip(),
        "department": department.strip(),
        "credits": credits,
        "lecturer": lecturer,
    }


def _split_lines(value: str | None) -> list[str]:
    if not value:
        return []
    return [line.strip() for line in str(value).replace("\r", "").split("\n") if line.strip()]


def build_course_detail_payload(course: Course) -> dict[str, Any]:
    current_version = course.current_version
    lecturers = list(current_version.lecturers) if current_version else []
    resources = list(current_version.resources) if current_version else []
    goals = list(getattr(current_version, "goals", []) or []) if current_version else []
    outcomes = list(getattr(current_version, "outcomes", []) or []) if current_version else []
    assessments = list(getattr(current_version, "assessments", []) or []) if current_version else []
    lesson_plans = list(getattr(current_version, "lesson_plans", []) or []) if current_version else []

    total_hours = int(course.class_hours or 0) + int(course.practice_hours or 0) + int(course.self_study_hours or 0)

    return {
        "ok": True,
        "overview": {
            "class_hours": course.class_hours,
            "practice_hours": course.practice_hours,
            "self_study_hours": course.self_study_hours,
            "total_hours": total_hours,
            "regulations": course.regulations,
            "version_name": getattr(current_version, "version_name", None) if current_version else None,
            "adjusted_time": getattr(current_version, "adjusted_time", None) if current_version else None,
            "decision_note": getattr(current_version, "decision_note", None) if current_version else None,
            "prerequisites": [
                {
                    "course_code": item.course_code,
                    "name_vi": item.name_vi,
                }
                for item in (course.prerequisites or [])
            ],
        },
        "lecturers": [
            {"full_name": item.full_name, "email": item.email}
            for item in lecturers
        ],
        "main_content": course.main_content or "",
        "resources": [
            {
                "resource_type": item.resource_type,
                "title": item.title,
                "content": item.content,
                "link": item.link,
            }
            for item in resources
        ],
        "goals": [
            {
                "goal_code": item.goal_code,
                "description": item.description,
                "program_outcome": item.program_outcome,
            }
            for item in goals
        ],
        "outcomes": [
            {
                "clo_code": item.clo_code,
                "description": item.description,
                "level": item.level,
                "goal_code": item.goal_code,
            }
            for item in outcomes
        ],
        "assessments": [
            {
                "assessment_type": item.assessment_type,
                "content": item.content,
                "schedule": item.schedule,
                "weight": item.weight,
                "clos": item.clos,
            }
            for item in assessments
        ],
        "lesson_plans": [
            {
                "week_no": item.week_no,
                "title": item.title,
                "content": item.content,
                "teaching_activity": item.teaching_activity,
                "assessment": item.assessment,
                "clos": item.clos,
            }
            for item in lesson_plans
        ],
    }
