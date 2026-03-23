from __future__ import annotations

from app.extensions import db
from .timestamp_mixin import TimestampMixin


class Department(TimestampMixin, db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False, index=True)
    address = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)

    lecturers = db.relationship(
        "Lecturer",
        back_populates="department",
        lazy="selectin",
        passive_deletes=True,
    )
    courses = db.relationship(
        "Course",
        back_populates="department",
        lazy="selectin",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<Department {self.code} - {self.name}>"
