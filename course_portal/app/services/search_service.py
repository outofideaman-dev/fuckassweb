from __future__ import annotations

import unicodedata
from typing import Any

from sqlalchemy.orm import selectinload

from app.models import Course


_COURSE_SEARCH_INDEX_CACHE: list[dict[str, Any]] | None = None


def _strip_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def normalize_keyword(value: str) -> str:
    cleaned = " ".join((value or "").strip().split())
    return _strip_accents(cleaned).lower()


def invalidate_course_search_index_cache() -> None:
    global _COURSE_SEARCH_INDEX_CACHE
    _COURSE_SEARCH_INDEX_CACHE = None


def _build_course_url(course_code: str) -> str:
    return f"/courses/{course_code}"


def _serialize_course(course: Course) -> dict[str, Any]:
    department_name = course.department.name if course.department else ""
    name_vi = course.name_vi or ""
    name_en = course.name_en or ""
    course_code = course.course_code or ""
    return {
        "course_code": course_code,
        "name_vi": name_vi,
        "name_en": name_en,
        "department": department_name,
        "credits": course.credits,
        "url": _build_course_url(course_code),
        "_normalized_code": normalize_keyword(course_code),
        "_normalized_name_vi": normalize_keyword(name_vi),
        "_normalized_name_en": normalize_keyword(name_en),
        "_normalized_department": normalize_keyword(department_name),
    }


def get_course_search_index(*, include_internal_fields: bool = False) -> list[dict[str, Any]]:
    global _COURSE_SEARCH_INDEX_CACHE

    if _COURSE_SEARCH_INDEX_CACHE is None:
        courses = (
            Course.query.options(selectinload(Course.department))
            .order_by(Course.course_code.asc())
            .all()
        )
        _COURSE_SEARCH_INDEX_CACHE = [_serialize_course(course) for course in courses]

    if include_internal_fields:
        return [dict(item) for item in _COURSE_SEARCH_INDEX_CACHE]

    public_items: list[dict[str, Any]] = []
    for item in _COURSE_SEARCH_INDEX_CACHE:
        public_items.append(
            {
                "course_code": item["course_code"],
                "name_vi": item["name_vi"],
                "name_en": item["name_en"],
                "department": item["department"],
                "credits": item["credits"],
                "url": item["url"],
            }
        )
    return public_items


def _rank_search_item(item: dict[str, Any], keyword: str) -> tuple[int, str, str]:
    code = item.get("_normalized_code", "")
    name_vi = item.get("_normalized_name_vi", "")
    name_en = item.get("_normalized_name_en", "")
    department = item.get("_normalized_department", "")

    if code.startswith(keyword):
        score = 1
    elif name_vi.startswith(keyword) or name_en.startswith(keyword):
        score = 2
    elif keyword in code:
        score = 3
    elif keyword in name_vi or keyword in name_en:
        score = 4
    elif keyword in department:
        score = 5
    else:
        score = 99

    return score, item.get("course_code", ""), item.get("name_vi", "")


def get_course_suggestions(keyword: str, *, limit: int = 8) -> list[dict[str, Any]]:
    normalized = normalize_keyword(keyword)
    if not normalized:
        return []

    safe_limit = min(max(int(limit), 1), 20)
    items = get_course_search_index(include_internal_fields=True)
    matched: list[dict[str, Any]] = []

    for item in items:
        haystacks = (
            item.get("_normalized_code", ""),
            item.get("_normalized_name_vi", ""),
            item.get("_normalized_name_en", ""),
            item.get("_normalized_department", ""),
        )
        if any(normalized in hay for hay in haystacks):
            matched.append(item)

    matched.sort(key=lambda item: _rank_search_item(item, normalized))

    return [
        {
            "course_code": item["course_code"],
            "name_vi": item["name_vi"],
            "name_en": item["name_en"],
            "department": item["department"],
            "credits": item["credits"],
            "url": item["url"],
        }
        for item in matched[:safe_limit]
    ]
