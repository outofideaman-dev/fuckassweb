from __future__ import annotations

from app.extensions import db
from .timestamp_mixin import TimestampMixin


class LessonPlan(TimestampMixin, db.Model):
    __tablename__ = "lesson_plans"

    id = db.Column(db.Integer, primary_key=True)
    course_version_id = db.Column(
        db.Integer,
        db.ForeignKey("course_versions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    week_no = db.Column(db.Integer, nullable=True, index=True)
    title = db.Column(db.String(255), nullable=True)
    content = db.Column(db.Text, nullable=True)
    reading_material = db.Column(db.Text, nullable=True)
    teaching_activity = db.Column(db.Text, nullable=True)
    assessment = db.Column(db.Text, nullable=True)
    clos = db.Column(db.String(255), nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0, index=True)

    course_version = db.relationship("CourseVersion", back_populates="lesson_plans", lazy="joined")

    def __repr__(self) -> str:
        return f"<LessonPlan week={self.week_no} title={self.title!r}>"
