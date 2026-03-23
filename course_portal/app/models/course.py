from __future__ import annotations

from app.extensions import db
from .association import course_prerequisites
from .timestamp_mixin import TimestampMixin


class Course(TimestampMixin, db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    name_vi = db.Column(db.String(255), nullable=False, index=True)
    name_en = db.Column(db.String(255), nullable=True)
    training_level = db.Column(db.String(100), nullable=True, index=True)
    department_id = db.Column(
        db.Integer,
        db.ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    credits = db.Column(db.Integer, nullable=False, default=0, index=True)
    class_hours = db.Column(db.Integer, nullable=True)
    practice_hours = db.Column(db.Integer, nullable=True)
    self_study_hours = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=True)
    main_content = db.Column(db.Text, nullable=True)  # legacy fallback
    regulations = db.Column(db.Text, nullable=True)  # legacy fallback

    department = db.relationship("Department", back_populates="courses", lazy="joined")
    versions = db.relationship(
        "CourseVersion",
        back_populates="course",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="desc(CourseVersion.created_at)",
    )

    prerequisites = db.relationship(
        "Course",
        secondary=course_prerequisites,
        primaryjoin=id == course_prerequisites.c.course_id,
        secondaryjoin=id == course_prerequisites.c.prerequisite_course_id,
        lazy="selectin",
        backref=db.backref("dependent_courses", lazy="selectin"),
    )

    @property
    def current_version(self):
        for version in self.versions:
            if version.is_current:
                return version
        return self.versions[0] if self.versions else None

    @property
    def total_hours(self) -> int:
        return int(self.class_hours or 0) + int(self.practice_hours or 0) + int(self.self_study_hours or 0)

    def __repr__(self) -> str:
        return f"<Course {self.course_code} - {self.name_vi}>"
