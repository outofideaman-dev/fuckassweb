from __future__ import annotations

import time

from flask import Blueprint, abort, redirect, render_template, request
from sqlalchemy import or_, select

from app.extensions import db
from app.models import Course, CourseVersion, Department, Lecturer

public_bp = Blueprint("public", __name__)


@public_bp.get("/")
def home_redirect():
    return redirect("/courses")


@public_bp.get("/courses")
def courses():
    mode = request.args.get("mode", "full", type=str).strip().lower()
    t0 = time.perf_counter()
    print(f"[COURSES] mode={mode} start")

    q = request.args.get("q", "", type=str).strip()
    department_code = request.args.get("department", "", type=str).strip()
    credits = request.args.get("credits", type=int)
    lecturer_id = request.args.get("lecturer", type=int)

    stmt = (
        select(
            Course.course_code,
            Course.name_vi,
            Course.name_en,
            Course.credits,
            Course.training_level,
            Department.name.label("department_name"),
        )
        .select_from(Course)
        .outerjoin(Department, Course.department_id == Department.id)
    )

    if lecturer_id is not None:
        stmt = (
            stmt.join(CourseVersion, CourseVersion.course_id == Course.id)
                .join(CourseVersion.lecturers)
                .filter(Lecturer.id == lecturer_id)
        )

    if department_code:
        stmt = stmt.filter(Department.code == department_code)

    if credits is not None:
        stmt = stmt.filter(Course.credits == credits)

    if q:
        like_term = f"%{q}%"
        stmt = stmt.filter(
            or_(
                Course.course_code.ilike(like_term),
                Course.name_vi.ilike(like_term),
                Course.name_en.ilike(like_term),
            )
        )

    rows = db.session.execute(stmt.order_by(Course.course_code.asc()).distinct()).all()
    course_rows = [
        {
            "course_code": row.course_code,
            "name_vi": row.name_vi,
            "name_en": row.name_en,
            "credits": row.credits,
            "training_level": row.training_level,
            "department_name": row.department_name,
        }
        for row in rows
    ]

    if mode == "raw":
        return f"COURSES RAW OK :: count={len(course_rows)}"

    dept_rows_raw = db.session.execute(
        select(Department.code, Department.name).order_by(Department.name.asc())
    ).all()
    department_rows = [{"code": row.code, "name": row.name} for row in dept_rows_raw]

    response = render_template(
        "public/courses.html",
        title="Tra cứu học phần",
        course_rows=course_rows,
        department_rows=department_rows,
        filters={
            "q": q,
            "department": department_code,
            "credits": credits,
            "lecturer": lecturer_id,
        },
    )
    print(f"[COURSES] total {time.perf_counter() - t0:.4f}s")
    return response


@public_bp.get("/courses/<string:course_code>")
def course_detail(course_code: str):
    t0 = time.perf_counter()
    row = db.session.execute(
        select(
            Course.id,
            Course.course_code,
            Course.name_vi,
            Course.name_en,
            Course.description,
            Course.main_content,
            Course.credits,
            Course.training_level,
            Course.class_hours,
            Course.practice_hours,
            Course.self_study_hours,
            Department.name.label("department_name"),
            CourseVersion.version_name,
            CourseVersion.adjusted_time,
        )
        .select_from(Course)
        .outerjoin(Department, Course.department_id == Department.id)
        .outerjoin(CourseVersion, (CourseVersion.course_id == Course.id) & (CourseVersion.is_current == True))
        .filter(Course.course_code == course_code)
    ).first()
    print(f"[DETAIL-SHELL] query done in {time.perf_counter() - t0:.4f}s")

    if row is None:
        abort(404)

    course = {
        "id": row.id,
        "course_code": row.course_code,
        "name_vi": row.name_vi,
        "name_en": row.name_en,
        "description": row.description,
        "main_content": row.main_content,
        "credits": row.credits,
        "training_level": row.training_level,
        "class_hours": row.class_hours,
        "practice_hours": row.practice_hours,
        "self_study_hours": row.self_study_hours,
        "department_name": row.department_name,
        "version_name": row.version_name,
        "adjusted_time": row.adjusted_time,
    }

    return render_template(
        "public/course_detail.html",
        title=f"{course['course_code']} - {course['name_vi']}",
        course=course,
    )
