from __future__ import annotations

from app.extensions import db
from .association import course_lecturers
from .timestamp_mixin import TimestampMixin


class Lecturer(TimestampMixin, db.Model):
    __tablename__ = "lecturers"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(255), nullable=False, index=True)
    email = db.Column(db.String(255), nullable=True, unique=True)
    department_id = db.Column(
        db.Integer,
        db.ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    department = db.relationship("Department", back_populates="lecturers", lazy="joined")
    course_versions = db.relationship(
        "CourseVersion",
        secondary=course_lecturers,
        back_populates="lecturers",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Lecturer {self.full_name}>"
