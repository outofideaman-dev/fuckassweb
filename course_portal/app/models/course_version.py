from __future__ import annotations

from sqlalchemy import UniqueConstraint

from app.extensions import db
from .association import course_lecturers
from .timestamp_mixin import TimestampMixin


class CourseVersion(TimestampMixin, db.Model):
    __tablename__ = "course_versions"
    __table_args__ = (
        UniqueConstraint("course_id", "version_name", name="uq_course_version_name"),
    )

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer,
        db.ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version_name = db.Column(db.String(100), nullable=False)
    decision_note = db.Column(db.Text, nullable=True)
    adjusted_time = db.Column(db.String(100), nullable=True)
    is_current = db.Column(db.Boolean, nullable=False, default=False, index=True)

    # 3 mục quy định bắt buộc, chỉ sửa nội dung
    regulation_exam_requirement = db.Column(db.Text, nullable=True)
    regulation_attendance_requirement = db.Column(db.Text, nullable=True)
    regulation_behavior_requirement = db.Column(db.Text, nullable=True)

    course = db.relationship("Course", back_populates="versions", lazy="joined")
    lecturers = db.relationship(
        "Lecturer",
        secondary=course_lecturers,
        back_populates="course_versions",
        lazy="selectin",
    )
    resources = db.relationship(
        "CourseResource",
        back_populates="course_version",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="CourseResource.sort_order.asc(), CourseResource.id.asc()",
    )
    goals = db.relationship(
        "CourseGoal",
        back_populates="course_version",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="CourseGoal.sort_order.asc(), CourseGoal.id.asc()",
    )
    outcomes = db.relationship(
        "CourseOutcome",
        back_populates="course_version",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="CourseOutcome.sort_order.asc(), CourseOutcome.id.asc()",
    )
    assessments = db.relationship(
        "CourseAssessment",
        back_populates="course_version",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="CourseAssessment.sort_order.asc(), CourseAssessment.id.asc()",
    )
    lesson_plans = db.relationship(
        "LessonPlan",
        back_populates="course_version",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="LessonPlan.sort_order.asc(), LessonPlan.week_no.asc(), LessonPlan.id.asc()",
    )
    main_content_items = db.relationship(
        "CourseMainContentItem",
        back_populates="course_version",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="CourseMainContentItem.sort_order.asc(), CourseMainContentItem.id.asc()",
    )
    regulation_items = db.relationship(
        "CourseRegulationItem",
        back_populates="course_version",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="CourseRegulationItem.sort_order.asc(), CourseRegulationItem.id.asc()",
    )

    def __repr__(self) -> str:
        return f"<CourseVersion {self.version_name} for {self.course_id}>"
