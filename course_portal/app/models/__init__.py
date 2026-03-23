from __future__ import annotations

from .association import course_lecturers, course_prerequisites
from .timestamp_mixin import TimestampMixin
from .department import Department
from .lecturer import Lecturer
from .course import Course
from .course_version import CourseVersion
from .course_resource import CourseResource
from .course_goal import CourseGoal
from .course_outcome import CourseOutcome
from .course_assessment import CourseAssessment
from .lesson_plan import LessonPlan
from .course_main_content_item import CourseMainContentItem
from .course_regulation_item import CourseRegulationItem

__all__ = [
    "TimestampMixin",
    "course_lecturers",
    "course_prerequisites",
    "Department",
    "Lecturer",
    "Course",
    "CourseVersion",
    "CourseResource",
    "CourseGoal",
    "CourseOutcome",
    "CourseAssessment",
    "LessonPlan",
    "CourseMainContentItem",
    "CourseRegulationItem",
]
