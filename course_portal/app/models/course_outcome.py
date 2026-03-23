from __future__ import annotations

from app.extensions import db
from .timestamp_mixin import TimestampMixin


class CourseOutcome(TimestampMixin, db.Model):
    __tablename__ = "course_outcomes"

    id = db.Column(db.Integer, primary_key=True)
    course_version_id = db.Column(
        db.Integer,
        db.ForeignKey("course_versions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    clo_code = db.Column(db.String(50), nullable=True, index=True)
    description = db.Column(db.Text, nullable=False)
    level = db.Column(db.String(50), nullable=True)
    goal_code = db.Column(db.String(50), nullable=True)
    outcome_group = db.Column(db.String(100), nullable=True, index=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0, index=True)

    course_version = db.relationship("CourseVersion", back_populates="outcomes", lazy="joined")

    def __repr__(self) -> str:
        return f"<CourseOutcome {self.clo_code or self.id}>"
