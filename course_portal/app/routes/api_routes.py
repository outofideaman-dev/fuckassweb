from __future__ import annotations

import time

from flask import Blueprint, jsonify
from sqlalchemy import select

from app.extensions import db
from app.models import (
    Course,
    CourseAssessment,
    CourseGoal,
    CourseOutcome,
    CourseResource,
    CourseVersion,
    Department,
    Lecturer,
    LessonPlan,
)
from app.services.search_service import get_course_search_index, get_course_suggestions, normalize_keyword
from flask import request

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _get_course_and_version_ids(course_code: str):
    row = db.session.execute(
        select(Course.id, CourseVersion.id.label("version_id"))
        .select_from(Course)
        .outerjoin(CourseVersion, (CourseVersion.course_id == Course.id) & (CourseVersion.is_current == True))
        .filter(Course.course_code == course_code)
    ).first()
    if row is None:
        return None, None
    return row.id, row.version_id


@api_bp.get("/courses/search-index")
def course_search_index():
    return jsonify(get_course_search_index())


@api_bp.get("/courses/suggest")
def course_suggest():
    keyword = normalize_keyword(request.args.get("q", type=str, default=""))
    limit = min(request.args.get("limit", default=8, type=int), 20)
    if not keyword:
        return jsonify([])
    return jsonify(get_course_suggestions(keyword, limit=limit))


@api_bp.get("/courses/<string:course_code>/overview")
def course_detail_overview(course_code: str):
    t0 = time.perf_counter()
    row = db.session.execute(
        select(
            Course.class_hours,
            Course.practice_hours,
            Course.self_study_hours,
            Course.regulations,
            CourseVersion.version_name,
            CourseVersion.adjusted_time,
            CourseVersion.decision_note,
        )
        .select_from(Course)
        .outerjoin(CourseVersion, (CourseVersion.course_id == Course.id) & (CourseVersion.is_current == True))
        .filter(Course.course_code == course_code)
    ).first()
    if row is None:
        return jsonify({"ok": False, "error": "Course not found"}), 404

    prereq_rows = db.session.execute(
        select(Course.course_code, Course.name_vi)
        .select_from(Course)
        .join(
            db.metadata.tables["course_prerequisites"],
            Course.id == db.metadata.tables["course_prerequisites"].c.prerequisite_course_id,
        )
        .join(
            db.metadata.tables["courses"].alias("main_course"),
            db.metadata.tables["course_prerequisites"].c.course_id == db.metadata.tables["main_course"].c.id,
        )
        .where(db.metadata.tables["main_course"].c.course_code == course_code)
    ).all()

    print(f"[API-DETAIL] overview {course_code} in {time.perf_counter()-t0:.4f}s")
    return jsonify({
        "ok": True,
        "class_hours": row.class_hours,
        "practice_hours": row.practice_hours,
        "self_study_hours": row.self_study_hours,
        "regulations": row.regulations,
        "version_name": row.version_name,
        "adjusted_time": row.adjusted_time,
        "decision_note": row.decision_note,
        "prerequisites": [{"course_code": r.course_code, "name_vi": r.name_vi} for r in prereq_rows],
    })


@api_bp.get("/courses/<string:course_code>/lecturers")
def course_detail_lecturers(course_code: str):
    t0 = time.perf_counter()
    _, version_id = _get_course_and_version_ids(course_code)
    if version_id is None:
        return jsonify({"ok": False, "items": []})

    rows = db.session.execute(
        select(Lecturer.full_name, Lecturer.email)
        .select_from(Lecturer)
        .join(db.metadata.tables["course_lecturers"], Lecturer.id == db.metadata.tables["course_lecturers"].c.lecturer_id)
        .where(db.metadata.tables["course_lecturers"].c.course_version_id == version_id)
        .order_by(Lecturer.full_name.asc())
    ).all()
    print(f"[API-DETAIL] lecturers {course_code} in {time.perf_counter()-t0:.4f}s")
    return jsonify({"ok": True, "items": [{"full_name": r.full_name, "email": r.email} for r in rows]})


@api_bp.get("/courses/<string:course_code>/resources")
def course_detail_resources(course_code: str):
    t0 = time.perf_counter()
    _, version_id = _get_course_and_version_ids(course_code)
    if version_id is None:
        return jsonify({"ok": False, "items": []})

    rows = db.session.execute(
        select(CourseResource.resource_type, CourseResource.title, CourseResource.content, CourseResource.link)
        .where(CourseResource.course_version_id == version_id)
        .order_by(CourseResource.sort_order.asc(), CourseResource.id.asc())
    ).all()
    print(f"[API-DETAIL] resources {course_code} in {time.perf_counter()-t0:.4f}s")
    return jsonify({"ok": True, "items": [
        {"resource_type": r.resource_type, "title": r.title, "content": r.content, "link": r.link}
        for r in rows
    ]})


@api_bp.get("/courses/<string:course_code>/goals")
def course_detail_goals(course_code: str):
    t0 = time.perf_counter()
    _, version_id = _get_course_and_version_ids(course_code)
    if version_id is None:
        return jsonify({"ok": False, "items": []})

    rows = db.session.execute(
        select(CourseGoal.goal_code, CourseGoal.description, CourseGoal.program_outcome)
        .where(CourseGoal.course_version_id == version_id)
        .order_by(CourseGoal.sort_order.asc(), CourseGoal.id.asc())
    ).all()
    print(f"[API-DETAIL] goals {course_code} in {time.perf_counter()-t0:.4f}s")
    return jsonify({"ok": True, "items": [
        {"goal_code": r.goal_code, "description": r.description, "program_outcome": r.program_outcome}
        for r in rows
    ]})


@api_bp.get("/courses/<string:course_code>/outcomes")
def course_detail_outcomes(course_code: str):
    t0 = time.perf_counter()
    _, version_id = _get_course_and_version_ids(course_code)
    if version_id is None:
        return jsonify({"ok": False, "items": []})

    rows = db.session.execute(
        select(CourseOutcome.clo_code, CourseOutcome.description, CourseOutcome.level, CourseOutcome.goal_code)
        .where(CourseOutcome.course_version_id == version_id)
        .order_by(CourseOutcome.sort_order.asc(), CourseOutcome.id.asc())
    ).all()
    print(f"[API-DETAIL] outcomes {course_code} in {time.perf_counter()-t0:.4f}s")
    return jsonify({"ok": True, "items": [
        {"clo_code": r.clo_code, "description": r.description, "level": r.level, "goal_code": r.goal_code}
        for r in rows
    ]})


@api_bp.get("/courses/<string:course_code>/assessments")
def course_detail_assessments(course_code: str):
    t0 = time.perf_counter()
    _, version_id = _get_course_and_version_ids(course_code)
    if version_id is None:
        return jsonify({"ok": False, "items": []})

    rows = db.session.execute(
        select(CourseAssessment.assessment_type, CourseAssessment.content, CourseAssessment.schedule, CourseAssessment.weight, CourseAssessment.clos)
        .where(CourseAssessment.course_version_id == version_id)
        .order_by(CourseAssessment.sort_order.asc(), CourseAssessment.id.asc())
    ).all()
    print(f"[API-DETAIL] assessments {course_code} in {time.perf_counter()-t0:.4f}s")
    return jsonify({"ok": True, "items": [
        {"assessment_type": r.assessment_type, "content": r.content, "schedule": r.schedule, "weight": r.weight, "clos": r.clos}
        for r in rows
    ]})


@api_bp.get("/courses/<string:course_code>/lesson-plans")
def course_detail_lesson_plans(course_code: str):
    t0 = time.perf_counter()
    _, version_id = _get_course_and_version_ids(course_code)
    if version_id is None:
        return jsonify({"ok": False, "items": []})

    rows = db.session.execute(
        select(LessonPlan.week_no, LessonPlan.title, LessonPlan.content, LessonPlan.teaching_activity, LessonPlan.assessment, LessonPlan.clos)
        .where(LessonPlan.course_version_id == version_id)
        .order_by(LessonPlan.sort_order.asc(), LessonPlan.week_no.asc(), LessonPlan.id.asc())
    ).all()
    print(f"[API-DETAIL] lesson-plans {course_code} in {time.perf_counter()-t0:.4f}s")
    return jsonify({"ok": True, "items": [
        {
            "week_no": r.week_no,
            "title": r.title,
            "content": r.content,
            "teaching_activity": r.teaching_activity,
            "assessment": r.assessment,
            "clos": r.clos,
        }
        for r in rows
    ]})
