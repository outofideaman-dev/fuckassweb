from __future__ import annotations

from app.extensions import db
from .timestamp_mixin import TimestampMixin


class CourseRegulationItem(TimestampMixin, db.Model):
    __tablename__ = "course_regulation_items"

    id = db.Column(db.Integer, primary_key=True)
    course_version_id = db.Column(
        db.Integer,
        db.ForeignKey("course_versions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0, index=True)

    course_version = db.relationship("CourseVersion", back_populates="regulation_items", lazy="joined")

    def __repr__(self) -> str:
        return f"<CourseRegulationItem {self.title!r}>"
