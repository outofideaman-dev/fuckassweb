from __future__ import annotations

from app.extensions import db
from .timestamp_mixin import TimestampMixin


class CourseGoal(TimestampMixin, db.Model):
    __tablename__ = "course_goals"

    id = db.Column(db.Integer, primary_key=True)
    course_version_id = db.Column(
        db.Integer,
        db.ForeignKey("course_versions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    goal_code = db.Column(db.String(50), nullable=True, index=True)
    description = db.Column(db.Text, nullable=False)
    program_outcome = db.Column(db.String(255), nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0, index=True)

    course_version = db.relationship("CourseVersion", back_populates="goals", lazy="joined")

    def __repr__(self) -> str:
        return f"<CourseGoal {self.goal_code or self.id}>"
