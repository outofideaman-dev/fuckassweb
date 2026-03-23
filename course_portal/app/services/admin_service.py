
from __future__ import annotations

import json
from typing import Any, Iterable

from sqlalchemy import or_
from sqlalchemy.orm import selectinload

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
try:
    from app.services.search_service import invalidate_course_search_index_cache
except Exception:  # pragma: no cover
    def invalidate_course_search_index_cache() -> None:
        return None

FIXED_REGULATION_TITLES = [
    "10.1. Quy định về điều kiện thi kết thúc học phần",
    "10.2. Quy định về tham dự lớp học",
    "10.3. Quy định về hành vi trong lớp học",
]

def _clean_text(value: Any) -> str | None:
    text = str(value or "").strip()
    return text or None

def _clean_email(value: Any) -> str | None:
    text = str(value or "").strip().lower()
    return text or None

def _clean_int(value: Any, *, default: int | None = None) -> int | None:
    raw = str(value or "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except (TypeError, ValueError):
        return default

def _as_int_set(values: Iterable[Any]) -> list[int]:
    result: list[int] = []
    for value in values:
        try:
            number = int(value)
        except (TypeError, ValueError):
            continue
        if number not in result:
            result.append(number)
    return result

def _getlist(form: Any, *keys: str) -> list[str]:
    for key in keys:
        values = form.getlist(key)
        if values:
            return values
    return []

def _replace_collection(parent: Any, attr_name: str, rows: list[Any]) -> None:
    collection = getattr(parent, attr_name)
    collection.clear()
    collection.extend(rows)

def _normalize_dash_lines(value: Any) -> list[str]:
    lines = []
    for raw in str(value or "").replace("\r\n", "\n").split("\n"):
        cleaned = raw.strip()
        if not cleaned:
            continue
        if cleaned.startswith("- "):
            cleaned = cleaned[2:].strip()
        elif cleaned.startswith("-"):
            cleaned = cleaned[1:].strip()
        lines.append(cleaned)
    return lines

def _loads_json(value: Any) -> Any | None:
    text = str(value or "").strip()
    if not text or text[:1] not in "[{":
        return None
    try:
        return json.loads(text)
    except Exception:
        return None

def _parse_main_content(value: Any) -> list[str]:
    payload = _loads_json(value)
    if isinstance(payload, dict):
        items = payload.get("items")
        if isinstance(items, list):
            return [str(item).strip() for item in items if str(item).strip()]
    if isinstance(payload, list):
        return [str(item).strip() for item in payload if str(item).strip()]
    return _normalize_dash_lines(value)

def _parse_regulations(value: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    payload = _loads_json(value)
    fixed_sections = [{"title": title, "items": []} for title in FIXED_REGULATION_TITLES]
    extra_sections: list[dict[str, Any]] = []
    if isinstance(payload, dict):
        fixed = payload.get("fixed") or []
        extras = payload.get("extras") or []
        for index, title in enumerate(FIXED_REGULATION_TITLES):
            if index < len(fixed) and isinstance(fixed[index], dict):
                items = fixed[index].get("items")
                if isinstance(items, list):
                    fixed_sections[index]["items"] = [str(item).strip() for item in items if str(item).strip()]
                else:
                    fixed_sections[index]["items"] = _normalize_dash_lines(fixed[index].get("content"))
        for item in extras:
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "").strip()
            items = item.get("items")
            if title:
                extra_sections.append({
                    "title": title,
                    "items": [str(x).strip() for x in items if str(x).strip()] if isinstance(items, list) else _normalize_dash_lines(item.get("content")),
                })
        return fixed_sections, extra_sections
    fallback_items = _normalize_dash_lines(value)
    if fallback_items:
        fixed_sections[0]["items"] = fallback_items
    return fixed_sections, extra_sections

def build_course_form_seed(course: Course | None) -> dict[str, Any]:
    fixed_sections, extra_sections = _parse_regulations(course.regulations if course else None)
    return {
        "main_content_items": _parse_main_content(course.main_content if course else None) or [""],
        "regulation_fixed": [{"title": section["title"], "content_text": "\n".join(section["items"])} for section in fixed_sections],
        "regulation_extras": [{"title": section["title"], "content_text": "\n".join(section["items"])} for section in extra_sections] or [{"title": "", "content_text": ""}],
    }

def get_dashboard_data() -> dict[str, object]:
    return {
        "stats": {"courses": Course.query.count(), "lecturers": Lecturer.query.count(), "departments": Department.query.count()},
        "recent_courses": Course.query.order_by(Course.updated_at.desc()).limit(10).all(),
    }

def list_departments(query_text: str = "") -> list[Department]:
    query = Department.query
    if query_text:
        like_term = f"%{query_text.strip()}%"
        query = query.filter(or_(Department.code.ilike(like_term), Department.name.ilike(like_term), Department.address.ilike(like_term)))
    return query.order_by(Department.name.asc()).all()

def list_lecturers(query_text: str = "") -> list[Lecturer]:
    query = Lecturer.query.outerjoin(Department)
    if query_text:
        like_term = f"%{query_text.strip()}%"
        query = query.filter(or_(Lecturer.full_name.ilike(like_term), Lecturer.email.ilike(like_term), Department.name.ilike(like_term)))
    return query.order_by(Lecturer.full_name.asc()).all()

def search_courses_for_admin(query_text: str = "") -> list[Course]:
    query = Course.query.options(selectinload(Course.department), selectinload(Course.versions))
    if query_text:
        like_term = f"%{query_text.strip()}%"
        query = query.filter(or_(Course.course_code.ilike(like_term), Course.name_vi.ilike(like_term)))
    return query.order_by(Course.course_code.asc()).all()

def get_department(department_id: int) -> Department | None:
    return db.session.get(Department, department_id)

def get_lecturer(lecturer_id: int) -> Lecturer | None:
    return db.session.get(Lecturer, lecturer_id)

def get_course_for_edit(course_id: int) -> Course | None:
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
        .filter(Course.id == course_id)
        .first()
    )

def get_course_form_options(*, exclude_course_id: int | None = None) -> dict[str, object]:
    prerequisite_query = Course.query.options(selectinload(Course.department)).order_by(Course.course_code.asc())
    if exclude_course_id is not None:
        prerequisite_query = prerequisite_query.filter(Course.id != exclude_course_id)
    return {
        "departments": Department.query.order_by(Department.name.asc()).all(),
        "lecturers": Lecturer.query.options(selectinload(Lecturer.department)).order_by(Lecturer.full_name.asc()).all(),
        "prerequisite_courses": prerequisite_query.all(),
    }

def get_lecturer_form_options() -> dict[str, object]:
    return {"departments": Department.query.order_by(Department.name.asc()).all()}

def create_department(*, code: str, name: str, address: str | None = None, description: str | None = None) -> Department:
    department = Department(code=(code or "").strip().upper(), name=(name or "").strip(), address=_clean_text(address), description=_clean_text(description))
    db.session.add(department)
    db.session.commit()
    invalidate_course_search_index_cache()
    return department

def update_department(department: Department, *, code: str, name: str, address: str | None = None, description: str | None = None) -> Department:
    department.code = (code or "").strip().upper()
    department.name = (name or "").strip()
    department.address = _clean_text(address)
    department.description = _clean_text(description)
    db.session.commit()
    invalidate_course_search_index_cache()
    return department

def create_department_from_form(form: Any) -> Department:
    return create_department(code=form.get("code"), name=form.get("name"), address=form.get("address"), description=form.get("description"))

def update_department_from_form(department: Department, form: Any) -> Department:
    return update_department(department, code=form.get("code"), name=form.get("name"), address=form.get("address"), description=form.get("description"))

def delete_department(department: Department) -> tuple[bool, str]:
    if department.lecturers:
        return False, "Không thể xóa khoa/viện vì vẫn còn giảng viên đang được gán vào đây."
    if department.courses:
        return False, "Không thể xóa khoa/viện vì vẫn còn học phần đang thuộc khoa/viện này."
    db.session.delete(department)
    db.session.commit()
    invalidate_course_search_index_cache()
    return True, "Đã xóa khoa/viện."

def create_lecturer(*, full_name: str, email: str | None = None, department_id: int | None = None) -> Lecturer:
    lecturer = Lecturer(full_name=(full_name or "").strip(), email=_clean_email(email), department_id=department_id)
    db.session.add(lecturer)
    db.session.commit()
    return lecturer

def update_lecturer(lecturer: Lecturer, *, full_name: str, email: str | None = None, department_id: int | None = None) -> Lecturer:
    lecturer.full_name = (full_name or "").strip()
    lecturer.email = _clean_email(email)
    lecturer.department_id = department_id
    db.session.commit()
    return lecturer

def create_lecturer_from_form(form: Any) -> Lecturer:
    return create_lecturer(full_name=form.get("full_name"), email=form.get("email"), department_id=_clean_int(form.get("department_id")))

def update_lecturer_from_form(lecturer: Lecturer, form: Any) -> Lecturer:
    return update_lecturer(lecturer, full_name=form.get("full_name"), email=form.get("email"), department_id=_clean_int(form.get("department_id")))

def delete_lecturer(lecturer: Lecturer) -> tuple[bool, str]:
    if lecturer.course_versions:
        return False, "Không thể xóa giảng viên vì giảng viên này đang được gán vào học phần."
    db.session.delete(lecturer)
    db.session.commit()
    return True, "Đã xóa giảng viên."

def _ensure_current_version(course: Course) -> CourseVersion:
    version = course.current_version
    if version is None:
        version = CourseVersion(course=course, version_name="1.0", is_current=True)
        course.versions.append(version)
    for item in course.versions:
        item.is_current = item is version
    return version

def _serialize_main_content(form: Any) -> str | None:
    items = [_clean_text(item) for item in _getlist(form, "main_content_item", "main_content_item[]")]
    cleaned = [item for item in items if item]
    if not cleaned:
        return None
    return json.dumps({"items": cleaned}, ensure_ascii=False)

def _serialize_regulations(form: Any) -> str | None:
    fixed_contents = _getlist(form, "regulation_fixed_content", "regulation_fixed_content[]")
    fixed = []
    for index, title in enumerate(FIXED_REGULATION_TITLES):
        content_text = fixed_contents[index] if index < len(fixed_contents) else ""
        fixed.append({"title": title, "items": _normalize_dash_lines(content_text)})
    extra_titles = _getlist(form, "regulation_extra_title", "regulation_extra_title[]")
    extra_contents = _getlist(form, "regulation_extra_content", "regulation_extra_content[]")
    extras = []
    max_count = max(len(extra_titles), len(extra_contents), 0)
    for index in range(max_count):
        title = _clean_text(extra_titles[index] if index < len(extra_titles) else None)
        content_text = extra_contents[index] if index < len(extra_contents) else ""
        items = _normalize_dash_lines(content_text)
        if title:
            extras.append({"title": title, "items": items})
    if not any(section["items"] for section in fixed) and not extras:
        return None
    return json.dumps({"fixed": fixed, "extras": extras}, ensure_ascii=False)

def _sync_course_relations(course: Course, version: CourseVersion, form: Any) -> None:
    lecturer_ids = _as_int_set(_getlist(form, "lecturer_ids", "lecturer_ids[]"))
    version.lecturers = Lecturer.query.filter(Lecturer.id.in_(lecturer_ids)).all() if lecturer_ids else []
    prerequisite_ids = [pid for pid in _as_int_set(_getlist(form, "prerequisite_ids", "prerequisite_ids[]")) if pid != course.id]
    course.prerequisites = Course.query.filter(Course.id.in_(prerequisite_ids)).all() if prerequisite_ids else []

    resource_types = _getlist(form, "resource_type", "resource_type[]")
    resource_titles = _getlist(form, "resource_title", "resource_title[]")
    resource_links = _getlist(form, "resource_link", "resource_link[]")
    resource_contents = _getlist(form, "resource_content", "resource_content[]")
    max_resources = max(len(resource_types), len(resource_titles), len(resource_links), len(resource_contents), 0)
    resources: list[CourseResource] = []
    for i in range(max_resources):
        resource_type = _clean_text(resource_types[i] if i < len(resource_types) else None)
        title = _clean_text(resource_titles[i] if i < len(resource_titles) else None)
        link = _clean_text(resource_links[i] if i < len(resource_links) else None)
        content = _clean_text(resource_contents[i] if i < len(resource_contents) else None)
        if resource_type or title or link or content:
            resources.append(CourseResource(resource_type=resource_type or "other", title=title, link=link, content=content))
    _replace_collection(version, "resources", resources)

    goal_codes = _getlist(form, "goal_code", "goal_code[]")
    goal_descriptions = _getlist(form, "goal_description", "goal_description[]")
    max_goals = max(len(goal_codes), len(goal_descriptions), 0)
    goals: list[CourseGoal] = []
    for i in range(max_goals):
        goal_code = _clean_text(goal_codes[i] if i < len(goal_codes) else None)
        description = _clean_text(goal_descriptions[i] if i < len(goal_descriptions) else None)
        if goal_code or description:
            goals.append(CourseGoal(goal_code=goal_code, description=description, program_outcome=None))
    _replace_collection(version, "goals", goals)

    clo_codes = _getlist(form, "clo_code", "clo_code[]")
    clo_descriptions = _getlist(form, "clo_description", "clo_description[]")
    clo_levels = _getlist(form, "clo_level", "clo_level[]")
    clo_goal_codes = _getlist(form, "clo_goal_code", "clo_goal_code[]")
    clo_groups = _getlist(form, "clo_outcome_group", "clo_outcome_group[]")
    max_outcomes = max(len(clo_codes), len(clo_descriptions), len(clo_levels), len(clo_goal_codes), len(clo_groups), 0)
    outcomes: list[CourseOutcome] = []
    for i in range(max_outcomes):
        clo_code = _clean_text(clo_codes[i] if i < len(clo_codes) else None)
        description = _clean_text(clo_descriptions[i] if i < len(clo_descriptions) else None)
        level = _clean_text(clo_levels[i] if i < len(clo_levels) else None)
        goal_code = _clean_text(clo_goal_codes[i] if i < len(clo_goal_codes) else None)
        outcome_group = _clean_text(clo_groups[i] if i < len(clo_groups) else None)
        if clo_code or description or level or goal_code or outcome_group:
            outcomes.append(CourseOutcome(clo_code=clo_code, description=description, level=level, goal_code=goal_code, outcome_group=outcome_group))
    _replace_collection(version, "outcomes", outcomes)

    assessment_types = _getlist(form, "assessment_type", "assessment_type[]")
    assessment_contents = _getlist(form, "assessment_content", "assessment_content[]")
    assessment_schedules = _getlist(form, "assessment_schedule", "assessment_schedule[]")
    assessment_weights = _getlist(form, "assessment_weight", "assessment_weight[]")
    assessment_clos = _getlist(form, "assessment_clos", "assessment_clos[]")
    assessment_tools = _getlist(form, "assessment_tool", "assessment_tool[]")
    assessment_criteria = _getlist(form, "assessment_criteria", "assessment_criteria[]")
    assessment_program_outcomes = _getlist(form, "assessment_program_outcome", "assessment_program_outcome[]")
    max_assessments = max(len(assessment_types), len(assessment_contents), len(assessment_schedules), len(assessment_weights), len(assessment_clos), len(assessment_tools), len(assessment_criteria), len(assessment_program_outcomes), 0)
    assessments: list[CourseAssessment] = []
    for i in range(max_assessments):
        assessment_type = _clean_text(assessment_types[i] if i < len(assessment_types) else None)
        content = _clean_text(assessment_contents[i] if i < len(assessment_contents) else None)
        schedule = _clean_text(assessment_schedules[i] if i < len(assessment_schedules) else None)
        weight = _clean_int(assessment_weights[i] if i < len(assessment_weights) else None)
        clos = _clean_text(assessment_clos[i] if i < len(assessment_clos) else None)
        assessment_tool = _clean_text(assessment_tools[i] if i < len(assessment_tools) else None)
        assessment_criteria = _clean_text(assessment_criteria[i] if i < len(assessment_criteria) else None)
        program_outcome = _clean_text(assessment_program_outcomes[i] if i < len(assessment_program_outcomes) else None)
        if assessment_type or content or schedule or weight is not None or clos or assessment_tool or assessment_criteria or program_outcome:
            assessments.append(CourseAssessment(assessment_type=assessment_type, content=content, schedule=schedule, weight=weight, clos=clos, assessment_tool=assessment_tool, assessment_criteria=assessment_criteria, program_outcome=program_outcome))
    _replace_collection(version, "assessments", assessments)

    lesson_weeks = _getlist(form, "lesson_week_no", "lesson_week_no[]")
    lesson_titles = _getlist(form, "lesson_title", "lesson_title[]")
    lesson_contents = _getlist(form, "lesson_content", "lesson_content[]")
    lesson_readings = _getlist(form, "lesson_reading_material", "lesson_reading_material[]")
    lesson_activities = _getlist(form, "lesson_teaching_activity", "lesson_teaching_activity[]")
    lesson_assessments = _getlist(form, "lesson_assessment", "lesson_assessment[]")
    lesson_clos = _getlist(form, "lesson_clos", "lesson_clos[]")
    max_lessons = max(len(lesson_weeks), len(lesson_titles), len(lesson_contents), len(lesson_readings), len(lesson_activities), len(lesson_assessments), len(lesson_clos), 0)
    lesson_plans: list[LessonPlan] = []
    for i in range(max_lessons):
        week_no = _clean_int(lesson_weeks[i] if i < len(lesson_weeks) else None)
        title = _clean_text(lesson_titles[i] if i < len(lesson_titles) else None)
        content = _clean_text(lesson_contents[i] if i < len(lesson_contents) else None)
        reading_material = _clean_text(lesson_readings[i] if i < len(lesson_readings) else None)
        teaching_activity = _clean_text(lesson_activities[i] if i < len(lesson_activities) else None)
        assessment = _clean_text(lesson_assessments[i] if i < len(lesson_assessments) else None)
        clos = _clean_text(lesson_clos[i] if i < len(lesson_clos) else None)
        if week_no is not None or title or content or reading_material or teaching_activity or assessment or clos:
            lesson_plans.append(LessonPlan(week_no=week_no, title=title, content=content, reading_material=reading_material, teaching_activity=teaching_activity, assessment=assessment, clos=clos))
    _replace_collection(version, "lesson_plans", lesson_plans)

def _apply_course_payload(course: Course, payload: Any) -> CourseVersion:
    course.course_code = (payload.get("course_code") or course.course_code or "").strip()
    course.name_vi = (payload.get("name_vi") or course.name_vi or "").strip()
    course.name_en = _clean_text(payload.get("name_en"))
    course.training_level = _clean_text(payload.get("training_level"))
    course.credits = _clean_int(payload.get("credits"), default=0) or 0
    course.department_id = _clean_int(payload.get("department_id"))
    course.class_hours = _clean_int(payload.get("class_hours"))
    course.practice_hours = _clean_int(payload.get("practice_hours"))
    course.self_study_hours = _clean_int(payload.get("self_study_hours"))
    course.description = _clean_text(payload.get("description"))
    course.main_content = _serialize_main_content(payload)
    course.regulations = _serialize_regulations(payload)
    version = _ensure_current_version(course)
    version.version_name = _clean_text(payload.get("version_name")) or version.version_name or "1.0"
    version.adjusted_time = _clean_text(payload.get("adjusted_time"))
    version.decision_note = _clean_text(payload.get("decision_note"))
    version.is_current = True
    for item in course.versions:
        if item is not version:
            item.is_current = False
    return version

def create_course_from_form(form: Any) -> Course:
    course = Course(course_code=(form.get("course_code") or "").strip(), name_vi=(form.get("name_vi") or "").strip())
    db.session.add(course)
    version = _apply_course_payload(course, form)
    _sync_course_relations(course, version, form)
    db.session.commit()
    invalidate_course_search_index_cache()
    return course

def update_course_from_form(course: Course, form: Any) -> Course:
    version = _apply_course_payload(course, form)
    _sync_course_relations(course, version, form)
    db.session.commit()
    invalidate_course_search_index_cache()
    return course

def delete_course(course: Course) -> None:
    db.session.delete(course)
    db.session.commit()
    invalidate_course_search_index_cache()
