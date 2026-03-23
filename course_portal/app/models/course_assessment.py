from __future__ import annotations

from app.extensions import db
from .timestamp_mixin import TimestampMixin


class CourseAssessment(TimestampMixin, db.Model):
    __tablename__ = "course_assessments"

    id = db.Column(db.Integer, primary_key=True)
    course_version_id = db.Column(
        db.Integer,
        db.ForeignKey("course_versions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    assessment_type = db.Column(db.String(100), nullable=True, index=True)
    content = db.Column(db.Text, nullable=True)
    schedule = db.Column(db.String(255), nullable=True)
    weight = db.Column(db.Integer, nullable=True)
    clos = db.Column(db.String(255), nullable=True)
    assessment_tool = db.Column(db.String(255), nullable=True)
    assessment_criteria = db.Column(db.Text, nullable=True)
    program_outcome = db.Column(db.String(255), nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0, index=True)

    course_version = db.relationship("CourseVersion", back_populates="assessments", lazy="joined")

    def __repr__(self) -> str:
        return f"<CourseAssessment {self.assessment_type or self.id}>"
